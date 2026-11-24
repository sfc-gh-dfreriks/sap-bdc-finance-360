"""Script for the Emissions MRV narrated walkthrough (mfg-use-cases use case 14).

One entry per beat. Narration sets each segment's length; actions run BEFORE the line.

Every figure is read from /tmp/oge_emissions_mrv_facts.json, written by
mfg-use-cases/use_cases/14_emissions_mrv/tools/emissions_mrv_facts.py from the live app API.
Caveats carried in the narration: no flaring plan is loaded; no production volumes, so methane
intensity per BOE is not computed; the Waste Emissions Charge is $0 because no facility is
above the 25,000 t threshold (gross exposure is a what-if). The CEMS gap is the average
CEMS-vs-estimate ratio, not a ratio of summed tonnes. The Ask Cortex answer is generated live,
so the narration does not quote its figures.
"""

import datetime
import json
import pathlib

from segments_oge_common import SIDEBAR_TAIL, ask, close, fig, lineage, money, pct, words

F = json.loads(pathlib.Path("/tmp/oge_emissions_mrv_facts.json").read_text())
BA = F["by_activity"]


def _day(iso):
    d = datetime.date.fromisoformat(iso)
    ords = {1: "first", 2: "second", 3: "third", 5: "fifth", 8: "eighth", 9: "ninth", 12: "twelfth"}
    n = d.day
    spoken = ords.get(n) or (words(n) + "th").replace("yth", "ieth")
    return f"{d:%B} {spoken}"


def _yr(y):
    return "twenty " + words(y - 2000)


NAV = {
    "overview":        "Executive Dashboard",
    "inventory":       "Emissions Inventory",
    "measured":        "Measured vs Reported",
    "intensity":       "Methane Intensity",
    "leak-repair":     "Leak Repair",
    "regulatory-cost": "Regulatory Cost",
    "coverage":        "Source Coverage",
    **SIDEBAR_TAIL,
}

SUPER_D = datetime.date.fromisoformat(F["super_first_detected"])

