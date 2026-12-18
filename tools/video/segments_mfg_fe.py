"""Script for the Finance Enterprise narrated walkthrough (mfg-use-cases use case 12).

One entry per beat. Narration sets each segment's length; actions run BEFORE the line, so every on-screen change
(a format, a tab, a drill) has its own segment.

Every figure is read from /tmp/mfg_fe_facts.json, written by
mfg-use-cases/use_cases/12_finance_enterprise/tools/fe_facts.py from the live app (port 3028).
P&L figures are trailing twelve months to October 2026; balances are at 31 October 2026; cash at 30 November 2026.
The Ask Cortex answer is generated live, so the narration does not quote its figures.
"""

import json
import pathlib

F = json.loads(pathlib.Path("/tmp/mfg_fe_facts.json").read_text())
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
    "ask": "Ask Cortex",
    "overview": "Overview / P&L",
    "income-statement": "Income Statement",
    "profitability": "Profitability",
    "plan": "Budget vs Actual",
    "balance-sheet": "Balance Sheet",
    "bs-statement": "Balance Sheet (Statement)",
    "general-ledger": "General Ledger & Journals",
    "subledger": "Subledger Accounting",
    "working-capital": "Working Capital",
    "cash": "Cash & Treasury",
    "fx": "FX",
    "close": "Close & Controls",
    "intercompany": "Intercompany",
    "tax-expense": "Tax & T&E",
    "data-sources": "Data Sources",
    "field-mapping": "Field Mapping",
    "sap-metadata": "SAP Metadata",
    "lineage": "Sources & Lineage (dbt)",
    "pipeline-3d": "Pipeline in 3D",
}

