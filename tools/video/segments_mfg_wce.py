"""Script for the Working Capital Enterprise narrated walkthrough (mfg-use-cases use case 13).

One entry per beat. Narration sets each segment's length; actions run BEFORE the line, so every on-screen change has its
own segment. Every figure is read from /tmp/mfg_wce_facts.json, written by
mfg-use-cases/use_cases/13_working_capital_enterprise/tools/wc_facts.py from the live app (port 3029). Balances and KPIs are
at 31 October 2026; the worklist, inventory and bank at 30 November 2026. The Ask Cortex answer is generated live, so the
narration does not quote its figures.
"""

import json
import pathlib

F = json.loads(pathlib.Path("/tmp/mfg_wce_facts.json").read_text())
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
    "ask": "Ask Cortex", "overview": "Executive Overview", "ccc": "Cash Conversion Cycle", "receivables": "Receivables & DSO",
    "collections": "Collections Worklist", "disputes": "Disputes & Deductions", "credit": "Credit Risk",
    "cash-application": "Cash Application", "payables": "Payables & DPO", "payment-terms": "Payment Timing & Terms",
    "early-payment": "Early Payment & SCF", "inventory": "Inventory & DIO", "excess-obsolete": "Excess & Obsolete",
    "cash": "Cash & Liquidity", "cash-release": "Cash Release Opportunities", "data-sources": "Data Sources",
    "field-mapping": "Field Mapping", "sap-metadata": "SAP Metadata", "lineage": "Sources & Lineage (dbt)", "pipeline-3d": "Pipeline in 3D",
}

CO = {r["company_code"]: r for r in F["by_company"]}
G = CO["GROUP"]
CCC, NWC, REL = kv("overview", "Cash conversion cycle"), kv("overview", "Net working capital"), kv("cash-release", "One-off cash release")
TOP = F["levers"][0]
EARLY_US = next(r["share"] for r in F["early"] if r["company_code"] == "US01")
DISC = {r["company_code"]: r for r in F["discounts"]}
DE = next(r for r in F["disputes"] if r["company_code"] == "DE01" and r["reason"] == "PRICE")
FC = F["forecast"][0]
IRON = next(r for r in F["credit"] if r["credit_status"] == "BREACH_AND_DETERIORATING")
MIXED = len({r["global_supplier"] for r in F["mixed_terms"]})
UNREC = sorted(F["unreconciled"], key=lambda r: r["amount"])
FEE, WIRE = UNREC[0], UNREC[-1]


def seg(id_, page, narration, title, figure, body, actions=None):
    return dict(id=id_, page=page, actions=actions or [("wait", 1200)], narration=narration,
                popup=dict(title=title, figure=figure, body=body))


def case(id_, page, n, persona, question, narration):
    """Chapter opener: a use-case card over the page the chapter starts on."""
    return seg(id_, page, narration, f"Use case {n} · {persona}", question, "", actions=[("wait", 900)])


def fmt(f_):
    return [("select", 0, f_), ("wait", 2500)]


def tab(label):
    return [("click_button", label), ("wait", 2500)]


