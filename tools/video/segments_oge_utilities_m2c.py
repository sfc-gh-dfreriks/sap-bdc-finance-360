"""Script for the Utilities Meter-to-Cash narrated walkthrough (mfg-use-cases use case 16).

One entry per beat. Narration sets each segment's length; actions run BEFORE the line.

Every figure is read from /tmp/oge_utilities_m2c_facts.json, written by
mfg-use-cases/use_cases/16_utilities_meter_to_cash/tools/utilities_m2c_facts.py from the live
app API. All KPIs cover all history (Oct 2024 to Sep 2026). The Ask Cortex answer is
generated live, so the narration does not quote its figures.
"""

import json
import pathlib

from segments_oge_common import SIDEBAR_TAIL, ask, close, fig, lineage, money, num, pct, words

F = json.loads(pathlib.Path("/tmp/oge_utilities_m2c_facts.json").read_text())
K, N, S = F["kpis"], F["kpis_by_territory"]["Northern"], F["kpis_by_territory"]["Southern"]
MR, VE, BG, BD = F["meter_reading"], F["validation"], F["bill_generation"], F["bill_delivery"]
PC, EC, CT, FR = F["payment_collection"], F["exceptions_collections"], F["cycle_times"], F["friction"]
DSO = PC["dso_by_payer_channel"]
GW = PC["auto_cash_by_gateway"]
MRU_NO = int(MR["worst_mru"].split("MRU")[-1])

NAV = {
    "overview":               "Meter-to-Cash Cockpit",
    "meter-reading":          "1 · Meter Reading",
    "validation":             "2 · Validation (VEE)",
    "bill-generation":        "4 · Bill Generation",
    "bill-delivery":          "5 · Bill Delivery",
    "payment-collection":     "6 · Payment Collection",
    "exceptions-collections": "7 · Exceptions & Collections",
    "cycle-times":            "Cycle Times",
    **SIDEBAR_TAIL,
}


def days(x):
    return f"{pct(x).replace(' percent', '')} days"


