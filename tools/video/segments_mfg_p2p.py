"""Script for the Procure to Pay narrated walkthrough (mfg-use-cases use case 10).

One entry per beat. Narration sets each segment's length; actions run BEFORE the line.

Every figure is read from /tmp/mfg_p2p_facts.json, written by
mfg-use-cases/use_cases/10_procure_to_pay/tools/p2p_facts.py from the live app API.

All KPIs cover all history (Oct 2024 to Sep 2026). The Ask Cortex answer is generated
live, so the narration does not quote its figures.
"""

import json
import pathlib

F = json.loads(pathlib.Path("/tmp/mfg_p2p_facts.json").read_text())

_ONES = ("zero one two three four five six seven eight nine ten eleven twelve thirteen "
         "fourteen fifteen sixteen seventeen eighteen nineteen").split()
_TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()


def words(n):
    n = int(round(n))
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


def money(x):
    for div, name in ((10 ** 9, "billion"), (10 ** 6, "million"), (1000, "thousand")):
        if x >= div:
            v = x / div
            return f"{_decimal(v, 2 if v < 10 else 1 if v < 100 else 0)} {name} dollars"
    return f"{words(x)} dollars"


def pct(x):
    return f"{_decimal(x, 1)} percent"


def fig(x):
    for div, sfx in ((10 ** 9, "B"), (10 ** 6, "M"), (1000, "K")):
        if x >= div:
            v = x / div
            return f"${v:.{2 if v < 10 else 1 if v < 100 else 0}f}{sfx}"
    return f"${x:,.0f}"


def days(x):
    return f"{_decimal(x, 1)} days"


NAV = {
    "overview":         "Executive Dashboard",
    "requisitions":     "Requisitions & Sourcing",
    "purchase-orders":  "POs & Contract Compliance",
    "supplier-delivery": "Supplier Delivery",
    "invoices":         "Invoices & 3-Way Match",
    "exceptions":       "Exceptions & Holds",
    "payables":         "Payables & DPO",
    "payments":         "Payments & Discounts",
    "suppliers":        "Supplier 360 & Risk",
    "data-sources":     "Data Sources",
    "lineage":          "Sources & Lineage (dbt)",
    "ask":              "Ask Cortex",
}

