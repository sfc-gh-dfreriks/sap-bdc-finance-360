"""Script for the Asset Integrity narrated walkthrough (mfg-use-cases use case 12).

One entry per beat. Narration sets each segment's length; actions run BEFORE the line.

Every figure is read from /tmp/oge_asset_integrity_facts.json, written by
mfg-use-cases/use_cases/12_asset_integrity/tools/asset_integrity_facts.py from the live app
API. The historian, inspection and LDAR systems are simulated; all data is synthetic. The Ask
Cortex answer is generated live, so the narration does not quote its figures.
"""

import json
import pathlib

from segments_oge_common import SIDEBAR_TAIL, ask, close, fig, lineage, money, pct, words

F = json.loads(pathlib.Path("/tmp/oge_asset_integrity_facts.json").read_text())

NAV = {
    "overview":      "Executive Dashboard",
    "asset-risk":    "Asset Risk",
    "work-orders":   "Work Orders & Backlog",
    "failure-modes": "Failure Modes",
    "sensor-trends": "Sensor Trends",
    "inspections":   "Inspections",
    "methane":       "Methane & LDAR",
    **SIDEBAR_TAIL,
}

SEGMENTS = [
    dict(
        id="00_problem", page="overview", actions=[("wait", 1500)],
        narration=(
            "Every upstream operator asks the same question. [[slnc 300]] Which critical assets will fail "
            "or leak next, [[slnc 200]] and how much production is at risk? [[slnc 350]] S A P Plant "
            "Maintenance has the equipment and work orders. [[slnc 200]] A process historian has the sensors, "
            "[[slnc 200]] an inspection system has wall thickness, [[slnc 200]] and the methane programme has "
            "the leaks. [[slnc 250]] Here the non S A P systems are simulated and all data is synthetic."
        ),
        popup=dict(title="Four systems, one integrity view", figure="SAP PM +3",
                   body="SAP Plant Maintenance · process historian · inspection (IDMS) · LDAR methane programme."),
    ),
    dict(
        id="01_dashboard", page="overview", actions=[("wait", 800)],
        narration=(
            f"The executive dashboard brings them together across four basins. [[slnc 300]] "
            f"{words(F['critical_assets'] + F['high_assets'])} assets are rated critical or high risk. "
            f"[[slnc 250]] Together they carry about {words(F['boe_at_risk_d'])} barrels of oil equivalent "
            "per day."
        ),
        popup=dict(title="Executive Dashboard", figure=f"{F['boe_at_risk_d']:,} BOE/d",
                   body=f"{F['critical_assets']} critical · {F['high_assets']} high · of {F['assets']} assets. Synthetic data."),
    ),
    dict(
        id="02_risk", page="asset-risk", actions=[("wait", 1200)],
        narration=(
            "Asset risk shows why. [[slnc 300]] Every asset gets a score from zero to one hundred, "
            "[[slnc 200]] from sensor degradation, inspection remaining life, failure history and open work, "
            f"[[slnc 200]] weighted by S A P criticality. [[slnc 300]] The top asset is {F['top_risk_asset']}, "
            f"[[slnc 200]] at {words(F['top_risk_score'])}, [[slnc 200]] driven by {F['top_risk_driver'].lower()}."
        ),
        popup=dict(title="Asset Risk", figure=f"Score {F['top_risk_score']}",
                   body=f"Top: {F['top_risk_asset']} · driver {F['top_risk_driver'].lower()} · "
                        f"{F['degrading_assets']} degrading assets."),
    ),
    dict(
        id="03_sensors", page="sensor-trends", actions=[("wait", 1500)],
        narration=(
            f"Sensor trends shows that signal. [[slnc 300]] {words(F['abnormal_tags'])} of "
            f"{words(F['sensor_tags'])} tags are reading abnormally, [[slnc 250]] with readings climbing "
            "toward their high limits, well above baseline."
        ),
        popup=dict(title="Sensor Trends", figure=f"{F['abnormal_tags']} abnormal",
                   body=f"{F['sensor_tags']} historian tags · {F['alarm_days_30']} alarm-days in the last 30 days."),
    ),
    dict(
        id="04_failures", page="failure-modes", actions=[("wait", 1200)],
        narration=(
            f"Failure modes explains why that matters. [[slnc 300]] {pct(F['precursor_pct_24m'], 0)} of "
            f"failures on instrumented equipment had a historian alarm first. [[slnc 300]] The warning was "
            "there. [[slnc 200]] It just never reached the work order."
        ),
        popup=dict(title="Failure Modes · 24 months", figure=f"{F['precursor_pct_24m']:.0f}% precursor",
                   body=f"{F['failures_24m']} failures · MTTR {F['mttr_h_24m']:.1f} h · repair cost "
                        f"{fig(F['repair_cost_usd_24m'])} · bad actor {F['bad_actor']}."),
    ),
    dict(
        id="05_work", page="work-orders", actions=[("wait", 1200)],
        narration=(
            f"Work orders shows the cost of missing it. [[slnc 300]] {money(F['maint_cost_usd'])} of "
            f"maintenance over two years, [[slnc 200]] and {pct(F['reactive_cost_pct'], 0)} of it is reactive. "
            f"[[slnc 300]] Preventive maintenance compliance is {pct(F['pm_compliance_pct'], 0)}."
        ),
        popup=dict(title="Work Orders & Backlog", figure=fig(F["maint_cost_usd"]),
                   body=f"{F['reactive_cost_pct']:.0f}% reactive · PM compliance {F['pm_compliance_pct']:.0f}% · "
                        f"backlog {F['backlog']} · overdue {F['overdue_orders']}."),
    ),
    dict(
        id="06_inspections", page="inspections", actions=[("wait", 1200)],
        narration=(
            f"For the H S E team, inspections shows {words(F['inspections_overdue'])} overdue plans out of "
            f"{words(F['inspection_plans'])}, [[slnc 250]] and {words(F['cml_under_5y'])} assets with less "
            "than five years of remaining wall life."
        ),
        popup=dict(title="Inspections", figure=f"{F['inspections_overdue']} overdue",
                   body=f"{F['inspection_plans']} plans · compliance {F['inspection_compliance_pct']:.1f}% · "
                        f"{F['cml_under_5y']} CMLs under 5 years."),
    ),
    dict(
        id="07_methane", page="methane", actions=[("wait", 1200)],
        narration=(
            f"The methane page shows {words(F['leaks'])} leaks over two years, [[slnc 250]] and "
            f"{words(F['open_leaks_late'])} open leaks are past their repair deadline. [[slnc 300]] Each one "
            "links to its S A P repair order."
        ),
        popup=dict(title="Methane & LDAR", figure=f"{F['leaks']} leaks",
                   body=f"{F['open_leaks']} open · {F['open_leaks_late']} past deadline · LDAR on time "
                        f"{F['ldar_on_time_pct']:.0f}% · {F['super_emitters']} super-emitter events."),
    ),
    dict(
        id="08_sources", page="data-sources", actions=[("wait", 1500)],
        narration=(
            "Now the technical point. [[slnc 300]] Each S A P instance can be read as E C C, S 4 HANA, "
            "B W or S A P B D C. [[slnc 300]] B D C covers plant maintenance well, [[slnc 200]] but has no "
            "I S Oil data products, [[slnc 200]] so wells and downtime come from E C C or S 4, "
            "[[slnc 200]] and the app shows that gap instead of hiding it."
        ),
        popup=dict(title="Data Sources", figure="ECC · S/4 · BW · BDC",
                   body="Four SAP source types per instance · BDC gap for IS-Oil shown · Apply runs dbt."),
    ),
    lineage("[[slnc 250]] Switch a source, click Apply, and D B T rebuilds everything downstream."),
    ask("Analyse asset integrity", "One click and Cortex looks across risk, sensors, work and leaks for the "
        "assets that need attention first."),
    close("One view of integrity, reliability and methane, [[slnc 200]] on any S A P, on Snowflake.",
          "Integrity, reliability and methane", "Any SAP",
          "SAP PM on ECC, S/4HANA, BW or BDC, with historian, inspection and LDAR feeds."),
]
