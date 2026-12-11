"""Script for the Sales Enterprise narrated walkthrough (mfg-use-cases use case 14).

One entry per beat. Narration sets each segment's length; actions run BEFORE the line, so every on-screen change has its
own segment. Every figure is read from /tmp/mfg_sle_facts.json, written by
mfg-use-cases/use_cases/14_sales_enterprise/tools/sales_facts.py from the live app (port 3033). "Last 12 months" is
November 2025 to October 2026. The Ask Cortex answer is generated live, so the narration does not quote its figures.
"""

import json
import pathlib

F = json.loads(pathlib.Path("/tmp/mfg_sle_facts.json").read_text())
K, P = F["kpis"], F["panels"]


def kv(page, title):
    return float(K[page][title]["value"])


_ONES = ("zero one two three four five six seven eight nine ten eleven twelve thirteen "
         "fourteen fifteen sixteen seventeen eighteen nineteen").split()
_TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()


def words(n):
    n = int(round(n))
    if n < 0:
        return "minus " + words(-n)
    if n < 20:
        return _ONES[n]
    if n < 100:
        return _TENS[n // 10] + ("" if n % 10 == 0 else " " + _ONES[n % 10])
    if n < 1000:
        rest = n % 100
        return _ONES[n // 100] + " hundred" + ("" if not rest else " and " + words(rest))
    for div, name in ((10 ** 9, "billion"), (10 ** 6, "million"), (1000, "thousand")):
        if n >= div:
            rest = n % div
            sep = "" if not rest else (" and " if rest < 100 else " ")
            return words(n // div) + " " + name + ("" if not rest else sep + words(rest))


def _decimal(x, places):
    s = f"{x:.{places}f}"
    if "." in s:  # never strip zeros from a whole number ("110" -> "11")
        s = s.rstrip("0").rstrip(".")
    whole, _, frac = s.partition(".")
    out = words(int(whole))
    if frac:
        out += " point " + " ".join(_ONES[int(c)] for c in frac)
    return out


def money(x, places=None):
    x = abs(x)
    for div, name in ((10 ** 9, "billion"), (10 ** 6, "million"), (1000, "thousand")):
        if x >= div:
            v = x / div
            p = places if places is not None else (3 if div == 10 ** 9 else 2 if v < 10 else 1 if v < 100 else 0)
            return f"{_decimal(v, p)} {name} dollars"
    return f"{words(x)} dollars"


def pct(x, places=1):
    return f"{_decimal(x, places)} percent"


def fig(x):
    s = "-" if x < 0 else ""
    x = abs(x)
    for div, sfx in ((10 ** 9, "B"), (10 ** 6, "M"), (1000, "K")):
        if x >= div:
            v = x / div
            return f"{s}${v:.{3 if div == 10 ** 9 else 2 if v < 10 else 1 if v < 100 else 0}f}{sfx}"
    return f"{s}${x:,.0f}"


NAV = {
    "ask": "Ask Cortex", "overview": "Executive Overview", "revenue": "Revenue", "bookings": "Bookings & Backlog",
    "pipeline": "Pipeline & Coverage", "forecast": "Forecast vs Plan", "funnel": "Marketing Funnel", "campaigns": "Campaign ROI",
    "quotes": "Quotes (CPQ)", "pricing": "Pricing & Discounts", "margin": "Gross Margin", "reps": "Sales Reps",
    "customers": "Customer Health", "products": "Products", "commerce": "Online Commerce", "crm-coverage": "CRM vs ERP Coverage",
    "data-sources": "Data Sources", "field-mapping": "Field Mapping", "sap-metadata": "SAP Metadata", "lineage": "Sources & Lineage (dbt)",
    "pipeline-3d": "Pipeline in 3D",
}

CO = {r["company_code"]: r for r in F["by_company"]}
G = CO["GROUP"]
REV, GM, PIPE = kv("overview", "Revenue"), kv("overview", "Gross margin"), kv("overview", "Open pipeline")
VALV = {r["company_code"]: r for r in F["valve_discount"]}
COV = {r["company_code"]: r for r in F["coverage_q1"]}
FB = {r["company_code"]: r for r in F["forecast_bias"]}
BECKER = next(r for r in F["reps"] if r["rep_name"] == "Lukas Becker")
MED = F["rep_median"]
IRON = F["ironbridge"]
WEB = F["commerce_missing"]
QA = {r["product_group"]: r for r in F["quote_acceptance"]}


def seg(id_, page, narration, title, figure, body, actions=None):
    return dict(id=id_, page=page, actions=actions or [("wait", 1200)], narration=narration,
                popup=dict(title=title, figure=figure, body=body))


def case(id_, page, n, persona, question, narration):
    """Chapter opener: a use-case card over the page the chapter starts on."""
    return seg(id_, page, narration, f"Use case {n} · {persona}", question, "", actions=[("wait", 900)])


SEGMENTS = [
    # ------------------------------------------------------------------ opening
    seg("00_problem", "overview",
        "Sales is run entity by entity and system by system. [[slnc 300]] S 4 HANA in the core entities, [[slnc 200]] "
        "E C C in the acquired ones, [[slnc 250]] and the pipeline, the plan, quotes, campaigns and the web shop each in "
        "their own tool.",
        "Two SAPs, six systems around them", "Lead to cash",
        "S/4HANA PRCD_ELEMENTS · ECC KONV · VBAK / VBRK · Salesforce · Anaplan · marketing · CPQ · storefront · FX."),
    seg("01_promise", "overview",
        "Sales Enterprise puts all of it into one governed model on Snowflake, [[slnc 250]] and answers one question: "
        "[[slnc 200]] where do revenue and margin come from, [[slnc 150]] and where are they leaking? [[slnc 350]] "
        "We will walk it through the people who use it.",
        "The business question", "Where is growth leaking?",
        "Seven personas · 21 pages · one semantic view and one Cortex agent. Synthetic data, Apex Flow Technologies."),

    # ------------------------------------------------- 1. CRO
    case("10_case_cro", "overview", 1, "Chief Revenue Officer",
         "Are we on track for the plan, and where are growth and margin leaking?", "First, the chief revenue officer."),
    seg("11_overview", "overview",
        f"In the last twelve months the group invoiced {money(REV)} [[slnc 200]] at a {pct(GM)} gross margin, "
        f"[[slnc 200]] with {money(PIPE)} of open pipeline.",
        "Executive Overview", fig(REV), f"Gross margin {GM:.1f}% · open pipeline {fig(PIPE)} · win rate {G['win_rate'] * 100:.1f}%."),
    seg("12_pipeline", "pipeline",
        f"Pipeline and coverage: [[slnc 200]] Monterrey's pipeline for the first quarter of twenty twenty seven covers only "
        f"{_decimal(COV['MX01']['coverage'], 2)} times its plan.",
        "Pipeline & Coverage", f"{COV['MX01']['coverage']:.2f}x", "MX01 open CRM pipeline closing Q1 2027 / Budget 2027 Q1 plan."),
    seg("13_forecast", "forecast",
        f"And Houston's fourth-quarter forecast is {_decimal(FB['US01']['ratio'], 2)} times what its order book supports; "
        "[[slnc 200]] every other entity is below one.",
        "Forecast vs Plan", f"{FB['US01']['ratio']:.2f}x run-rate", "Anaplan Forecast Q4 2026 / average bookings July to October x 3."),

    # ------------------------------------------------- 2. Pricing
    case("20_case_price", "pricing", 2, "Pricing manager", "Where do discounts leak, by entity, product group and rep?",
         "Second, the pricing manager."),
    seg("21_waterfall", "pricing",
        f"The price waterfall comes straight from S A P pricing conditions: [[slnc 200]] list price, customer discount, "
        f"manual discount, net. [[slnc 250]] Stuttgart gives {pct(VALV['DE01']['rate'] * 100)} off list on control valves, "
        "[[slnc 150]] mostly by hand.",
        "Pricing & Discounts", f"{VALV['DE01']['rate'] * 100:.1f}% off list",
        f"DE01 control valves · manual ZDIS {VALV['DE01']['manual'] * 100:.1f}% · KONV in ECC, PRCD_ELEMENTS in S/4HANA."),
    seg("22_reps", "reps",
        f"Sales reps: [[slnc 150]] Lukas Becker wins {pct(BECKER['win_rate'] * 100, 0)} of his deals, [[slnc 150]] against a "
        f"median of {pct(MED['win'] * 100, 0)}, [[slnc 200]] at a {pct(BECKER['avg_discount_pct'] * 100)} average discount.",
        "Sales Reps", f"{BECKER['win_rate'] * 100:.0f}% win rate",
        f"Average quote discount {BECKER['avg_discount_pct'] * 100:.1f}% vs median {MED['disc'] * 100:.1f}%."),

    # ------------------------------------------------- 3. Sales operations
    case("30_case_ops", "crm-coverage", 3, "Sales operations",
         "How much of our business does the CRM see, and which quotes stall?", "Third, sales operations."),
    seg("31_crm", "crm-coverage",
        f"Only {pct(G['crm_coverage'] * 100, 0)} of direct bookings have an opportunity in the C R M. [[slnc 200]] In Campinas, "
        f"the acquired E C C entity, [[slnc 150]] it is {pct(CO['BR01']['crm_coverage'] * 100)}.",
        "CRM vs ERP Coverage", f"{CO['BR01']['crm_coverage'] * 100:.1f}%", "BR01 sells mostly outside the CRM."),
    seg("32_quotes", "quotes",
        f"Quotes: [[slnc 150]] compressor quotes are accepted {pct(QA['COMP']['acc'] * 100, 0)} of the time; "
        "[[slnc 150]] most simply expire.",
        "Quotes (CPQ)", f"{QA['COMP']['acc'] * 100:.0f}% accepted", f"Compressors · {QA['COMP']['expired'] * 100:.0f}% expired."),

    # ------------------------------------------------- 4. Key accounts
    case("40_case_kam", "customers", 4, "Key account management", "Which large customers are slipping away?",
         "Fourth, key account management."),
    seg("41_customers", "customers",
        f"Customer health flags Ironbridge Mining in Houston: [[slnc 200]] {money(IRON['revenue_prior'])} a year ago, "
        f"[[slnc 150]] {money(IRON['revenue_ttm'])} now.",
        "Customer Health", f"{IRON['yoy_change'] * 100:.0f}%", "AT_RISK · revenue last 12 months vs the 12 before."),

    # ------------------------------------------------- 5. E-commerce
    case("50_case_web", "commerce", 5, "E-commerce lead", "Do all paid online orders reach SAP and get invoiced?",
         "Fifth, e-commerce."),
    seg("51_commerce", "commerce",
        f"{words(WEB['n']).capitalize()} completed web orders, [[slnc 150]] worth {money(WEB['usd'])}, [[slnc 150]] never "
        "became S A P sales orders, [[slnc 150]] so they were never invoiced.",
        "Online Commerce", f"{int(WEB['n'])} orders", f"{fig(WEB['usd'])} completed online, missing in SAP."),

    # ------------------------------------------------- How it is built
    seg("70_sources", "data-sources",
        "For the S A P architect: [[slnc 200]] each S A P instance can be E C C, S 4 HANA or S A P B D C, [[slnc 250]] "
        "one canonical model either way.",
        "Data Sources", "ECC · S/4 · BDC", "Per-instance SAP type · 6 augmentation feeds · Apply runs dbt in Snowflake."),
    seg("71_mapping", "field-mapping", "Field mapping shows every canonical column next to its native S A P field and dictionary label.",
        "Field Mapping", "Canonical ↔ native", "VBAK / VBAP · KONV · PRCD_ELEMENTS · VBRK / VBRP · BDC data products."),
    seg("73_lineage", "lineage", "Sources and lineage: [[slnc 200]] every gold number traces back through D B T to its native table.",
        "Sources & Lineage (dbt)", "dbt DAG", "36 adapters · 21 canonical objects · 11 gold dynamic tables."),
    seg("74_pipeline", "pipeline-3d", "And the same pipeline in three D.", "Pipeline in 3D", "89 source tables",
        "Native tables → adapters → silver → gold → semantic view → agent."),

    # ------------------------------------------------------------- Ask Cortex + close
    seg("80_ask", "ask",
        "Ask Cortex puts the sales analyst agent on all of it. [[slnc 250]] Ask where growth and margin leak, "
        "[[slnc 200]] and the agent answers with S Q L on the same semantic view.",
        "Ask Cortex", "Cortex Agent", "SALES_ENTERPRISE_ANALYST over SEMANTIC.SALES_ENTERPRISE; generated live.",
        actions=[("click_button", "Ask the sales analyst agent"), ("wait_for_css", ".cortex-md", 150000), ("wait", 1500)]),
    seg("81_close", "ask",
        "So: [[slnc 150]] pipeline, plan, prices and revenue, [[slnc 150]] across S 4 HANA, E C C and six systems around "
        "them, [[slnc 200]] in one view, on Snowflake. [[slnc 300]] The public demo is linked at the end.",
        "Sales: one view", fig(REV), "21 pages · ECC, S/4HANA or BDC · Snowflake, dbt and Cortex.",
        actions=[("scroll", -3000), ("wait", 800)]),
]