SEGMENTS = [
    dict(
        id="00_problem", page="overview", actions=[("wait", 1500)],
        narration=(
            "Every utility asks the same question. [[slnc 300]] Between the meter and the bank, "
            "[[slnc 200]] where do we lose time and money? [[slnc 350]] The answer is spread across the A M I "
            "head end, S A P I S U billing, F I C A receivables, the print and e-bill vendors and the lockbox bank."
        ),
        popup=dict(title="Meter to bank", figure="7 stages",
                   body="AMI head-end · SAP IS-U billing · FI-CA · bill delivery vendors · payments gateway."),
    ),
    dict(
        id="01_cockpit", page="overview", actions=[("wait", 800)],
        narration=(
            f"This app follows the whole cycle in Snowflake, for a fictional utility with synthetic data. "
            f"[[slnc 300]] Seven stages: [[slnc 200]] {num(F['mros'])} meter read orders become "
            f"{num(F['bills'])} bills, [[slnc 200]] {money(F['billed_usd'])} billed, [[slnc 200]] and "
            f"about {words(round(F['payments'] / 1000))} thousand payments. [[slnc 300]] Ten K P I tiles sit against industry benchmarks: "
            f"[[slnc 200]] D S O is {days(K['dso'])}, [[slnc 200]] billing accuracy {pct(K['billing_accuracy'])}."
        ),
        popup=dict(title="Meter-to-Cash Cockpit · all history", figure=fig(F["billed_usd"]),
                   body=f"{F['mros']:,} read orders → {F['bills']:,} bills → {F['payments']:,} payments · "
                        f"DSO {K['dso']:.1f} d · accuracy {K['billing_accuracy']:.1f}%. Synthetic data."),
    ),
    dict(
        id="02_friction", page="overview", actions=[("scroll_to", "Where is the friction?"), ("wait", 1000)],
        narration=(
            f"The friction panel ranks the stages by their gap to best in class. [[slnc 300]] "
            f"{FR[0]['stage']} is first, [[slnc 200]] {words(round(FR[0]['gap_pct']))} percent off target. "
            f"[[slnc 250]] Then {FR[1]['stage'].replace('&', 'and')}, [[slnc 200]] and {FR[2]['stage']}."
        ),
        popup=dict(title="Where is the friction?", figure=FR[0]["stage"],
                   body=" · ".join(f"{x['stage']} {x['gap_pct']:.0f}%" for x in FR[:4]) + " off target."),
    ),
    dict(
        id="03_reading", page="meter-reading", actions=[("wait", 1200)],
        narration=(
            f"Stage one, meter reading. [[slnc 300]] {pct(MR['success_pct'])} of reads succeed. "
            f"[[slnc 250]] But one Southern route, M R U {words(MRU_NO)}, succeeds only "
            f"{pct(MR['worst_mru_success_pct'])} of the time, [[slnc 200]] mostly communication failures."
        ),
        popup=dict(title="1 · Meter Reading", figure=f"{MR['success_pct']}%",
                   body=f"{MR['mrus']} MRUs · worst {MR['worst_mru']} at {MR['worst_mru_success_pct']}% · "
                        f"{MR['worst_mru_comms_failures']} comms failures."),
    ),
    dict(
        id="04_vee", page="validation", actions=[("wait", 1200)],
        narration=(
            f"Validation, V E E. [[slnc 300]] First pass is {pct(VE['first_pass_pct'])}, [[slnc 200]] inside "
            f"the benchmark, [[slnc 200]] but it drops to {pct(VE['winter_first_pass_pct'])} in winter. "
            f"[[slnc 250]] {num(VE['exceptions'])} reads went to the manual queue."
        ),
        popup=dict(title="2 · Validation (VEE)", figure=f"{VE['first_pass_pct']}%",
                   body=f"Winter {VE['winter_first_pass_pct']}% vs {VE['other_first_pass_pct']}% · "
                        f"{VE['exceptions']:,} manual exceptions · {VE['resolve_hours']} h to resolve."),
    ),
    dict(
        id="05_billgen", page="bill-generation", actions=[("wait", 1200)],
        narration=(
            f"Bill generation. [[slnc 300]] Billing accuracy is {pct(BG['accuracy_pct'])}, [[slnc 200]] with "
            f"{num(BG['reversed'])} reversals. [[slnc 250]] {pct(BG['outsorted_pct'])} of bills are outsorted, "
            f"[[slnc 200]] and {words(round(BG['outsorted_estimated_pct']))} percent of those carry an estimated read."
        ),
        popup=dict(title="4 · Bill Generation", figure=f"{BG['accuracy_pct']}%",
                   body=f"{BG['reversed']:,} reversals · {BG['outsorted']:,} outsorted ({BG['outsorted_pct']}%) · "
                        f"{BG['outsorted_estimated_pct']:.0f}% estimated-read."),
    ),
    dict(
        id="06_delivery", page="bill-delivery", actions=[("wait", 1200)],
        narration=(
            f"Bill delivery is the biggest gap. [[slnc 300]] In the North, a bill reaches the customer "
            f"{days(N['read_to_delivery'])} after the meter read. [[slnc 250]] In the South it takes "
            f"{days(S['read_to_delivery'])}, [[slnc 200]] a legacy operation still mostly on paper."
        ),
        popup=dict(title="5 · Bill Delivery", figure=f"{S['read_to_delivery']:.1f} d",
                   body=f"Read → delivered Northern {N['read_to_delivery']:.1f} d · Southern {S['read_to_delivery']:.1f} d · "
                        f"digital share {BD['digital_share_pct']}%."),
    ),
    dict(
        id="07_payment", page="payment-collection", actions=[("wait", 1500)],
        narration=(
            f"Payment collection. [[slnc 300]] Auto pay customers run a D S O of {days(DSO['Autopay'])}. "
            f"[[slnc 200]] Lockbox payers run {days(DSO['Lockbox'])}. [[slnc 300]] Cash application is automatic "
            f"for {pct(PC['auto_cash_pct'])} of payments, [[slnc 200]] but only {pct(GW['Lockbox Bank'])} at the lockbox."
        ),
        popup=dict(title="6 · Payment Collection", figure=f"{PC['auto_cash_pct']}% auto",
                   body=f"DSO AutoPay {DSO['Autopay']} d · wallet {DSO['Digital Wallet']} d · lockbox {DSO['Lockbox']} d · "
                        f"lockbox auto cash {GW['Lockbox Bank']}%."),
    ),
    dict(
        id="08_collections", page="exceptions-collections", actions=[("wait", 1500)],
        narration=(
            f"Exceptions and collections. [[slnc 300]] Write-offs are {pct(EC['write_off_pct'], 2)} of billed, "
            f"[[slnc 200]] under the one percent benchmark. [[slnc 250]] But {words(round(EC['breakage_pct']))} percent "
            "of payment arrangements break, [[slnc 200]] worse in the South."
        ),
        popup=dict(title="7 · Exceptions & Collections", figure=f"{EC['write_off_pct']}% write-off",
                   body=f"Write-offs {fig(EC['write_off_usd'])} · {EC['arrangements_broken']} of {EC['arrangements_created']} "
                        f"arrangements broken ({EC['breakage_pct']}%)."),
    ),
    dict(
        id="09_cycle", page="cycle-times", actions=[("wait", 1200)],
        narration=(
            f"Cycle times put it together. [[slnc 300]] Read to bill, bill to invoice, invoice to delivered, "
            f"[[slnc 200]] and then {days(CT['invoice_to_payment'])} from invoice to payment."
        ),
        popup=dict(title="Cycle Times", figure=f"{CT['read_to_delivery']:.1f} d",
                   body=f"Read → bill {CT['read_to_bill']} d · bill → delivered {CT['bill_to_delivery']} d · "
                        f"invoice → payment {CT['invoice_to_payment']} d."),
    ),
    dict(
        id="10_sources", page="data-sources", actions=[("wait", 1500)],
        narration=(
            "Now the technical point. [[slnc 300]] S A P instance A runs on E C C, instance B on S 4 HANA, "
            "[[slnc 200]] and each can switch to B W or S A P B D C. [[slnc 300]] B D C has no I S U data products, "
            "[[slnc 200]] so meter reads and receivables need the I S U tables."
        ),
        popup=dict(title="Data Sources", figure="ECC · S/4 · BW · BDC",
                   body="Four SAP source types per instance plus AMI, weather, engagement and payments gateway."),
    ),
    lineage("[[slnc 250]] The I S U tables in this demo are simulated; in a project, the adapters point at your own tables."),
    ask("Analyse meter-to-cash performance", "One click and Cortex looks across all seven stages for where "
        "time and money are lost."),
    close("So: meter reading to cash in the bank, [[slnc 200]] seven stages, ten K P Is, [[slnc 200]] on any "
          "S A P, [[slnc 200]] in one view on Snowflake.", "Meter to bank, one view", "Any SAP",
          "ECC, S/4HANA, BW or BDC, with AMI, engagement and payments gateway feeds."),
]
