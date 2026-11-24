"""Script for the Supply Chain Enterprise narrated walkthrough (mfg-use-cases use case 11).

One entry per beat. Narration sets each segment's length; actions run BEFORE the line.

Every figure is read from /tmp/mfg_sce_facts.json, written by
mfg-use-cases/use_cases/11_supply_chain_enterprise/tools/sce_facts.py from gold.
Flows cover Jul 2024 to Sep 2026; balances are as of 30 Sep 2026. The Ask Cortex answer is
generated live, so the narration does not quote its figures.
"""

import json
import pathlib

F = json.loads(pathlib.Path("/tmp/mfg_sce_facts.json").read_text())
K = F["kpis"]
A = max((a for a in F["alerts"] if a["alert_type"] == "Late supplier"), key=lambda a: a["value_at_risk_usd"])
B = F["bias_by_family"][0]
SP = F["spindle"]
OB = F["obsolete_by_plant"][0]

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
    "ask":        "Ask Cortex",
    "overview":   "Executive Control Tower",
    "demand":     "Demand & S&OP",
    "mrp":        "Supply Planning & MRP",
    "capacity":   "Capacity",
    "inventory":  "Inventory Optimization",
    "production": "Production & OEE",
    "assets":     "Asset Health",
    "bom":        "BOM & Engineering Change",
    "digital-thread": "Digital Thread",
    "inbound":    "Inbound Supply & Suppliers",
    "supplier-quality": "Supplier Quality",
    "fulfillment": "Order Fulfillment & OTIF",
    "logistics":  "Logistics & Freight",
    "warehouse":  "Warehouse",
    "cost":       "Cost Variance",
    "masterdata": "Material Master Quality",
    "network":    "Supply Network",
    "data-sources": "Data Sources",
    "field-mapping": "Field Mapping",
    "sap-metadata": "SAP Metadata",
    "lineage":    "Sources & Lineage (dbt)",
    "pipeline-3d": "Pipeline in 3D",
}

LS = {s["supplier_name"]: s for s in F["late_suppliers"]}
MD = {m["issue_type"]: int(m["n"]) for m in F["master_data"]}
CC = {c["main_commodity"]: c["pct"] for c in F["commodity_change"]}
SOP = {s["scenario_name"]: s for s in F["sop"]}
SS = F["sensing"]


def seg(id_, page, narration, title, figure, body, actions=None):
    return dict(id=id_, page=page, actions=actions or [("wait", 1200)], narration=narration,
                popup=dict(title=title, figure=figure, body=body))


DELTA = LS.get("Delta Components CN 3", F["late_suppliers"][-1])
VAR_TOP = F["alerts"][0]


def case(id_, page, n, persona, question, narration):
    """Chapter opener: a use-case card over the page the chapter starts on."""
    return seg(id_, page, narration, f"Use case {n} · {persona}", question, "", actions=[("wait", 900)])


