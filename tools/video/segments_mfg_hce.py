"""Script for the People Enterprise narrated walkthrough (mfg-use-cases use case 16).

One entry per beat. Narration sets each segment's length; actions run BEFORE the line, so every on-screen change has its
own segment. Every figure is read from /tmp/mfg_hcm_facts.json, written by
mfg-use-cases/use_cases/16_people_enterprise/tools/people_facts.py from the live app (port 3035). "Last 12 months" is
November 2025 to October 2026; headcount is at 31 October 2026. The Ask Cortex answer is generated live, so the narration does
not quote its figures.
"""

import json
import pathlib

F = json.loads(pathlib.Path("/tmp/mfg_hcm_facts.json").read_text())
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
    "ask": "Ask Cortex", "overview": "Executive Overview", "headcount": "Headcount & Movements", "attrition": "Attrition",
    "recruiting": "Recruiting", "labor-cost": "Labour Cost & Overtime", "compensation": "Compensation", "pay-equity": "Pay Equity",
    "absence": "Absence", "engagement": "Engagement", "talent": "Talent & Performance", "learning": "Learning & Compliance",
    "workforce-risk": "Retirement Risk", "payroll-audit": "Payroll Audit", "data-sources": "Data Sources",
    "field-mapping": "Field Mapping", "sap-metadata": "SAP Metadata", "lineage": "Sources & Lineage (dbt)", "pipeline-3d": "Pipeline in 3D",
}

CO = {r["company_code"]: r for r in F["by_company"]}
G = CO["GROUP"]
AT = {(r["company_code"], r["function_name"]): r for r in F["attrition"]}
MXP, USE = AT[("MX01", "Production")], AT[("US01", "Engineering")]
ENG = {r["survey"]: r["favorable_pct"] for r in F["mx_engagement"]}
OT = F["overtime"][0]
TTF_US = F["ttf_us_prd"]["days"]
GAP = {r["company_code"]: r["gap"] for r in F["pay_gap"]}
RET = F["retire"][0]
GH = F["ghost"][0]


def seg(id_, page, narration, title, figure, body, actions=None):
    return dict(id=id_, page=page, actions=actions or [("wait", 1200)], narration=narration,
                popup=dict(title=title, figure=figure, body=body))


def case(id_, page, n, persona, question, narration):
    """Chapter opener: a use-case card over the page the chapter starts on."""
    return seg(id_, page, narration, f"Use case {n} · {persona}", question, "", actions=[("wait", 900)])