REV, GM, EBITDA, NI = kv("overview", "Revenue"), kv("overview", "Gross margin"), kv("overview", "EBITDA margin"), kv("overview", "Net income")
CLOSE_BY = {r["name"]: r["v"] for r in P["close"]["Average workdays to close by company"]}
MANUAL_BY = {r["name"]: r["v"] for r in P["close"]["Manual JE share by company"]}
EXC = F["close_exceptions"]
HIGH = [e for e in EXC if e["severity"] == "HIGH"]
RIDGE = P["working-capital"]["Customers with the most overdue AR"][0]
SUSP = P["close"]["Reconciliation exceptions"][0]
BRK = int(kv("subledger/tieout", "Breaks"))
JL = int(F["volumes"]["journal_lines"])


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
        "Most groups close the books on more than one E R P. [[slnc 300]] S 4 HANA runs the core entities, "
        "[[slnc 200]] E C C runs the acquired ones, [[slnc 250]] and reconciliations, the intercompany hub, the close "
        "checklist, plan, treasury, bank, audit, tax, leases and revenue each live in their own system.",
        "Two SAPs, thirteen finance systems", "Record to report",
        "S/4HANA ACDOCA · ECC BKPF / BSEG / FAGLFLEXA · reconciliation · IC hub · close · plan · treasury · bank · audit · credit · tax · T&E · leases · revenue."),
    seg("01_promise", "overview",
        "Finance Enterprise puts all of it into one governed model on Snowflake, [[slnc 250]] and answers one question: "
        "[[slnc 200]] how profitable, liquid and well controlled is the group, [[slnc 200]] and what should finance fix "
        "first? [[slnc 350]] We will walk it through six people who use it.",
        "The business question", "Profitable · liquid · controlled",
        "Six persona use cases · 20 pages · one semantic view and one Cortex agent. Synthetic data, Apex Flow Technologies."),

    # ------------------------------------------------- 1. CFO
    case("10_case_cfo", "overview", 1, "CFO",
         "How is the group performing across every entity and ERP, and where are the risks?",
         "First, the C F O. [[slnc 250]] One consolidated view, [[slnc 150]] across S 4 HANA and E C C entities."),
    seg("11_pnl", "overview",
        f"Group revenue is {money(REV)} over the trailing twelve months, [[slnc 250]] after intercompany elimination. "
        f"[[slnc 250]] Gross margin {pct(GM)}, [[slnc 200]] EBITDA margin {pct(EBITDA)}, [[slnc 200]] "
        f"and net income {money(NI)}.",
        "Overview / P&L", fig(REV),
        f"TTM to Oct 2026, GROUP · GM {GM:.1f}% · EBITDA {EBITDA:.1f}% · NI {fig(NI)}."),
    seg("12_bs", "balance-sheet",
        f"The balance sheet: [[slnc 200]] total assets {money(kv('balance-sheet', 'Total assets'))}, [[slnc 200]] "
        f"return on equity {pct(kv('balance-sheet', 'Return on equity'))}, [[slnc 200]] and debt to equity "
        f"{_decimal(kv('balance-sheet', 'Debt to equity'), 2)}.",
        "Balance Sheet", fig(kv("balance-sheet", "Total assets")),
        f"31 Oct 2026 · equity {fig(kv('balance-sheet', 'Equity'))} · ROE {kv('balance-sheet', 'Return on equity'):.1f}% · "
        f"current ratio {kv('balance-sheet', 'Current ratio'):.1f}."),
    seg("13_bsstmt", "bs-statement",
        "The same balance sheet as a classified statement, [[slnc 200]] with equity split into share capital, "
        "[[slnc 150]] retained earnings and the translation reserve, [[slnc 200]] and every line drills to accounts, "
        "customers and vendors.",
        "Balance Sheet (Statement)", "Classified", "Share capital · retained earnings · CTA · IC eliminated · balance check row."),
    seg("14_bscommon", "bs-statement",
        "Switch it to common size, [[slnc 150]] each line as a share of total assets.",
        "Balance Sheet (Statement)", "Common-size", "% of total assets, per company or the group.",
        actions=fmt("common")),
    seg("15_value_cfo", "overview",
        "The value for the C F O: [[slnc 200]] board-ready group numbers, [[slnc 150]] without a consolidation "
        "spreadsheet, [[slnc 200]] the same day the books close.",
        "Business value", fig(NI) + " net income", "Consolidated P&L and balance sheet across S/4HANA and ECC, after elimination."),

    # ------------------------------------------------- 2. Group controller
    case("20_case_ctrl", "close", 2, "Group controller",
         "Which entity slows the close, and what blocks October from closing cleanly?",
         "Second, the group controller."),
    seg("21_close", "close",
        f"Close and controls. [[slnc 250]] The Brazilian entity on E C C takes {_decimal(CLOSE_BY['BR01'], 1)} workdays to "
        f"close, [[slnc 200]] with {pct(MANUAL_BY['BR01'])} manual journals, [[slnc 250]] against "
        f"{_decimal(CLOSE_BY['US01'], 1)} days in Houston.",
        "Close & Controls", f"{CLOSE_BY['BR01']:.1f} days",
        f"BR01 {CLOSE_BY['BR01']:.1f} workdays, {MANUAL_BY['BR01']:.1f}% manual JEs · US01 {CLOSE_BY['US01']:.1f} / {MANUAL_BY['US01']:.1f}%."),
    seg("22_suspense", "close",
        f"And a suspense account in Stuttgart has carried an unexplained {money(SUSP['unexplained_usd'])} since June.",
        "Reconciliation exception", fig(SUSP["unexplained_usd"]), "DE01 199900 suspense · oldest item 152 days."),
    seg("23_ic", "intercompany",
        f"Intercompany. [[slnc 250]] Monterrey's receivable from Houston is {money(kv('intercompany', 'Balance difference'))} "
        "more than Houston's payable. [[slnc 250]] The hub explains why: [[slnc 150]] goods in transit at cut-off.",
        "Intercompany", fig(kv("intercompany", "Balance difference")), "MX01 -> US01 · GIT_CUTOFF: invoiced 30 Oct, received 3 Nov."),
    seg("24_tieout", "subledger",
        f"Subledger accounting ties every subledger to its G L control account. [[slnc 250]] {words(BRK).capitalize()} of twenty eight "
        "cells break at the end of October.",
        "Subledger Accounting · tie-out", f"{BRK} breaks",
        K["subledger/tieout"]["Breaks"]["hint"]),
    seg("25_breakdrill", "subledger",
        "Click the Brazilian fixed asset break: [[slnc 200]] an invoice posted to the asset account with no asset behind it, "
        "[[slnc 200]] one point one nine million dollars.",
        "Fixed assets break", "BR01 · USD -1.19M", "FB60 0100003464 to 150000 with no ANLA / ANEP record.",
        actions=[("click_css", "td button:has-text('BRL')"), ("wait", 2500)]),
    seg("26_assets", "subledger",
        "The fixed asset tab rolls the register forward, [[slnc 150]] company, asset class and asset, against the G L.",
        "Fixed assets", "Roll-forward", "Additions, depreciation, transfers, NBV vs GL 150000 / 159000.",
        actions=tab("Fixed assets")),
    seg("27_inventory", "subledger",
        "Inventory valuation compares the material ledger with the G L, [[slnc 200]] and finds a Canadian price difference "
        "that was never posted.",
        "Inventory valuation", "CAD 48,250", "CA01 FG-IND-001 / CAP1 · CKMLCR price difference not posted.",
        actions=tab("Inventory valuation")),
    seg("28_leases", "subledger",
        "Leases, under I F R S sixteen, [[slnc 200]] show a Stuttgart lease modification booked in the lease system "
        "but not yet in the ledger.",
        "Leases (IFRS 16)", "EUR 333,200", "DE01 L-DE01-004 · ROU and liability, GL posting planned for November.",
        actions=tab("Leases (IFRS 16)")),
    seg("29_revenue", "subledger",
        "And revenue, under A S C six oh six, [[slnc 200]] catches a Houston service obligation recognised in October "
        "and invoiced in November.",
        "Revenue (ASC 606)", "USD 45,161", "US01 · RevPro recognised in October, GL invoice 0100009721 posted 2 Nov.",
        actions=tab("Revenue (ASC 606)")),
    seg("2a_closeexc", "general-ledger",
        f"The general ledger page brings it together as financial close exceptions: [[slnc 200]] {words(len(EXC))} open "
        f"for October, [[slnc 150]] {words(len(HIGH))} of them high severity, [[slnc 200]] each with the S A P transaction "
        "that fixes it.",
        "Financial Close Exceptions", f"{len(EXC)} open",
        f"{len(HIGH)} high: BR01 asset posting without asset · DE01 suspense · MX01 IC mismatch.",
        actions=tab("Financial Close Exceptions")),
    seg("2b_value_ctrl", "close",
        "The value: [[slnc 200]] every break and exception found and owned before the period is locked, "
        "[[slnc 200]] not at the audit.",
        "Business value", "Faster, cleaner close", "Close exceptions, subledger breaks and IC mismatches in one place."),

    # ------------------------------------------------- 3. Treasurer
    case("30_case_tre", "cash", 3, "Treasurer",
         "Where is our cash, does the bank agree with the books, and how exposed are we to FX?",
         "Third, the treasurer."),
    seg("31_cash", "cash",
        f"Cash and treasury. [[slnc 250]] Book cash is {money(kv('cash', 'Book cash'))}, [[slnc 200]] and liquidity, "
        f"with revolver headroom, {money(kv('cash', 'Liquidity'))}.",
        "Cash & Treasury", fig(kv("cash", "Book cash")), f"30 Nov 2026 · liquidity {fig(kv('cash', 'Liquidity'))}."),
    seg("32_b2b", "cash",
        f"In Houston the bank shows {words(kv('cash', 'Bank minus book'))} dollars more than the books: "
        "[[slnc 200]] a bank fee nobody booked, [[slnc 150]] and a customer receipt nobody applied.",
        "Bank-to-book", fig(kv("cash", "Bank minus book")), "US01 · fee USD -18,450 · unapplied receipt USD +430,800."),
    seg("33_fx", "fx",
        f"F X. [[slnc 250]] When the Brazilian real fell from about five to six per dollar, [[slnc 200]] translation took "
        f"{money(kv('fx', 'BR01 CTA, Mar-Jun 2026'))} out of Brazilian equity, [[slnc 200]] and the peso "
        f"{money(kv('fx', 'MX01 CTA, Mar-Jun 2026'))} from Mexico.",
        "FX translation", fig(kv("fx", "BR01 CTA, Mar-Jun 2026")),
        f"BR01 CTA Mar-Jun 2026 · MX01 {fig(kv('fx', 'MX01 CTA, Mar-Jun 2026'))}."),
    seg("34_exposure", "fx",
        f"Open foreign-currency exposure is {money(kv('fx', 'Open FX exposure'))}, [[slnc 150]] by company and currency.",
        "Open FX exposure", fig(kv("fx", "Open FX exposure")), "Open items not in local currency.",
        actions=[("scroll", 900), ("wait", 1200)]),
    seg("35_value_tre", "cash",
        "The value: [[slnc 200]] daily proof that the bank agrees with the books, [[slnc 200]] and F X exposure sized for "
        "hedging.",
        "Business value", "Bank = book, daily", "Bank-to-book, liquidity and FX exposure across five currencies."),

    # ------------------------------------------------- 4. FP&A
    case("40_case_fpa", "plan", 4, "FP&A lead",
         "How good are our forecasts, and which segments and customers drive margin?",
         "Fourth, F P and A."),
    seg("41_plan", "plan",
        f"Budget versus actual. [[slnc 250]] The budget missed revenue by a mean {pct(kv('plan', 'Revenue MAPE, BUDGET'))} "
        f"a month. [[slnc 200]] The third-quarter forecast is within {pct(kv('plan', 'Revenue MAPE, FCST_Q3'))}.",
        "Budget vs Actual", f"{kv('plan', 'Revenue MAPE, BUDGET'):.1f}% MAPE",
        f"Budget {kv('plan', 'Revenue MAPE, BUDGET'):.1f}% · Q1 {kv('plan', 'Revenue MAPE, FCST_Q1'):.1f}% · "
        f"Q2 {kv('plan', 'Revenue MAPE, FCST_Q2'):.1f}% · Q3 {kv('plan', 'Revenue MAPE, FCST_Q3'):.1f}%."),
    seg("42_is_multi", "income-statement",
        "The income statement comes in eight formats on the same numbers. [[slnc 250]] Multi-step first, "
        "[[slnc 150]] gross profit, EBITDA and pre-tax subtotals.",
        "Income Statement", "8 formats", "Multi-step · single-step · comparative · common-size · variance · segmented · driver · composite."),
    seg("43_is_comp", "income-statement",
        "Comparative, [[slnc 150]] this period against last year.",
        "Income Statement · comparative", "vs PY", "Months, quarters or period vs prior year.",
        actions=fmt("comparative")),
    seg("44_is_var", "income-statement",
        "Variance against budget or any forecast version.",
        "Income Statement · variance", "vs BUDGET", "Actual vs BUDGET, FCST_Q1-Q3 or prior year.",
        actions=fmt("variance")),
    seg("45_is_seg", "income-statement",
        "Segmented, with contribution margin [[slnc 150]] and an eliminations column.",
        "Income Statement · segmented", "Contribution", "Columns by segment or company code.",
        actions=fmt("segmented")),
    seg("46_is_drv", "income-statement",
        "And driver based: [[slnc 150]] volume times price, [[slnc 150]] bridged from last year.",
        "Income Statement · driver-based", "Volume × price", "Volume, price and unit cost effects vs prior year.",
        actions=fmt("driver")),
    seg("47_profit", "profitability",
        "Profitability breaks gross margin down by segment, product and customer, [[slnc 200]] and shows purchase price "
        "variance rising from March.",
        "Profitability", f"{kv('profitability', 'Gross margin'):.1f}% at std cost",
        "Gross margin by segment, product and customer · PPV trend."),
    seg("48_value_fpa", "plan",
        "The value: [[slnc 200]] every format F P and A presents, from one governed set of numbers, [[slnc 150]] and "
        "forecast accuracy measured, not argued.",
        "Business value", "One set of numbers", "Eight statement formats · forecast MAPE by version."),

    # ------------------------------------------------- 5. Internal audit / SOX
    case("50_case_audit", "close", 5, "Internal audit / SOX lead",
         "Which controls failed, what did they cost, and can we test every journal?",
         "Fifth, internal audit."),
    seg("51_controls", "close",
        f"{words(kv('close', 'Open control deficiencies')).capitalize()} control deficiencies are open. [[slnc 250]] "
        "Brazil's manual journal review failed in the third quarter, [[slnc 200]] and it is linked to an audit adjustment of "
        "zero point seven one million dollars, [[slnc 150]] and to the S A P document.",
        "Controls and audit", f"{int(kv('close', 'Open control deficiencies'))} deficiencies",
        "BR01 R2R-04 · DEF-2026-014 · AA-2026-007 BRL 4.2M (USD 0.71M) · doc 0100003505.",
        actions=[("scroll_to", "Control deficiencies"), ("wait", 1200)]),
    seg("52_balances", "general-ledger",
        "The general ledger uses S A P's own report names. [[slnc 200]] G L account balances, as in F A G L B zero three.",
        "G/L Account Balances", "FAGLB03", "Opening, debits, credits, closing by company, ledger 0L / 2L, account, month."),
    seg("53_trial", "general-ledger",
        "The trial balance, [[slnc 150]] netting to zero per company and ledger.",
        "Trial Balance", "S_ALR_87012277", "Debits = credits per company, period and ledger.",
        actions=tab("Trial Balance (S_ALR_87012277)")),
    seg("54_analyzer", "general-ledger",
        f"The journal entry analyzer covers the full population: [[slnc 200]] {words(JL)} journal lines, "
        "[[slnc 150]] by S A P component, business transaction and user.",
        "Journal Entry Analyzer", f"{JL:,} lines", "Manual share, reversals and users per company and month.",
        actions=tab("Journal Entry Analyzer (S_ALR_87012287)")),
    seg("55_docflow", "general-ledger",
        "Document flow traces any posting back to its source event, [[slnc 150]] as F B zero three does.",
        "Document Flow", "FB03", "Source event -> accounting document -> G/L accounts.",
        actions=tab("Document Flow (FB03)")),
    seg("56_gaps", "general-ledger",
        "The document number gap check finds three numbers missing from Brazil's legal sequence, [[slnc 200]] and one "
        "posted out of order.",
        "Document Number Gaps", "3 missing",
        "BR01 ZFI_DOCSEQ range 50: 5000000232-234 missing · 5000000236 out of order.",
        actions=tab("Document Number Gaps (RFBNUM00)")),
    seg("57_accdet", "general-ledger",
        f"Account determination shows the {words(F['volumes']['accdet_rules'])} rules [[slnc 150]] that decide which "
        "account every automatic posting hits.",
        "Account Determination", f"{int(F['volumes']['accdet_rules'])} rules", "OBYC · AO90 · VKOA · T030 · T095 · C001.",
        actions=tab("Account Determination (OBYC / AO90 / VKOA)")),
    seg("58_parked", "general-ledger",
        "And two documents in Houston are parked, not posted: [[slnc 200]] a vendor invoice of ninety six thousand three "
        "hundred and twenty dollars, [[slnc 150]] and a bonus accrual of two hundred and forty eight thousand five hundred.",
        "Parked documents", "USD 344,820", "US01 0100010710 FV60 USD 96,320 · 0100010711 FBV1 USD 248,500.",
        actions=tab("Financial Close Exceptions")),
    seg("59_value_audit", "general-ledger",
        "The value: [[slnc 200]] full-population journal testing and control evidence tied to S A P documents, "
        "[[slnc 150]] instead of samples.",
        "Business value", "100% of journals", "Every journal line tested · findings tied to SAP documents."),

    # ------------------------------------------------- 6. AR / AP shared services
    case("60_case_ss", "working-capital", 6, "AR / AP shared services",
         "Which customers are slipping, do AR and AP tie to the ledger, and is tax right?",
         "Sixth, shared services: [[slnc 150]] receivables, payables and tax."),
    seg("61_wc", "working-capital",
        f"Working capital. [[slnc 250]] D S O is {words(kv('working-capital', 'DSO'))} days, [[slnc 150]] and the cash "
        f"conversion cycle {words(kv('working-capital', 'Cash conversion cycle'))}.",
        "Working Capital", f"{kv('working-capital', 'Cash conversion cycle'):.0f} days CCC",
        f"DSO {kv('working-capital', 'DSO'):.0f} · DIO {kv('working-capital', 'DIO'):.0f} · DPO {kv('working-capital', 'DPO'):.0f}."),
    seg("62_ridgeline", "working-capital",
        f"Ridgeline Industrial Supply's D and B PAYDEX fell from eighty to {words(RIDGE['paydex'])}, [[slnc 200]] while its "
        f"D S O rose to {words(RIDGE['dso'])} days [[slnc 150]] and {money(RIDGE['overdue'], 1)} went overdue.",
        "Customer credit", f"PAYDEX {RIDGE['paydex']}",
        f"Ridgeline (US01) · DSO {RIDGE['dso']:.0f} days · overdue {fig(RIDGE['overdue'])}.",
        actions=[("scroll_to", "Ridgeline Industrial Supply: D&B scores"), ("wait", 1200)]),
    seg("63_arap", "subledger",
        "The A R and A P tab ages every customer and vendor, [[slnc 150]] and ties the open items to the G L.",
        "AR & AP aging", "FBL5N · FBL1N", "Current, 1-30, 31-60, 61-90, 90+ days · tie to 110000 / 200000.",
        actions=tab("AR & AP (aging, FBL5N / FBL1N)")),
    seg("64_tax", "tax-expense",
        f"Tax and T and E. [[slnc 250]] {words(kv('tax-expense', 'Tax mismatches')).capitalize()} invoices carry output tax "
        "that differs from the tax engine, [[slnc 200]] and travel spend is checked against policy.",
        "Tax & T&E", f"{int(kv('tax-expense', 'Tax mismatches'))} mismatches",
        f"{int(kv('tax-expense', 'Invoices checked against the tax engine')):,} invoices checked · T&E {fig(kv('tax-expense', 'T&E spend'))}."),
    seg("65_value_ss", "working-capital",
        "The value: [[slnc 200]] credit risk flagged before it becomes a write-off, [[slnc 150]] and subledgers that tie "
        "every month.",
        "Business value", fig(RIDGE["overdue"]) + " flagged", "Customer credit vs DSO · AR / AP aging tied to the GL."),

    # ------------------------------------------------- How it is built
    seg("70_sources", "data-sources",
        "And for the S A P architect: [[slnc 200]] each S A P instance can be E C C, S 4 HANA or S A P B D C. "
        "[[slnc 250]] A C D O C A on one side, B K P F, B S E G and F A G L F L E X A on the other, [[slnc 200]] one "
        "canonical journal.",
        "Data Sources", "ECC · S/4 · BDC", "Per-instance SAP type · 13 augmentation feeds · Apply runs dbt in Snowflake."),
    seg("71_mapping", "field-mapping",
        "Field mapping shows every canonical column next to its native field.",
        "Field Mapping", "Canonical ↔ native", "SAP and vendor fields to canonical columns."),
    seg("72_metadata", "sap-metadata",
        "S A P metadata describes the tables read, [[slnc 150]] from the data dictionary.",
        "SAP Metadata", "DDIC", "Dictionary metadata for the SAP tables read."),
    seg("73_lineage", "lineage",
        "Sources and lineage: [[slnc 200]] every gold number traces back through D B T to its native table.",
        "Sources & Lineage (dbt)", "dbt DAG", "60 adapters · 36 canonical objects · gold dynamic tables."),
    seg("74_pipeline", "pipeline-3d",
        "And the same pipeline in three D.",
        "Pipeline in 3D", "163 source tables", "Native tables → adapters → silver → gold → semantic view → agent."),

    # ------------------------------------------------------------- Ask Cortex + close
    seg("80_ask", "ask",
        "Ask Cortex puts the finance analyst agent on all of it. [[slnc 250]] Ask it to analyse the group, "
        "[[slnc 200]] and the agent answers with S Q L on the same semantic view.",
        "Ask Cortex", "Cortex Agent", "FINANCE_ENTERPRISE_ANALYST over SEMANTIC.FINANCE_ENTERPRISE; generated live.",
        actions=[("click_button", "Ask the finance analyst agent"), ("wait_for_css", ".cortex-md", 150000), ("wait", 1500)]),
    seg("81_close", "ask",
        f"So: [[slnc 150]] {money(REV)} of revenue, [[slnc 150]] {words(len(EXC))} close exceptions and {words(BRK)} "
        "subledger breaks found, [[slnc 200]] across S 4 HANA and E C C and thirteen finance systems, [[slnc 200]] for six "
        "people, in one view, on Snowflake. [[slnc 300]] The public demo and the source are linked at the end.",
        "Record to report: one view", fig(REV),
        "Six use cases · 20 pages · ECC, S/4HANA or BDC · Snowflake, dbt and Cortex.",
        actions=[("scroll", -3000), ("wait", 800)]),
]


# ------------------------------------------------------------------ Ontology & scenarios (shared chapter)
_ONT = F["scenarios"]; _P = _ONT["presets"]["default-100001"]
from segments_ontology import NAV_ONTOLOGY, chapter  # noqa: E402

NAV.update(NAV_ONTOLOGY)
_at = next(i for i, s in enumerate(SEGMENTS) if s["page"] in ("sources", "data-sources"))
SEGMENTS[_at:_at] = chapter(
    "85", domain='Finance Enterprise', nodes=_ONT["ontology"]["nodes"], relationships=_ONT["ontology"]["relationships"],
    actions_spoken='adjusting journals, credit limits and blocks, payment blocks and intercompany funding',
    preset_label=_P["label"], shock_spoken="Ridgeline Industrial Supply, the customer with the most overdue receivables, defaults.", hit_spoken="its open receivables in each company that sells to it, [[slnc 200]] then the group's provisions and earnings.",
    at_risk=_P["plan"]["exposureUsd"], protected_pct=_P["plan"]["protectedPct"], plan_spoken='credit limits and blocks in the companies that sell to it, and adjusting journals for the provision.',
    money=money, pct=pct, fig=fig, words=words)
