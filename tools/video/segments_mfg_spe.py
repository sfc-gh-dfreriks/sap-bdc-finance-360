"""Script for the Spend Enterprise narrated walkthrough (mfg-use-cases use case 15).

One entry per beat. Narration sets each segment's length; actions run BEFORE the line, so every on-screen change has its
own segment. Every figure is read from /tmp/mfg_spe_facts.json, written by
mfg-use-cases/use_cases/15_spend_enterprise/tools/spend_facts.py from the live app (port 3034). "Last 12 months" is
November 2025 to October 2026. The Ask Cortex answer is generated live, so the narration does not quote its figures.
"""

import json
import pathlib

F = json.loads(pathlib.Path("/tmp/mfg_spe_facts.json").read_text())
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
    "ask": "Ask Cortex", "overview": "Executive Overview", "spend-cube": "Spend Cube", "categories": "Categories", "suppliers": "Suppliers",
    "tail-spend": "Tail Spend", "contracts": "Contracts & Renewals", "maverick": "Off-Contract Spend",
    "price-harmonization": "Price Harmonization", "savings": "Savings Realization", "sourcing": "Sourcing Pipeline",
    "non-po": "Non-PO Spend", "supplier-risk": "Supplier Risk", "esg-diversity": "ESG & Diversity", "data-sources": "Data Sources",
    "field-mapping": "Field Mapping", "sap-metadata": "SAP Metadata", "lineage": "Sources & Lineage (dbt)", "pipeline-3d": "Pipeline in 3D",
}

CO = {r["company_code"]: r for r in F["by_company"]}
G = CO["GROUP"]
SPEND, VALUE = kv("overview", "Spend"), kv("overview", "Value at stake")
BEAR = {r["company_code"]: r for r in F["bearings"]}
OFFK = {r["company_code"]: r for r in F["off_contract"]}
TAIL = {r["company_code"]: r for r in F["tail"]}
AL = F["allied"]
Q1 = next(r for r in F["renewal_wall"] if r["expiry_quarter"] == "Q1 2027")
STEEL = next(r for r in F["savings"] if r["category"] == "Steel and bar stock")
NPO = {r["company_code"]: r for r in F["non_po"]}
RED = F["red_flag"][0]


def seg(id_, page, narration, title, figure, body, actions=None):
    return dict(id=id_, page=page, actions=actions or [("wait", 1200)], narration=narration,
                popup=dict(title=title, figure=figure, body=body))


def case(id_, page, n, persona, question, narration):
    """Chapter opener: a use-case card over the page the chapter starts on."""
    return seg(id_, page, narration, f"Use case {n} · {persona}", question, "", actions=[("wait", 900)])