SEGMENTS = [
    dict(
        id="00_problem", page="overview", actions=[("wait", 1500)],
        narration=(
            "Every oil and gas operator now gets asked the same question. [[slnc 300]] What did you emit, "
            "[[slnc 200]] does what you measure agree with what you report, [[slnc 200]] and what will "
            "regulation cost you? [[slnc 350]] The estimates sit in S A P. [[slnc 200]] The measurements come "
            "from C E M S analyzers and satellite plume vendors. [[slnc 200]] The repairs are S A P "
            "maintenance orders."
        ),
        popup=dict(title="Measure, report, verify", figure="SAP + 2",
                   body="SAP EHS estimates · CEMS analyzers · satellite plume detections · SAP PM repairs. Synthetic data."),
    ),
    dict(
        id="01_dashboard", page="overview", actions=[("wait", 800)],
        narration=(
            f"The executive dashboard covers {words(F['facilities'])} facilities across four plants. "
            f"[[slnc 300]] {words(F['co2e_t'])} tonnes of C O two equivalent over two years, [[slnc 250]] and "
            f"about {words(F['ch4_t'])} tonnes of methane, on the activity-based estimate."
        ),
        popup=dict(title="Executive Dashboard · two years", figure=f"{F['co2e_t']:,} t CO2e",
                   body=f"{F['facilities']} facilities · {F['emission_sources']} sources · CH4 {F['ch4_t']:.0f} t "
                        "(estimate)."),
    ),
    dict(
        id="02_inventory", page="inventory", actions=[("wait", 1200)],
        narration=(
            f"The emissions inventory breaks that down. [[slnc 300]] Combustion is {words(BA['COMBUSTION'])} "
            "tonnes, most of the total. [[slnc 250]] Compressor stations are the largest facility type."
        ),
        popup=dict(title="Emissions Inventory", figure=f"{BA['COMBUSTION']:,} t combustion",
                   body=" · ".join(f"{k.title()} {v:,} t" for k, v in BA.items())),
    ),
    dict(
        id="03_measured", page="measured", actions=[("wait", 1500)],
        narration=(
            f"Measured versus reported is where it gets interesting. [[slnc 300]] Compressor station two in "
            f"the Delaware Basin reads {pct(F['top_cems_gap_pct'], 0)} above our estimate on its C E M S, "
            f"[[slnc 200]] on average, for {words(F['top_cems_months'])} months. [[slnc 300]] The satellite "
            f"feed also caught a super-emitter at well pad four in the Midland Basin, [[slnc 200]] "
            f"{words(F['super_detections'])} detections in {SUPER_D:%B} {_yr(SUPER_D.year)}, [[slnc 200]] up to "
            f"{words(F['max_plume_kg_h'])} kilograms an hour."
        ),
        popup=dict(title="Measured vs Reported", figure=f"+{F['top_cems_gap_pct']}% CEMS",
                   body=f"{F['top_cems_facility']} avg CEMS vs estimate +{F['top_cems_gap_pct']}% · "
                        f"{F['super_detections']} super-emitter detections at {F['super_facility']}, "
                        f"max {F['max_plume_kg_h']:.0f} kg/h."),
    ),
    dict(
        id="04_leak", page="leak-repair", actions=[("wait", 1200)],
        narration=(
            f"Leak repair closes the loop. [[slnc 300]] First detection on {_day(F['super_first_detected'])}. "
            f"[[slnc 200]] First completed repair on {_day(F['super_first_repair'])}. [[slnc 200]] "
            f"That is {words(F['super_days_to_repair'])} days. [[slnc 300]] In that time the leak released about "
            f"{words(F['super_ch4_t_until_repair'])} tonnes of methane."
        ),
        popup=dict(title="Leak Repair", figure=f"{F['super_days_to_repair']} days",
                   body=f"{F['super_ch4_t_until_repair']:.0f} t CH4 before repair · {F['repair_orders']} SAP repair "
                        f"orders · {fig(F['repair_cost_usd'])}."),
    ),
    dict(
        id="05_intensity", page="intensity", actions=[("wait", 1200)],
        narration=(
            "Two honest gaps. [[slnc 300]] There are no production volumes loaded, [[slnc 200]] so methane "
            "intensity per barrel of oil equivalent is not computed yet. [[slnc 300]] And there is no flaring "
            "plan, so flaring is shown without a plan comparison."
        ),
        popup=dict(title="Methane Intensity", figure="Not computed",
                   body="No production BOE loaded, so kg CH4 per BOE is empty · no flaring plan to compare against."),
    ),
    dict(
        id="06_wec", page="regulatory-cost", actions=[("wait", 1200)],
        narration=(
            f"Regulatory cost models the E P A Waste Emissions Charge. [[slnc 300]] Today it is "
            f"{money(F['wec_usd'])}, [[slnc 200]] because no facility is above the twenty-five thousand tonne "
            f"threshold; [[slnc 200]] the largest is {words(F['max_facility_year_co2e_t'])} tonnes in a year. "
            "[[slnc 300]] The gross exposure shown is a what-if."
        ),
        popup=dict(title="Regulatory Cost", figure="$0 WEC",
                   body=f"{F['facilities_above_threshold']} facilities above 25,000 t · max facility-year "
                        f"{F['max_facility_year_co2e_t']:,} t · gross exposure {fig(F['gross_exposure_usd'])} is a what-if."),
    ),
    dict(
        id="07_sources", page="data-sources", actions=[("wait", 1500)],
        narration=(
            "On the data sources page, S A P instance A runs on E C C and instance B on S 4 HANA. "
            "[[slnc 300]] Switch either one to B W or S A P B D C, [[slnc 200]] and D B T rebuilds the "
            "pipeline in Snowflake."
        ),
        popup=dict(title="Data Sources", figure="ECC · S/4 · BW · BDC",
                   body="Two SAP instances · emissions monitoring feed · Apply runs dbt."),
    ),
    lineage(),
    ask("Analyse emissions MRV", "One click and Cortex compares estimates, measurements and repairs for "
        "where the reported number is weakest."),
    close("Estimates, measurements and repairs, [[slnc 200]] on any S A P, [[slnc 200]] in one view on "
          "Snowflake.", "Measure, report, verify", "Any SAP",
          "SAP EHS and PM on ECC, S/4HANA, BW or BDC, with CEMS and satellite feeds."),
]