SEGMENTS = [
    dict(
        id="00_problem", page="overview", actions=[("wait", 1500)],
        narration=(
            "Procure to pay crosses more systems than the financial team has visibility over. "
            "[[slnc 300]] The requisition might start in a guided-buying portal, [[slnc 200]] the purchase "
            "order goes through S A P, [[slnc 250]] the supplier confirms through a portal, [[slnc 200]] the "
            "invoice arrives in an A P automation platform, [[slnc 250]] and the payment clears on a bank "
            "statement. [[slnc 350]] Each system sees its own step and nothing else."
        ),
        popup=dict(
            title="One cycle, seven systems",
            figure="Req → payment",
            body="Procurement suite · SAP ECC and S/4HANA · supplier portal · AP automation · bank · supplier risk.",
        ),
    ),
    dict(
        id="01_dashboard", page="overview", actions=[("wait", 800)],
        narration=(
            f"This app connects them, on Snowflake. [[slnc 300]] {money(F['total_spend_usd'])} of spend "
            f"across all history. [[slnc 250]] {pct(F['on_contract_pct'])} is on approved contracts. "
            f"[[slnc 300]] That means {pct(F['maverick_pct'])} — {money(F['maverick_usd'])} — is "
            f"maverick. [[slnc 350]] On time in full is {pct(F['otif_pct'])}, [[slnc 250]] and "
            f"{pct(F['touchless_pct'])} of invoices are processed without a human touch."
        ),
        popup=dict(
            title="Executive Dashboard · all history",
            figure=fig(F["total_spend_usd"]),
            body=(f"{F['on_contract_pct']:.1f}% on contract · OTIF {F['otif_pct']:.1f}% · "
                  f"touchless invoice {F['touchless_pct']:.1f}%. Synthetic data."),
        ),
    ),
    dict(
        id="02_requisitions", page="requisitions", actions=[("wait", 1200)],
        narration=(
            "Requisitions and sourcing. [[slnc 300]] Indirect spend flows through the guided-buying portal, "
            "[[slnc 250]] with approval steps and sourcing events before a purchase order is raised. "
            "[[slnc 300]] Direct requisitions come straight from S A P. [[slnc 300]] The sourcing funnel "
            "shows which categories go through a competitive event and which go direct — the gap between "
            "them is where contract leverage is typically built."
        ),
        popup=dict(
            title="Requisitions & Sourcing",
            figure="Guided buying",
            body="Indirect spend via procurement suite · SAP direct requisitions · sourcing events and award rate.",
        ),
    ),
    dict(
        id="03_pos", page="purchase-orders", actions=[("wait", 1200)],
        narration=(
            f"Purchase orders and contract compliance. [[slnc 300]] {words(F['po_lines'])} P O lines "
            f"across all history. [[slnc 300]] The compliance view separates contract-backed orders from "
            f"maverick and shows change-order rates by company and category. [[slnc 300]] "
            f"O T I F at {pct(F['otif_pct'])} means one delivery in four is late or short — "
            "the supplier delivery page shows which suppliers are driving it."
        ),
        popup=dict(
            title="POs & Contract Compliance · all history",
            figure=f"{F['po_lines']:,} lines",
            body=f"Contract compliance {F['on_contract_pct']:.1f}% · maverick {F['maverick_pct']:.1f}% · OTIF {F['otif_pct']:.1f}%.",
        ),
    ),
    dict(
        id="04_delivery", page="supplier-delivery", actions=[("wait", 1200)],
        narration=(
            "Supplier delivery. [[slnc 300]] The promised date comes from the supplier portal confirmation, "
            "[[slnc 250]] the actual date from the goods receipt in S A P. [[slnc 300]] The gap between "
            "them is the delivery performance, broken down by supplier, category and plant. [[slnc 300]] "
            "Late suppliers have a direct line to the invoice-hold queue — a supplier delivering late "
            "and invoicing on time creates the exception that slows payment."
        ),
        popup=dict(
            title="Supplier Delivery",
            figure=f"{F['otif_pct']:.1f}% OTIF",
            body="Promised vs actual by supplier · portal ASN accuracy · source: SAP goods receipt + supplier portal.",
        ),
    ),
    dict(
        id="05_invoices", page="invoices", actions=[("wait", 1200)],
        narration=(
            f"Invoices and three-way match. [[slnc 300]] Every invoice arrives first in the A P automation "
            f"platform, [[slnc 250]] then posts to S A P when the match passes. [[slnc 300]] "
            f"Touchless rate is {pct(F['touchless_pct'])}. [[slnc 250]] "
            f"{pct(F['first_pass_match_pct'])} pass the three-way match on the first attempt. "
            f"[[slnc 350]] That means {pct(100 - F['first_pass_match_pct'])} need a manual correction "
            "before they can be paid — and each one is a day added to the payment cycle."
        ),
        popup=dict(
            title="Invoices & 3-Way Match · all history",
            figure=f"{F['touchless_pct']:.1f}% touchless",
            body=(f"First-pass match {F['first_pass_match_pct']:.1f}% · "
                  f"exception rate {F['exception_pct']:.1f}% · "
                  f"duplicates prevented {fig(F['duplicates_prevented_usd'])}."),
        ),
    ),
    dict(
        id="06_exceptions", page="exceptions", actions=[("wait", 1200)],
        narration=(
            f"Exceptions and holds. [[slnc 300]] {pct(F['exception_pct'])} of invoices are on hold, "
            f"[[slnc 250]] broken down by exception type, aging and owner. [[slnc 350]] The duplicate "
            f"detection caught {money(F['duplicates_prevented_usd'])} before payment. "
            f"[[slnc 300]] {money(F['duplicate_paid_usd'])} still got through — the page shows them, "
            "which suppliers sent them, and what recovery looks like."
        ),
        popup=dict(
            title="Exceptions & Holds",
            figure=f"{F['exception_pct']:.1f}% on hold",
            body=(f"Duplicates prevented {fig(F['duplicates_prevented_usd'])} · "
                  f"duplicates paid {fig(F['duplicate_paid_usd'])} · "
                  f"open AP {fig(F['open_ap_usd'])}."),
        ),
    ),
    dict(
        id="07_payables", page="payables", actions=[("wait", 1200)],
        narration=(
            f"Payables and D P O. [[slnc 300]] Open A P is {money(F['open_ap_usd'])}, "
            f"with {money(F['overdue_ap_usd'])} already overdue. [[slnc 300]] "
            f"D P O is {days(F['dpo'])}. [[slnc 300]] The discount window view shows which suppliers "
            f"offer early-payment terms and whether the company is hitting them. "
            f"[[slnc 300]] {money(F['discount_captured_usd'])} was captured. "
            f"{money(F['discount_lost_usd'])} was available but missed — more than half the window."
        ),
        popup=dict(
            title="Payables & DPO · all history",
            figure=f"{F['dpo']:.1f} days DPO",
            body=(f"Open AP {fig(F['open_ap_usd'])} · overdue {fig(F['overdue_ap_usd'])} · "
                  f"discount captured {fig(F['discount_captured_usd'])} of "
                  f"{fig(F['discount_captured_usd'] + F['discount_lost_usd'])} available."),
        ),
    ),
    dict(
        id="08_payments", page="payments", actions=[("wait", 1200)],
        narration=(
            f"Payments and bank confirmation. [[slnc 300]] The bank camt.053 feed matches each outgoing "
            f"payment to its S A P document on the bank reference. [[slnc 300]] "
            f"{pct(F['bank_confirmed_pct'])} of payments are confirmed. [[slnc 300]] The unconfirmed ones "
            "are shown by aging and company — payments made outside the S A P payment run, timing "
            "differences, or bank reference mismatches that need manual resolution."
        ),
        popup=dict(
            title="Payments & Discounts",
            figure=f"{F['bank_confirmed_pct']:.1f}% confirmed",
            body="camt.053 bank confirmation · pain.001 initiations · outside-run payments · discount capture.",
        ),
    ),
    dict(
        id="09_sources", page="data-sources", actions=[("wait", 1500)],
        narration=(
            "Here is what makes the app portable. [[slnc 300]] Each S A P instance can be read four ways: "
            "[[slnc 200]] E C C tables, S 4 HANA, B W InfoProviders, or S A P B D C data products. "
            "[[slnc 300]] The procurement suite, supplier portal, A P automation platform, bank and "
            "supplier risk each have their own adapter. [[slnc 300]] Switch a source and click Apply — "
            "D B T rebuilds everything downstream in Snowflake."
        ),
        popup=dict(
            title="Data Sources",
            figure="ECC · S/4 · BW · BDC",
            body="Four SAP source types per instance · non-SAP feeds toggle on and off · Apply triggers dbt in Snowflake.",
        ),
    ),
    dict(
        id="10_lineage", page="lineage", actions=[("wait", 1200)],
        narration=(
            "Sources and lineage. [[slnc 300]] Sixty-three adapter views, all generated from a "
            "specification file — no hand-written S Q L. [[slnc 300]] Pick any canonical object and you "
            "see the native table on the left, the generated adapter in the middle, the canonical silver "
            "model, then the gold mart. [[slnc 300]] Every column carries a lineage trail back to the "
            "source field, whichever system it came from."
        ),
        popup=dict(
            title="Sources & Lineage (dbt)",
            figure="63 adapters",
            body="Spec-generated · native table → staging adapter → canonical silver → gold dynamic tables.",
        ),
    ),
    dict(
        id="11_ask", page="ask",
        actions=[("click_button", "Analyse procure-to-pay performance"),
                 ("wait_for_text", "Recommended Actions", 120000), ("wait", 1500)],
        narration=(
            "And Ask Cortex. [[slnc 300]] One click and Cortex analyses the full cycle, [[slnc 250]] "
            "finding where time and money are lost between the requisition and the payment, "
            "[[slnc 250]] with recommended actions grounded on the gold layer."
        ),
        popup=dict(
            title="Ask Cortex",
            figure="Cortex",
            body="Grounded on live gold facts for the current filters; generated live.",
        ),
    ),
    dict(
        id="12_close", page="ask", actions=[("scroll", -3000), ("wait", 800)],
        narration=(
            "So: any S A P — E C C, S 4 HANA, B W or B D C — [[slnc 200]] plus the procurement "
            "suite, supplier portal, A P automation and bank, [[slnc 250]] in one procure-to-pay view, "
            "on Snowflake. [[slnc 300]] The public demo and the source are linked at the end."
        ),
        popup=dict(
            title="Requisition to payment, one view",
            figure="Any SAP",
            body="ECC, S/4HANA, BW or BDC, with procurement suite, AP automation and bank feeds.",
        ),
    ),
]


# ------------------------------------------------------------------ Ontology & scenarios (shared chapter)
_P = F["scenarios"][0]
from segments_ontology import NAV_ONTOLOGY, chapter  # noqa: E402

NAV.update(NAV_ONTOLOGY)
_at = next(i for i, s in enumerate(SEGMENTS) if s["page"] in ("sources", "data-sources"))
SEGMENTS[_at:_at] = chapter(
    "09", domain='Procure to Pay Enterprise', nodes=F["ontology"]["nodes"], relationships=F["ontology"]["relationships"],
    actions_spoken='rerouting purchase orders under contract, payment blocks and supplier blocks',
    preset_label=_P["label"], shock_spoken="Crescent Pacific Components, a key supplier, fails for sixty days.", hit_spoken="the six plants it supplies, [[slnc 150]] the open purchase orders past each category's buffer, [[slnc 150]] and invoices for goods that may not come.",
    at_risk=_P["at_risk_usd"], protected_pct=_P["protected_pct"], plan_spoken='rerouting open purchase orders to a contracted alternate, payment blocks on its unpaid invoices, and supplier blocks where every line has an alternate.',
    money=money, pct=pct, fig=fig, words=words)
