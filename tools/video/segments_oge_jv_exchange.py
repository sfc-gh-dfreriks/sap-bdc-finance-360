"""Script for the JV Partner Exchange narrated walkthrough (mfg-use-cases use case 15).

One entry per beat. Narration sets each segment's length; actions run BEFORE the line.

Every figure is read from /tmp/oge_jv_exchange_facts.json, written by
mfg-use-cases/use_cases/15_jv_partner_exchange/tools/jv_exchange_facts.py from the live app
API. The JV tables are simulated in a native SAP shape (BDC has no JVA data products) and no
partner accounts are attached to the share yet. The Ask Cortex answer is generated live, so
the narration does not quote its figures.
"""

import json
import pathlib

from segments_oge_common import SIDEBAR_TAIL, ask, close, fig, lineage, money, pct, words

F = json.loads(pathlib.Path("/tmp/oge_jv_exchange_facts.json").read_text())

NAV = {
    "overview":   "Executive Dashboard",
    "ventures":   "Ventures",
    "jib":        "JIB Billing",
    "cash-calls": "Cash Calls",
    "afes":       "AFEs",
    "disputes":   "Partner Disputes & Audit",
    "sharing":    "Partner Sharing",
    **SIDEBAR_TAIL,
}

SEGMENTS = [
    dict(
        id="00_problem", page="overview", actions=[("wait", 1500)],
        narration=(
            "Every upstream operator sends the same thing to its partners every month: [[slnc 200]] a joint "
            "interest billing statement, as a P D F. [[slnc 300]] The partner re-keys it, questions a line, "
            "and pays late. [[slnc 300]] So: what does each partner owe us, [[slnc 200]] what are they "
            "disputing, [[slnc 200]] and can we share it with them securely instead?"
        ),
        popup=dict(title="Partner ledger", figure="JIB · cash calls",
                   body="Two SAP instances · JV partner portal · Snowflake secure share. Synthetic data."),
    ),
    dict(
        id="01_dashboard", page="overview", actions=[("wait", 800)],
        narration=(
            f"The executive dashboard puts the partner ledger on one screen. [[slnc 300]] "
            f"{money(F['billed_to_partners_usd'])} billed to partners, [[slnc 200]] {money(F['received_usd'])} "
            f"received. [[slnc 300]] {money(F['open_balance_usd'])} is still open, [[slnc 200]] and "
            f"{money(F['overdue_usd'])} of that is overdue, [[slnc 200]] most of it in the Gulf of Mexico."
        ),
        popup=dict(title="Executive Dashboard", figure=fig(F["open_balance_usd"]) + " open",
                   body=f"Billed {fig(F['billed_to_partners_usd'])} · received {fig(F['received_usd'])} · "
                        f"overdue {fig(F['overdue_usd'])} (GoM {fig(F['gom_overdue_usd'])})."),
    ),
    dict(
        id="02_ventures", page="ventures", actions=[("wait", 1200)],
        narration=(
            f"Ventures shows where those bills come from. [[slnc 300]] {money(F['gross_jv_cost_usd'])} of gross "
            f"cost across {words(F['ventures'])} joint ventures, [[slnc 200]] cut back to each partner's "
            "working interest."
        ),
        popup=dict(title="Ventures", figure=fig(F["gross_jv_cost_usd"]),
                   body=f"{F['ventures']} ventures · {F['partners']} partners · {F['afes']} AFEs."),
    ),
    dict(
        id="03_jib", page="jib", actions=[("wait", 1200)],
        narration=(
            f"On J I B billing, only {pct(F['jib_on_time_pct'], 0)} of statements are paid on time. "
            f"[[slnc 300]] The average partner takes {words(F['jib_avg_days_to_pay'])} days. [[slnc 200]] "
            f"{F['slowest_payer'].replace(' Inc.', '')} takes {words(F['slowest_payer_days'])}."
        ),
        popup=dict(title="JIB Billing", figure=f"{F['jib_on_time_pct']:.0f}% on time",
                   body=f"{F['jib_statements']} statements · avg {F['jib_avg_days_to_pay']:.1f} days to pay · "
                        f"slowest {F['slowest_payer']} {F['slowest_payer_days']:.0f} days."),
    ),
    dict(
        id="04_cash", page="cash-calls", actions=[("wait", 1200)],
        narration=(
            f"Cash calls tell the same story. [[slnc 300]] Only {pct(F['cash_call_on_time_pct'], 0)} arrive "
            "on time, [[slnc 200]] so the operator pre-funds partner capital."
        ),
        popup=dict(title="Cash Calls", figure=f"{F['cash_call_on_time_pct']:.0f}% on time",
                   body=f"{F['cash_calls']} cash calls · {fig(F['cash_called_usd'])} called · "
                        f"{F['cash_calls_paid_late']} paid late."),
    ),
    dict(
        id="05_afes", page="afes", actions=[("wait", 1200)],
        narration=(
            f"The A F E page shows why partners push back. [[slnc 300]] {words(F['afes_over_10pct'])} A F Es "
            f"are more than ten percent over budget, [[slnc 200]] and the portal records "
            f"{words(F['afe_non_consents'])} non-consent ballots."
        ),
        popup=dict(title="AFEs", figure=f"{F['afes_over_10pct']} over 10%",
                   body=f"Overrun {fig(F['afe_overrun_usd'])} · worst {F['worst_afe']} "
                        f"+{F['worst_afe_variance_pct']:.1f}% · {F['afe_non_consents']} non-consents."),
    ),
    dict(
        id="06_disputes", page="disputes", actions=[("wait", 1200)],
        narration=(
            f"Disputes and audit claims come in from the portal. [[slnc 300]] {words(F['disputes'])} disputes "
            f"so far, [[slnc 200]] {words(F['open_disputes'])} still open, [[slnc 200]] and "
            f"{F['top_dispute_reason'].lower()}s are the biggest reason."
        ),
        popup=dict(title="Partner Disputes & Audit", figure=f"{F['disputes']} disputes",
                   body=f"{F['open_disputes']} open · disputed {fig(F['disputed_total_usd'])} · "
                        f"{F['audit_items']} audit items, {fig(F['audit_open_usd'])} open."),
    ),
    dict(
        id="07_sharing", page="sharing", actions=[("wait", 1500)],
        narration=(
            "Now the part that replaces the P D F. [[slnc 300]] Partner sharing shows a Snowflake share with "
            "secure views and a row access policy, [[slnc 200]] so each partner sees only its own statements, "
            "cash calls and balances. [[slnc 300]] No partner accounts are attached yet; [[slnc 200]] the "
            "view shown is a simulated partner."
        ),
        popup=dict(title="Partner Sharing", figure=f"{F['share_objects']} objects",
                   body=f"Share {F['share_name']} · row access by partner · consumers: {F['share_consumers']} "
                        "(simulated partner preview)."),
    ),
    dict(
        id="08_sources", page="data-sources", actions=[("wait", 1500)],
        narration=(
            "One honest note on the source. [[slnc 300]] S A P B D C has no data products for joint venture "
            "accounting, [[slnc 200]] so the J V tables here are simulated in a native shape. [[slnc 300]] "
            "The data sources page shows the gap, [[slnc 200]] and switching a slot to B W or B D C rebuilds "
            "everything with D B T."
        ),
        popup=dict(title="Data Sources", figure="ECC · S/4 · BW · BDC",
                   body="JVA has no BDC data product · JV tables simulated in native shape · Apply runs dbt."),
    ),
    lineage(),
    ask("Analyse JV partner balances", "One click and Cortex looks across billing, cash calls, A F Es and "
        "disputes for which partners need attention."),
    close("The partner ledger, [[slnc 200]] on any S A P, [[slnc 200]] shared securely on Snowflake instead "
          "of a P D F.", "Partner ledger, shared", "Any SAP",
          "JVA on ECC, S/4HANA or BW, with the partner portal and a Snowflake secure share."),
]