SEGMENTS = [
    # ------------------------------------------------------------------ opening
    seg("00_problem", "overview",
        "People data is split by entity and by system. [[slnc 300]] S A P H C M in the acquired entities, [[slnc 200]] "
        "SuccessFactors in the group, [[slnc 250]] and payroll, time, recruiting and the engagement survey each in their own tool.",
        "Two HR landscapes, five systems around them", "Hire to retire",
        "SAP HCM PA / HRP infotypes · SuccessFactors via SAP BDC · ADP · UKG · Greenhouse · Qualtrics · FX."),
    seg("01_promise", "overview",
        "People Enterprise puts all of it into one governed model on Snowflake, [[slnc 250]] and answers one question: "
        "[[slnc 200]] where are we losing people and money? [[slnc 350]] We will walk it through the people who use it.",
        "The business question", "Where are we losing people?",
        "Six personas · 19 pages · one semantic view and one Cortex agent. Synthetic data, Apex Flow Technologies."),

    # ------------------------------------------------- 1. CHRO
    case("10_case_chro", "overview", 1, "Chief Human Resources Officer",
         "Where are we losing people and money across entities and HR systems?", "First, the chief human resources officer."),
    seg("11_overview", "overview",
        f"The group employs {words(G['headcount'])} people. [[slnc 200]] Over the last twelve months {pct(G['attrition_rate'] * 100)} "
        f"of them left, [[slnc 200]] and payroll cost {money(G['labor_cost_usd'])}.",
        "Executive Overview", f"{int(G['headcount']):,} people", f"Attrition {G['attrition_rate'] * 100:.1f}% · labour cost {fig(G['labor_cost_usd'])}."),
    seg("12_headcount", "headcount",
        "Headcount and movements read the same whether a person sits in S A P H C M or in SuccessFactors.",
        "Headcount & Movements", "One workforce", "Month-end headcount, hires, exits and promotions across both HR landscapes."),

    # ------------------------------------------------- 2. HR business partner
    case("20_case_hrbp", "engagement", 2, "HR business partner",
         "Which units are about to lose people, and did engagement warn us?", "Second, the H R business partner."),
    seg("21_engagement", "engagement",
        f"In Monterrey production, manager support fell from {pct(ENG['2025-04'], 0)} to {pct(ENG['2025-10'], 0)} "
        "in the October twenty twenty five survey.",
        "Engagement", f"{ENG['2025-04']:.0f}% → {ENG['2025-10']:.0f}%", "MX01 production · manager support, favourable."),
    seg("22_attrition", "attrition",
        f"One survey later, [[slnc 150]] the same unit loses {pct(MXP['attrition_rate'] * 100, 0)} of its people a year: "
        "[[slnc 150]] the highest of any unit in the group.",
        "Attrition", f"{MXP['attrition_rate'] * 100:.1f}%", f"MX01 production · {int(MXP['exits'])} exits in 12 months."),

    # ------------------------------------------------- 3. Talent acquisition
    case("30_case_ta", "recruiting", 3, "Talent acquisition lead",
         "Where does hiring take too long, and what do open roles cost?", "Third, talent acquisition."),
    seg("31_recruiting", "recruiting",
        f"Toronto, recruiting in Greenhouse, takes {words(CO['CA01']['median_days_to_fill'])} days to fill a role, "
        "[[slnc 150]] twice the other entities.",
        "Recruiting", f"{CO['CA01']['median_days_to_fill']:.0f} days", "CA01 median days to fill · applicant tracking system."),
    seg("32_overtime", "labor-cost",
        f"And in Houston production, roles take {words(TTF_US)} days to fill, [[slnc 150]] while overtime runs at "
        f"{pct(OT['share'] * 100, 0)} of base pay.",
        "Labour Cost & Overtime", f"{OT['share'] * 100:.1f}% overtime", f"US01 production · {fig(OT['ot'])} overtime in 12 months."),

    # ------------------------------------------------- 4. Compensation
    case("40_case_comp", "pay-equity", 4, "Compensation and rewards",
         "Is pay competitive, and equal between women and men?", "Fourth, compensation."),
    seg("41_equity", "pay-equity",
        f"Stuttgart pays women {pct(GAP['DE01'] * 100)} less than men in the same grade. [[slnc 150]] Everywhere else the gap is under two percent.",
        "Pay Equity", f"{GAP['DE01'] * 100:.1f}% gap", "DE01 · median female vs male compa-ratio, same grade."),
    seg("42_compa", "compensation",
        f"And Campinas, the acquired entity on S A P H C M, is paid at {words(round(CO['BR01']['median_compa'] * 100))} percent of range midpoint.",
        "Compensation", f"{CO['BR01']['median_compa']:.2f} compa-ratio", "BR01 median · base pay / grade midpoint."),

    # ------------------------------------------------- 5. Talent and succession
    case("50_case_talent", "talent", 5, "Talent and succession", "Are we losing our best people, and who retires next?",
         "Fifth, talent and succession."),
    seg("51_talent", "talent",
        f"In Houston engineering, {pct(USE['regretted_share'] * 100, 0)} of the people who resigned were rated four or five.",
        "Talent & Performance", f"{USE['regretted_share'] * 100:.0f}% regretted", "US01 engineering · voluntary leavers rated 4-5."),
    seg("52_retire", "workforce-risk",
        f"And {pct(RET['retirement_share'] * 100, 0)} of Stuttgart maintenance is fifty eight or older.",
        "Retirement Risk", f"{RET['retirement_share'] * 100:.0f}% aged 58+", f"DE01 maintenance · {int(RET['aged_58_plus'])} of {int(RET['headcount'])}."),

    # ------------------------------------------------- 6. Payroll
    case("60_case_pay", "payroll-audit", 6, "Payroll and HR operations", "Is payroll still paying people who have left?",
         "Sixth, payroll."),
    seg("61_ghost", "payroll-audit",
        f"The payroll provider paid {words(GH['people'])} Monterrey leavers after their SuccessFactors termination: "
        f"[[slnc 150]] {money(GH['usd'])}.",
        "Payroll Audit", fig(GH["usd"]), f"MX01 · {int(GH['people'])} people paid after their termination date."),

    # ------------------------------------------------- How it is built
    seg("70_sources", "data-sources",
        "For the S A P architect: [[slnc 200]] each instance can be read as S A P H C M on E C C or S 4 HANA, or as "
        "SuccessFactors data products in S A P B D C, [[slnc 250]] one canonical model either way.",
        "Data Sources", "HCM · S/4 · BDC", "Per-instance SAP type · 5 augmentation feeds · Apply runs dbt in Snowflake."),
    seg("71_mapping", "field-mapping", "Field mapping shows every canonical column next to its native S A P field and dictionary label.",
        "Field Mapping", "Canonical ↔ native", "PA0000 / PA0001 / PA0008 · HRP1000 · EmpJob · EmpCompensation."),
    seg("73_lineage", "lineage", "Sources and lineage: [[slnc 200]] every gold number traces back through D B T to its native table.",
        "Sources & Lineage (dbt)", "dbt DAG", "30 adapters · 13 canonical objects · 12 gold dynamic tables."),
    seg("74_pipeline", "pipeline-3d", "And the same pipeline in three D.", "Pipeline in 3D", "79 source tables",
        "Native tables → adapters → silver → gold → semantic view → agent."),

    # ------------------------------------------------------------- Ask Cortex + close
    seg("80_ask", "ask",
        "Ask Cortex puts the people analyst agent on all of it. [[slnc 250]] Ask where the group is losing people and money, "
        "[[slnc 200]] and the agent answers with S Q L on the same semantic view.",
        "Ask Cortex", "Cortex Agent", "PEOPLE_ENTERPRISE_ANALYST over SEMANTIC.PEOPLE_ENTERPRISE; generated live.",
        actions=[("click_button", "Ask the people analyst agent"), ("wait_for_css", ".cortex-md", 150000), ("wait", 1500)]),
    seg("81_close", "ask",
        "So: [[slnc 150]] headcount, attrition, hiring, pay, payroll and engagement, [[slnc 150]] across S A P H C M, SuccessFactors "
        "and the systems around them, [[slnc 200]] in one view, on Snowflake. [[slnc 300]] The public demo is linked at the end.",
        "People: one view", f"{int(G['headcount']):,} people", "19 pages · SAP HCM, S/4HANA or BDC · Snowflake, dbt and Cortex.",
        actions=[("scroll", -3000), ("wait", 800)]),
]