SEGMENTS = [
    # ------------------------------------------------------------------ opening
    seg("00_problem", "overview",
        "Procurement is run entity by entity and system by system. [[slnc 300]] S 4 HANA in the core entities, [[slnc 200]] "
        "E C C in the acquired ones, [[slnc 250]] and sourcing awards and supplier risk each in their own tool.",
        "Two SAPs, three systems around them", "Source to pay",
        "S/4HANA ACDOCA · ECC BKPF / BSEG · EKKO / EKPO · RBKP / RSEG · procurement suite · supplier risk · FX."),
    seg("01_promise", "overview",
        "Spend Enterprise puts all of it into one governed model on Snowflake, [[slnc 250]] and answers one question: "
        "[[slnc 200]] where is procurement value leaking? [[slnc 350]] We will walk it through the people who use it.",
        "The business question", "Where is value leaking?",
        "Six personas · 19 pages · one semantic view and one Cortex agent. Synthetic data, Apex Flow Technologies."),

    # ------------------------------------------------- 1. CPO
    case("10_case_cpo", "overview", 1, "Chief Procurement Officer",
         "Where is procurement value leaking across entities and ERPs?", "First, the chief procurement officer."),
    seg("11_overview", "overview",
        f"In the last twelve months the group spent {money(SPEND)}, [[slnc 200]] {pct(G['contract_coverage'] * 100)} of it on "
        f"contract, [[slnc 200]] with {money(VALUE)} of value at stake.",
        "Executive Overview", fig(SPEND), f"On contract {G['contract_coverage'] * 100:.1f}% · value at stake {fig(VALUE)}."),
    seg("12_suppliers", "suppliers",
        f"Suppliers are rolled up to legal entities by tax number, [[slnc 150]] across every company code and E R P: "
        f"[[slnc 150]] {words(G['active_suppliers'])} supplier groups.",
        "Suppliers", f"{int(G['active_suppliers'])} groups", "SAP supplier accounts matched by tax number across ECC, S/4HANA and BDC."),

    # ------------------------------------------------- 2. Category manager
    case("20_case_cat", "price-harmonization", 2, "Category manager",
         "Where does the same supplier charge us different prices, and which contracts expire next?", "Second, the category manager."),
    seg("21_prices", "price-harmonization",
        f"Price harmonization: [[slnc 150]] Precision Bearings charges Stuttgart {pct(BEAR['DE01']['premium'] * 100)} more "
        "than its best price for the very same parts.",
        "Price Harmonization", f"+{BEAR['DE01']['premium'] * 100:.1f}%", "Same supplier, same material, different entity."),
    seg("22_contracts", "contracts",
        f"Contracts and renewals: [[slnc 150]] {words(Q1['contracts'])} contracts, carrying {money(Q1['released'])} of spend, "
        f"[[slnc 150]] expire in the first quarter of twenty twenty seven; [[slnc 150]] {words(Q1['no_event'])} have no sourcing event.",
        "Contracts & Renewals", f"{int(Q1['contracts'])} expiring", f"Q1 2027 · {fig(Q1['released'])} released · {int(Q1['no_event'])} without an event."),

    # ------------------------------------------------- 3. Procurement operations
    case("30_case_ops", "maverick", 3, "Procurement operations",
         "Who buys around contracts or without a PO, and how long is our supplier tail?", "Third, procurement operations."),
    seg("31_maverick", "maverick",
        f"Monterrey bypasses an available contract on {pct(OFFK['MX01']['share'] * 100, 0)} of its purchase order spend.",
        "Off-Contract Spend", f"{OFFK['MX01']['share'] * 100:.0f}%", f"MX01 · {fig(OFFK['MX01']['off'])} bought around a contract."),
    seg("32_nonpo", "non-po",
        f"Toronto, on E C C, books {pct(NPO['CA01']['share'] * 100, 0)} of its indirect spend with no purchase order at all.",
        "Non-PO Spend", f"{NPO['CA01']['share'] * 100:.0f}%", "CA01 indirect spend invoiced in FI without a PO (BKPF / BSEG)."),
    seg("33_tail", "tail-spend",
        f"And Campinas, the acquired entity, buys from {words(TAIL['BR01']['active_suppliers'])} suppliers.",
        "Tail Spend", f"{int(TAIL['BR01']['active_suppliers'])} suppliers", f"BR01 · {int(TAIL['BR01']['tail_suppliers'])} share the last 20% of its spend."),

    # ------------------------------------------------- 4. Supplier risk
    case("40_case_risk", "supplier-risk", 4, "Supplier risk and ESG",
         "Which concentrated suppliers are getting riskier?", "Fourth, supplier risk."),
    seg("41_risk", "supplier-risk",
        f"Allied Castings carries {pct(AL['category_share'] * 100, 0)} of castings spend, [[slnc 150]] and its financial risk "
        f"rose {words(AL['risk_change_6m'])} points in six months.",
        "Supplier Risk", f"{AL['financial_risk']:.0f} risk score", f"{AL['category_share'] * 100:.0f}% of castings · High tier."),
    seg("42_esg", "esg-diversity",
        f"{RED['supplier_group']} has a sanctions hit on {money(RED['spend_ttm_usd'])} of spend, [[slnc 150]] and diverse spend "
        f"is {pct(G['diverse_share'] * 100)} against an eight percent target.",
        "ESG & Diversity", "Sanctions hit", f"{RED['supplier_group']} · diverse spend {G['diverse_share'] * 100:.1f}% vs 8%."),

    # ------------------------------------------------- 5. Finance
    case("50_case_fin", "savings", 5, "Finance and controlling", "Do awarded savings actually reach the PO price?",
         "Fifth, finance."),
    seg("51_savings", "savings",
        f"The steel sourcing events awarded nine percent savings. [[slnc 200]] S A P purchase prices show only "
        f"{pct(STEEL['rate'] * 100, 0)} of that: [[slnc 150]] {money(STEEL['leakage'])} never arrived.",
        "Savings Realization", f"{STEEL['rate'] * 100:.0f}% realised", f"Steel · {fig(STEEL['leakage'])} savings leakage."),

    # ------------------------------------------------- How it is built
    seg("70_sources", "data-sources",
        "For the S A P architect: [[slnc 200]] each S A P instance can be E C C, S 4 HANA or S A P B D C, [[slnc 250]] "
        "one canonical model either way.",
        "Data Sources", "ECC · S/4 · BDC", "Per-instance SAP type · 3 augmentation feeds · Apply runs dbt in Snowflake."),
    seg("71_mapping", "field-mapping", "Field mapping shows every canonical column next to its native S A P field and dictionary label.",
        "Field Mapping", "Canonical ↔ native", "EKKO / EKPO · RBKP / RSEG · BSEG · ACDOCA · BDC data products."),
    seg("73_lineage", "lineage", "Sources and lineage: [[slnc 200]] every gold number traces back through D B T to its native table.",
        "Sources & Lineage (dbt)", "dbt DAG", "27 adapters · 12 canonical objects · 10 gold dynamic tables."),
    seg("74_pipeline", "pipeline-3d", "And the same pipeline in three D.", "Pipeline in 3D", "90 source tables",
        "Native tables → adapters → silver → gold → semantic view → agent."),

    # ------------------------------------------------------------- Ask Cortex + close
    seg("80_ask", "ask",
        "Ask Cortex puts the spend analyst agent on all of it. [[slnc 250]] Ask where procurement value leaks, "
        "[[slnc 200]] and the agent answers with S Q L on the same semantic view.",
        "Ask Cortex", "Cortex Agent", "SPEND_ENTERPRISE_ANALYST over SEMANTIC.SPEND_ENTERPRISE; generated live.",
        actions=[("click_button", "Ask the spend analyst agent"), ("wait_for_css", ".cortex-md", 150000), ("wait", 1500)]),
    seg("81_close", "ask",
        "So: [[slnc 150]] contracts, prices, awards, invoices and risk, [[slnc 150]] across S 4 HANA, E C C and the systems "
        "around them, [[slnc 200]] in one view, on Snowflake. [[slnc 300]] The public demo is linked at the end.",
        "Spend: one view", fig(SPEND), "19 pages · ECC, S/4HANA or BDC · Snowflake, dbt and Cortex.",
        actions=[("scroll", -3000), ("wait", 800)]),
]