SEGMENTS = [
    # ------------------------------------------------------------------ opening
    seg("00_problem", "overview",
        "Working capital is run entity by entity and E R P by E R P. [[slnc 300]] S 4 HANA with F S C M in the core "
        "entities, [[slnc 200]] E C C without it in the acquired ones, [[slnc 250]] and collections, supply chain finance, "
        "treasury, the bank and credit scores each in their own system.",
        "Two SAPs, seven systems around them", "Cash conversion cycle",
        "S/4HANA ACDOCA + BSEG · FSCM · ECC BSID / BSIK / KNKK · AR automation · SCF · treasury · bank · D&B · planning · FX."),
    seg("01_promise", "overview",
        "Working Capital Enterprise puts all of it into one governed model on Snowflake, [[slnc 250]] and answers one "
        "question: [[slnc 200]] how much cash is tied up, [[slnc 150]] why, [[slnc 150]] and which actions release the most "
        "first? [[slnc 350]] We will walk it through the people who use it.",
        "The business question", "Where is cash trapped?",
        "Seven personas · 20 pages · one semantic view and one Cortex agent. Synthetic data, Apex Flow Technologies."),

    # ------------------------------------------------- 1. CFO
    case("10_case_cfo", "overview", 1, "CFO", "How much cash is tied up in working capital, and which actions release the most?",
         "First, the C F O."),
    seg("11_overview", "overview",
        f"The group cash conversion cycle is {_decimal(CCC, 1)} days [[slnc 200]] on {money(NWC)} of net working capital, "
        f"[[slnc 200]] {_decimal(CCC - G['ccc_py'], 1)} days longer than a year ago.",
        "Executive Overview", f"{CCC:.1f} days",
        f"DSO {G['dso']:.0f} · DIO {G['dio']:.0f} · DPO {G['dpo']:.0f} · NWC {fig(NWC)} at 31 Oct 2026."),
    seg("12_ccc", "ccc",
        f"By entity, [[slnc 150]] Monterrey runs at {words(CO['MX01']['ccc'])} days and Houston at {words(CO['US01']['ccc'])}: "
        "[[slnc 200]] same products, same group policies.",
        "Cash Conversion Cycle", f"{CO['MX01']['ccc'] - CO['US01']['ccc']:.0f}-day spread",
        f"MX01 {CO['MX01']['ccc']:.0f} · BR01 {CO['BR01']['ccc']:.0f} · DE01 {CO['DE01']['ccc']:.0f} · CA01 {CO['CA01']['ccc']:.0f} · US01 {CO['US01']['ccc']:.0f} days."),
    seg("13_release", "cash-release",
        f"Cash release opportunities: [[slnc 200]] up to {money(REL)} of one-off cash, [[slnc 200]] led by collecting "
        f"Stuttgart's receivables to target, [[slnc 150]] worth {money(TOP['cash_usd'])}.",
        "Cash Release Opportunities", fig(REL), "Upper bound across levers (they overlap) · discounts lost shown as a P&L benefit."),

    # ------------------------------------------------- 2. Credit and collections
    case("20_case_cc", "collections", 2, "Credit and collections manager",
         "Which invoices do we collect today, what blocks cash, and which customers are over their limit?",
         "Second, credit and collections."),
    seg("21_worklist", "collections",
        f"The collections worklist ranks {words(kv('collections', 'Overdue invoices'))} overdue invoices by priority. "
        f"[[slnc 250]] {pct(kv('collections', 'No collector touch in 30 days'), 0).capitalize()} of the overdue amount "
        "has had no collector activity in thirty days.",
        "Collections Worklist", f"{int(kv('collections', 'Overdue invoices'))} invoices",
        "Priority score · last collector outcome · promise to pay · dispute · SAP dunning level · next action."),
    seg("22_disputes", "disputes",
        f"Disputes and deductions. [[slnc 250]] Stuttgart has {words(DE['n'])} open pricing disputes since the price change in May.",
        "Disputes & Deductions", f"{int(DE['n'])} PRICE disputes", f"DE01 · {fig(DE['usd'])} disputed · synced to SAP FSCM Dispute Management."),
    seg("23_credit", "credit",
        f"Credit risk. [[slnc 200]] {IRON['customer_name'].replace(' Inc.', '')} owes {money(IRON['open_usd'])} against a "
        f"{money(IRON['credit_limit_usd'])} limit, [[slnc 200]] while its D and B PAYDEX fell from "
        f"{words(F['paydex_start'])} to {words(IRON['paydex'])}.",
        "Credit Risk", f"PAYDEX {IRON['paydex']:.0f}", f"US01 · open {fig(IRON['open_usd'])} vs limit {fig(IRON['credit_limit_usd'])} (FSCM)."),
    seg("24_dso", "receivables",
        f"And Campinas, [[slnc 150]] on E C C without F S C M, [[slnc 150]] collects in {words(CO['BR01']['dso'])} days, "
        f"[[slnc 150]] against {words(CO['US01']['dso'])} in Houston.",
        "Receivables & DSO", f"DSO {CO['BR01']['dso']:.0f}", f"BR01 {CO['BR01']['dso']:.0f} · US01 {CO['US01']['dso']:.0f} days."),
    seg("25_value_cc", "collections",
        "The value: [[slnc 200]] collectors work the invoices that release the most cash, [[slnc 150]] and credit acts "
        "before a write-off.", "Business value", "Collect first what matters", "Worklist · disputes · credit watchlist on one model."),

    # ------------------------------------------------- 3. AP / procurement
    case("30_case_ap", "payment-terms", 3, "AP / procurement lead",
         "Are we paying suppliers early, on the best terms, and taking every discount?", "Third, payables and procurement."),
    seg("31_early", "payment-terms",
        f"Houston pays {pct(EARLY_US * 100, 0)} of its invoices more than five days early, [[slnc 150]] with no discount for it. "
        f"[[slnc 250]] And {words(MIXED)} global suppliers sit on different terms in different company codes.",
        "Payment Timing & Terms", f"{EARLY_US * 100:.0f}% paid early",
        f"Cost {fig(kv('payment-terms', 'Cost of paying early'))} a year · terms opportunity {fig(kv('payment-terms', 'Terms harmonisation opportunity'))}."),
    seg("32_discounts", "early-payment",
        f"Early payment and S C F. [[slnc 200]] Monterrey and Campinas take only {pct(DISC['MX01']['rate'] * 100, 0)} of "
        f"their cash discounts; [[slnc 200]] the group lost {money(kv('early-payment', 'Discounts lost'))} in twelve months.",
        "Early Payment & SCF", fig(kv("early-payment", "Discounts lost")) + " lost",
        f"Capture rate {kv('early-payment', 'Discount capture rate'):.0f}% · SCF take-up {kv('early-payment', 'SCF and dynamic discounting take-up'):.0f}%."),

    # ------------------------------------------------- 4. Inventory planner
    case("40_case_inv", "inventory", 4, "Inventory planner",
         "Which plants hold stock above the plan, and what is slow-moving?", "Fourth, the inventory planner."),
    seg("41_inventory", "inventory",
        f"{money(kv('inventory', 'Excess above APS target'))} of stock sits above the planning system's target days of supply.",
        "Inventory & DIO", fig(kv("inventory", "Excess above APS target")),
        f"Stock {fig(kv('inventory', 'Stock value'))} · DIO {G['dio']:.0f} days · targets from the planning system."),
    seg("42_excess", "excess-obsolete",
        f"Most of it is Monterrey: [[slnc 150]] components and spares kept being bought after demand fell in February, "
        f"[[slnc 200]] so its D I O is {words(CO['MX01']['dio'])} days.",
        "Excess & Obsolete", f"DIO {CO['MX01']['dio']:.0f}", "MX01 components and spares · materials to act on, with last issue date."),

    # ------------------------------------------------- 5. Treasurer
    case("50_case_tr", "cash", 5, "Treasurer",
         "Does the bank agree with the books, and can we trust the 13-week forecast?", "Fifth, the treasurer."),
    seg("51_bank", "cash",
        f"Cash and liquidity. [[slnc 200]] Monterrey's bank statement carries a bank fee and a wire from "
        f"{WIRE['counterparty']} [[slnc 150]] that S A P has not booked.",
        "Bank lines not in the books", f"{WIRE['currency']} {WIRE['amount']:,.0f}",
        f"MX01 · fee {FEE['currency']} {FEE['amount']:,.0f} · wire {WIRE['currency']} {WIRE['amount']:,.0f}."),
    seg("52_forecast", "cash",
        f"And Campinas' thirteen-week receipts forecast misses by {pct(FC['wape'] * 100, 0)}, [[slnc 200]] because it "
        "assumes customers pay on the due date.",
        "13-week forecast", f"{FC['wape'] * 100:.0f}% WAPE", "BR01 receipts, weeks 1-4 · over-forecast against actual GL cash."),

    # ------------------------------------------------- How it is built
    seg("70_sources", "data-sources",
        "For the S A P architect: [[slnc 200]] each S A P instance can be E C C, S 4 HANA or S A P B D C, [[slnc 250]] "
        "one canonical model either way.",
        "Data Sources", "ECC · S/4 · BDC", "Per-instance SAP type · 7 augmentation feeds · Apply runs dbt in Snowflake."),
    seg("71_mapping", "field-mapping", "Field mapping shows every canonical column next to its native S A P field and dictionary label.",
        "Field Mapping", "Canonical ↔ native", "ACDOCA + BSEG · BSID / BSIK · FSCM · BDC data products."),
    seg("73_lineage", "lineage", "Sources and lineage: [[slnc 200]] every gold number traces back through D B T to its native table.",
        "Sources & Lineage (dbt)", "dbt DAG", "51 adapters · 25 canonical objects · 21 gold dynamic tables."),
    seg("74_pipeline", "pipeline-3d", "And the same pipeline in three D.", "Pipeline in 3D", "141 source tables",
        "Native tables → adapters → silver → gold → semantic view → agent."),

    # ------------------------------------------------------------- Ask Cortex + close
    seg("80_ask", "ask",
        "Ask Cortex puts the working-capital analyst agent on all of it. [[slnc 250]] Ask where cash is trapped, "
        "[[slnc 200]] and the agent answers with S Q L on the same semantic view.",
        "Ask Cortex", "Cortex Agent", "WORKING_CAPITAL_ENTERPRISE_ANALYST over SEMANTIC.WORKING_CAPITAL_ENTERPRISE; generated live.",
        actions=[("click_button", "Ask the working-capital analyst agent"), ("wait_for_css", ".cortex-md", 150000), ("wait", 1500)]),
    seg("81_close", "ask",
        f"So: [[slnc 150]] up to {money(REL)} of cash identified, [[slnc 150]] across S 4 HANA, E C C and seven systems "
        "around them, [[slnc 200]] in one view, on Snowflake. [[slnc 300]] The public demo is linked at the end.",
        "Working capital: one view", fig(REL), "20 pages · ECC, S/4HANA or BDC · Snowflake, dbt and Cortex.",
        actions=[("scroll", -3000), ("wait", 800)]),
]


# ------------------------------------------------------------------ Ontology & scenarios (shared chapter)
_ONT = F["scenarios"]; _P = _ONT["presets"]["dso-br01"]
from segments_ontology import NAV_ONTOLOGY, chapter  # noqa: E402

NAV.update(NAV_ONTOLOGY)
_at = next(i for i, s in enumerate(SEGMENTS) if s["page"] in ("sources", "data-sources"))
SEGMENTS[_at:_at] = chapter(
    "85", domain='Working Capital Enterprise', nodes=_ONT["ontology"]["nodes"], relationships=_ONT["ontology"]["relationships"],
    actions_spoken='payment terms changes, dunning, payment blocks and safety stock',
    preset_label=_P["label"], shock_spoken="Customers of B R zero one start paying twenty days later.", hit_spoken="cash tied up in B R zero one receivables, [[slnc 200]] then the cash conversion cycle, [[slnc 150]] then liquidity.",
    at_risk=_P["plan"]["exposureUsd"], protected_pct=_P["plan"]["protectedPct"], plan_spoken='changing the payment terms of the customers that slipped.',
    money=money, pct=pct, fig=fig, words=words)