SEGMENTS = [
    # ------------------------------------------------------------------ opening
    seg("00_problem", "overview",
        "A supply chain runs on more than S A P. [[slnc 300]] Forecasts live in a planning tool, [[slnc 200]] "
        "sell-through arrives over E D I, [[slnc 200]] the shop floor reports through M E S, [[slnc 200]] and "
        "warehouses, carriers and supplier risk each have their own system. [[slnc 350]] Most manufacturers also run "
        "two S A P estates at once: E C C in some regions, S 4 HANA in others.",
        "Two SAPs, nine systems", "Plan · make · deliver",
        "SAP ECC and S/4HANA · planning tool · POS/EDI 852 · MES · WMS · carriers · supplier risk · weather · commodities.",
        actions=[("wait", 1500)]),
    seg("01_promise", "overview",
        "Supply Chain Enterprise puts all of it into one governed model on Snowflake, [[slnc 250]] and answers one "
        "question: [[slnc 200]] where does the supply chain lose service, cash and margin, from forecast to delivery, "
        "[[slnc 250]] and what should planners act on first? [[slnc 350]] We will walk it through six people who "
        "use it.",
        "The business question", "Service · cash · margin",
        "Six persona use cases · 23 pages · one semantic view and one Cortex agent. Synthetic data, Meridian Industrial."),

    # ------------------------------------------------- 1. VP Supply Chain
    case("10_case_vp", "overview", 1, "VP Supply Chain",
         "Where are we losing service, cash and margin, and what do we act on first?",
         "First, the V P of supply chain. [[slnc 250]] The question is simple: what is going wrong, "
         "[[slnc 200]] what is it worth, and who owns it?"),
    seg("11_tower", "overview",
        f"The control tower ranks every open problem by value at risk. [[slnc 300]] {words(K['open_alerts'])} open alerts, "
        f"[[slnc 200]] {money(K['value_at_risk_usd'])} at risk, [[slnc 250]] each routed to an owner: procurement, logistics, "
        f"[[slnc 150]] a plant controller or a planner. [[slnc 300]] The largest is {VAR_TOP['subject']}, "
        f"[[slnc 200]] worth {money(VAR_TOP['value_at_risk_usd'])}.",
        "Executive Control Tower", fig(K["value_at_risk_usd"]),
        f"{int(K['open_alerts'])} open alerts · top: {VAR_TOP['subject']} ({fig(VAR_TOP['value_at_risk_usd'])})."),
    seg("12_otif", "fulfillment",
        f"Service. [[slnc 250]] Customer O T I F is {pct(K['customer_otif_pct'])} against the date we confirmed, "
        f"[[slnc 250]] but only {pct(K['customer_otif_to_request_pct'])} against the date the customer asked for. "
        f"[[slnc 300]] Spare parts from the Laredo distribution center are the weakest cell, at "
        f"{pct(F['spare_parts_laredo_otif_pct'])}.",
        "Order Fulfillment & OTIF", f"{K['customer_otif_pct']:.1f}%",
        f"Confirmed {K['customer_otif_pct']:.1f}% · requested {K['customer_otif_to_request_pct']:.1f}% · "
        f"Spare Parts from Laredo {F['spare_parts_laredo_otif_pct']:.1f}%."),
    seg("13_network", "network",
        "The supply network map puts it in place: [[slnc 200]] plants in Monterrey, Campinas, Houston, Cleveland and "
        "Stuttgart, [[slnc 200]] the distribution centers, and the lanes between them, [[slnc 250]] whichever S A P "
        "each site runs on.",
        "Supply Network", f"{int(K['plants'])} plants & DCs", f"{int(K['sap_instances'])} SAP instances · plants, DCs and lanes on one map."),
    seg("14_value_vp", "overview",
        "The value for the V P: [[slnc 200]] one ranked list across both S A P estates and every outside system, "
        "[[slnc 250]] in place of a weekly spreadsheet stitched from nine reports.",
        "Business value", fig(K["value_at_risk_usd"]) + " ranked",
        "One prioritised, owned list of supply chain problems, valued in dollars."),

    # ------------------------------------------------- 2. Demand planner
    case("20_case_demand", "demand", 2, "Demand planner",
         "Which families are biased, and does sell-through warn us before orders do?",
         "Second, the demand planner."),
    seg("21_bias", "demand",
        f"Forecast error at a four-week lag is {pct(K['forecast_wmape_pct'])} overall, [[slnc 250]] and the bias hides "
        f"in the mix: [[slnc 200]] {B['product_family']} is over-forecast by {pct(B['bias_pct'])}, "
        f"[[slnc 200]] while {F['bias_by_family'][-1]['product_family']} is under-forecast by "
        f"{pct(abs(F['bias_by_family'][-1]['bias_pct']))}.",
        "Demand & S&OP · accuracy", f"{B['bias_pct']:.1f}% bias",
        f"WMAPE {K['forecast_wmape_pct']:.1f}% at lag 4 · {B['product_family']} +{B['bias_pct']:.1f}% · "
        f"{F['bias_by_family'][-1]['product_family']} {F['bias_by_family'][-1]['bias_pct']:.1f}%."),
    seg("22_sensing", "demand",
        f"Customer sell-through over E D I eight fifty two leads orders by about three weeks. [[slnc 250]] For pumps, "
        f"the correlation is {_decimal(SS['lead_3w'], 2)} three weeks ahead, [[slnc 200]] against "
        f"{_decimal(SS['same_week'], 2)} in the same week. [[slnc 300]] That is an early warning S A P alone cannot give.",
        "Demand sensing", f"r = {SS['lead_3w']:.2f}", "Pumps: POS sell-through 3 weeks ahead vs orders (same week "
        f"{SS['same_week']:.2f})."),
    seg("23_sop", "demand",
        f"S and O P scenarios test the plan against capacity. [[slnc 250]] Aggressive growth fills "
        f"{pct(SOP['Aggressive growth']['fill_pct'])} of demand, [[slnc 200]] but it is infeasible in "
        f"{words(SOP['Aggressive growth']['infeasible_months'])} plant-month cells, all in Houston.",
        "S&OP scenarios", f"{int(SOP['Aggressive growth']['infeasible_months'])} infeasible",
        f"Aggressive growth: fill {SOP['Aggressive growth']['fill_pct']:.1f}% · revenue {fig(SOP['Aggressive growth']['revenue_usd'])}."),
    seg("24_capacity", "capacity",
        f"Capacity shows why. [[slnc 250]] Work center C N C three in Houston runs at {words(F['cnc3_q2_load_pct'])} "
        "percent load in the second quarter.",
        "Capacity", f"{F['cnc3_q2_load_pct']:.0f}% load", "WC-2100-CNC3 · Q2 2026 · required vs available hours."),
    seg("25_value_demand", "demand",
        "The value: [[slnc 200]] correct the bias before it becomes stock, [[slnc 200]] and know which growth plan the "
        "plants can actually build.",
        "Business value", "Earlier signal", "Bias corrected weeks earlier · S&OP scenarios checked against capacity."),

    # ------------------------------------------------- 3. Supply & inventory planner
    case("30_case_supply", "mrp", 3, "Supply and inventory planner",
         "Where are we short against safety stock, and where is excess building?",
         "Third, the supply and inventory planner."),
    seg("31_mrp", "mrp",
        f"Supply planning lists {words(K['mrp_exceptions'])} M R P exception messages, [[slnc 250]] from S A P E C C "
        "and from S 4 HANA M R P Live, side by side, [[slnc 200]] grouped by plant and by controller.",
        "Supply Planning & MRP", f"{int(K['mrp_exceptions']):,}", "MRP exceptions from ECC (MDKP/MDTB) and S/4HANA (PPH_DBVM)."),
    seg("32_inventory", "inventory",
        f"Inventory optimization. [[slnc 250]] {money(K['inventory_value_usd'])} on hand, [[slnc 200]] "
        f"{days(K['days_of_supply'])} of supply, [[slnc 200]] and {money(K['excess_obsolete_usd'])} excess or obsolete, "
        f"[[slnc 200]] {money(OB['value_usd'])} of it at {OB['plant_name']}.",
        "Inventory Optimization", fig(K["excess_obsolete_usd"]),
        f"Inventory {fig(K['inventory_value_usd'])} · {K['days_of_supply']:.1f} days · {OB['plant_name']} {fig(OB['value_usd'])}."),
    seg("33_safety", "inventory",
        f"At the same time, {words(F['ss_too_low_a'])} A items sit below half their recommended safety stock. "
        "[[slnc 250]] Too much of the wrong stock, [[slnc 150]] not enough of the right.",
        "Safety stock", f"{int(F['ss_too_low_a'])} A-items", "Below half the recommended safety stock."),
    seg("34_bom", "bom",
        f"B O M and engineering change explains part of the excess. [[slnc 250]] {money(F['superseded_obsolete_usd'])} "
        "is stock of materials that engineering change E C N twenty four zero one one seven replaced, "
        "[[slnc 200]] and nobody used up or wrote off.",
        "BOM & Engineering Change", fig(F["superseded_obsolete_usd"]), "Obsolete stock on materials superseded by ECN-24-0117."),
    seg("35_value_supply", "inventory",
        f"The value: [[slnc 200]] {money(K['excess_obsolete_usd'])} of working capital to release, "
        "[[slnc 200]] and the shortages that cause late orders fixed first.",
        "Business value", fig(K["excess_obsolete_usd"]), "Working capital to release · safety stock rebalanced on A-items."),

    # ------------------------------------------------- 4. Plant manager
    case("40_case_plant", "production", 4, "Plant manager",
         "Which assets and lines hurt OEE and scrap, and what did the sensors show first?",
         "Fourth, the plant manager."),
    seg("41_oee", "production",
        f"Production and O E E, from M E S. [[slnc 250]] O E E is {pct(K['oee_pct'])} and scrap {pct(K['scrap_pct'])} "
        "across the network, [[slnc 200]] by plant, line and shift.",
        "Production & OEE", f"{K['oee_pct']:.1f}%", f"OEE {K['oee_pct']:.1f}% · scrap {K['scrap_pct']:.1f}% · MES shift operating rate."),
    seg("42_assets", "assets",
        "Asset health is where the systems really meet. [[slnc 250]] The spindle on Stuttgart line three started "
        f"vibrating at about {_decimal(SP['peak'] / SP['baseline'], 1)} times its baseline in mid-March. "
        "[[slnc 250]] S A P maintenance logged the breakdown three weeks later.",
        "Asset Health", f"{SP['peak'] / SP['baseline']:.1f}x baseline",
        f"{SP['equipment_desc']} · first anomaly {SP['first_anomaly']} · breakdown {SP['breakdown']}."),
    seg("43_thread", "digital-thread",
        f"The digital thread follows it to the product. [[slnc 250]] Scrap on that line peaked at "
        f"{pct(F['line3_scrap_peak_pct'])}, [[slnc 200]] and serial genealogy and final test show which units came off "
        "it.",
        "Digital Thread", f"{F['line3_scrap_peak_pct']:.1f}% scrap", "Serial genealogy and final test, linked to the equipment."),
    seg("44_value_plant", "assets",
        "The value: [[slnc 200]] a three-week warning from the sensors [[slnc 150]] turns a breakdown into planned "
        "maintenance.",
        "Business value", "3-week warning", "Sensor anomaly before the SAP breakdown notification."),

    # ------------------------------------------------- 5. Procurement
    case("50_case_proc", "inbound", 5, "Procurement",
         "Which suppliers are late, how is their risk moving, and what does it cost us?",
         "Fifth, procurement."),
    seg("51_inbound", "inbound",
        f"Inbound supply. [[slnc 250]] Supplier O T I F is {pct(K['supplier_otif_pct'])}, within a two-day tolerance. "
        f"[[slnc 250]] Three suppliers run ten to fourteen days late, [[slnc 200]] and Delta Components' risk score "
        f"rose {words(DELTA['risk_change'])} points.",
        "Inbound Supply & Suppliers", f"{K['supplier_otif_pct']:.1f}% OTIF",
        "Vulcan Plastics, Prime Electric, Delta Components: 10-14 days late, 0% OTIF."),
    seg("52_quality", "supplier-quality",
        "Supplier quality brings in inspection lots and quality notifications, [[slnc 200]] so late and defective "
        "suppliers show up in the same view.",
        "Supplier Quality", "QALS · QMEL", "Inspection lots and quality notifications by supplier."),
    seg("53_cost", "cost",
        f"Cost variance. [[slnc 250]] Motors run {pct(F['motors_price_var_pct'])} over target cost, [[slnc 200]] as copper "
        f"rose {words(CC.get('COPPER', 0))} percent and steel {words(CC.get('STEEL', 0))}, [[slnc 200]] read from the commodity "
        "index.",
        "Cost Variance", f"{F['motors_price_var_pct']:.1f}%",
        f"Production variance {fig(K['production_variance_usd'])} · copper +{CC.get('COPPER', 0):.0f}% · steel +{CC.get('STEEL', 0):.0f}%."),
    seg("54_logistics", "logistics",
        f"Late inbound means expediting out. [[slnc 250]] Expedited freight costs {_decimal(F['expedite_ratio'], 1)} times "
        "plan on the carrier invoices.",
        "Logistics & Freight", f"{F['expedite_ratio']:.1f}x planned", f"Expedite overrun {fig(K['expedite_overrun_usd'])}."),
    seg("55_warehouse", "warehouse",
        "And the warehouse, from W M S tasks and bin occupancy, [[slnc 200]] shows where the receiving and picking load "
        "lands.",
        "Warehouse", "WMS", "Warehouse tasks and bin occupancy by DC."),
    seg("56_value_proc", "inbound",
        "The value: [[slnc 200]] the cost of a late supplier, [[slnc 150]] in expediting, variance and lost service, "
        "[[slnc 200]] in one place, ahead of the next negotiation.",
        "Business value", "Cost of lateness", "Supplier delay, risk, price variance and expediting in one view."),

    # ------------------------------------------------- 6. SAP architect / IT
    case("60_case_it", "data-sources", 6, "SAP architect / IT",
         "Does one app run on ECC, S/4HANA or BDC, and how is each field mapped?",
         "Finally, the S A P architect."),
    seg("61_sources", "data-sources",
        "Each S A P instance can be E C C, S 4 HANA, or S A P B D C. [[slnc 250]] Swap E C C and S 4 and gold does not "
        "change by a cent. [[slnc 250]] Each outside feed can be switched off, [[slnc 200]] and the pages that need it "
        "say so.",
        "Data Sources", "ECC · S/4 · BDC", "Per-instance SAP type · nine non-SAP feeds · Apply runs dbt in Snowflake.",
        actions=[("wait", 1500)]),
    seg("62_mapping", "field-mapping",
        "Field mapping shows every canonical column next to its native field, [[slnc 200]] M S E G in E C C, "
        "M A T D O C in S 4.",
        "Field Mapping", "46 objects", "Canonical column ↔ native SAP and vendor fields."),
    seg("63_metadata", "sap-metadata",
        "S A P metadata is read from the source, [[slnc 200]] the data dictionary through J Co, or C S N for B D C, "
        "[[slnc 200]] instead of being hard-coded.",
        "SAP Metadata", "DDIC · CSN", "Shared metadata store MFG_ADMIN.SAP_META."),
    seg("64_masterdata", "masterdata",
        f"Running both estates exposes master data problems: [[slnc 200]] {words(MD.get('Duplicate material (same GTIN)', 0))} "
        f"duplicate materials across E C C and S 4, [[slnc 150]] {words(MD.get('Possible duplicate (same description)', 0))} "
        f"possible duplicates, [[slnc 150]] and {words(MD.get('Missing planned delivery time', 0))} missing planned delivery times.",
        "Material Master Quality", f"{MD.get('Duplicate material (same GTIN)', 0)} duplicates",
        f"Same GTIN {MD.get('Duplicate material (same GTIN)', 0)} · possible {MD.get('Possible duplicate (same description)', 0)} · "
        f"missing PDT {MD.get('Missing planned delivery time', 0)}."),
    seg("65_lineage", "lineage",
        "Sources and lineage: [[slnc 200]] every adapter is generated, [[slnc 200]] and every gold number traces back "
        "through D B T to its native table.",
        "Sources & Lineage (dbt)", "dbt DAG", "Native table → adapter → canonical silver → gold dynamic table."),
    seg("66_pipeline", "pipeline-3d",
        "And the same pipeline in three D, from the source systems to the semantic view and the agent.",
        "Pipeline in 3D", f"{K['plants']:.0f} plants · 2 SAPs", "Data Factory · 3D Sankey · Lineage Constellation."),
    seg("67_value_it", "data-sources",
        "The value: [[slnc 200]] one model through an S 4 HANA migration, [[slnc 200]] plant by plant, "
        "[[slnc 150]] without rebuilding the analytics.",
        "Business value", "Migration-proof", "Same gold on ECC, S/4HANA or BDC per instance."),

    # ------------------------------------------------------------- Ask Cortex + close
    seg("70_ask", "ask",
        "Every page has Ask Cortex. [[slnc 250]] One click, and Cortex reads the whole chain, [[slnc 200]] links the "
        "vibration, the breakdown and the scrap, [[slnc 200]] and recommends actions by owner, [[slnc 150]] from the same "
        "governed numbers.",
        "Ask Cortex", "Cortex", "Grounded on live gold facts for the current filters; generated live.",
        actions=[("click_button", "Analyse supply chain performance"),
                 ("wait_for_text", "Recommended Actions", 120000), ("wait", 1500)]),
    seg("80_close", "ask",
        f"So: [[slnc 150]] {money(K['value_at_risk_usd'])} of problems, ranked and owned, [[slnc 200]] across E C C and "
        "S 4 HANA, planning, shop floor, warehouse and freight, [[slnc 250]] for six people, in one view, on Snowflake. "
        "[[slnc 300]] The public demo and the source are linked at the end.",
        "Plan, make, deliver: one view", fig(K["value_at_risk_usd"]),
        "Six use cases · 23 pages · ECC, S/4HANA or BDC · Snowflake, dbt and Cortex.",
        actions=[("scroll", -3000), ("wait", 800)]),
]
