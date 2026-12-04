"""Script for the Hydrocarbon Accounting narrated walkthrough (mfg-use-cases use case 11).

One entry per beat. Narration sets each segment's length; actions run BEFORE the line.

Every figure is read from /tmp/oge_hydrocarbon_facts.json, written by
mfg-use-cases/use_cases/11_hydrocarbon_accounting/tools/hydrocarbon_facts.py from the live
app API. All KPIs cover all history (Oct 2024 to Sep 2026). The Ask Cortex answer is
generated live, so the narration does not quote its figures.
"""

import json
import pathlib

from segments_oge_common import SIDEBAR_TAIL, ask, close, fig, lineage, money, num, pct, usd, words

F = json.loads(pathlib.Path("/tmp/oge_hydrocarbon_facts.json").read_text())
NB = F["netback_by_basin"]
RC = F["recon_causes"]

NAV = {
    "overview":        "Executive Dashboard",
    "production":      "Production",
    "revenue":         "Revenue & Royalties",
    "netbacks":        "Netbacks",
    "loe":             "Lease Operating Expense",
    "division-orders": "Division Orders",
    "recon":           "Volume-to-Revenue Recon",
    **SIDEBAR_TAIL,
}

SEGMENTS = [
    dict(
        id="00_problem", page="overview", actions=[("wait", 1500)],
        narration=(
            "Every upstream operator asks the same question. [[slnc 300]] From the wellhead to the owner "
            "check, [[slnc 200]] what did we produce, what did we get paid, and where is revenue leaking? "
            "[[slnc 350]] The answer is spread across production accounting, revenue accounting, the land "
            "system, field tickets and market prices."
        ),
        popup=dict(title="Wellhead to owner check", figure="5 systems",
                   body="Production and revenue accounting · land / division orders · field tickets · market prices."),
    ),
    dict(
        id="01_dashboard", page="overview", actions=[("wait", 800)],
        narration=(
            f"This app reads all of them in Snowflake, for a fictional operator with synthetic data. "
            f"[[slnc 300]] Over two years, {num(F['boe'])} barrels of oil equivalent from "
            f"{words(F['wells'])} wells. [[slnc 250]] {money(F['gross_usd'])} of gross revenue, "
            f"[[slnc 200]] and a netback of {usd(F['netback_boe'])} per barrel of oil equivalent."
        ),
        popup=dict(title="Executive Dashboard · all history", figure=fig(F["gross_usd"]),
                   body=f"{F['boe'] / 1e6:.1f}M BOE · {F['wells']} wells · netback ${F['netback_boe']:.2f}/BOE. Synthetic data."),
    ),
    dict(
        id="02_production", page="production", actions=[("wait", 1200)],
        narration=(
            f"Production splits that by product and basin. [[slnc 300]] {num(F['oil_bbl'])} barrels of oil, "
            f"[[slnc 200]] {num(F['gas_mcf'])} M C F of gas, [[slnc 200]] and {num(F['ngl_bbl'])} barrels of "
            "N G L, [[slnc 250]] allocated from the measurement points to each well."
        ),
        popup=dict(title="Production", figure=f"{F['boe'] / 1e6:.1f}M BOE",
                   body=f"Oil {F['oil_bbl'] / 1e6:.1f}M bbl · gas {F['gas_mcf'] / 1e6:.1f}M mcf · NGL {F['ngl_bbl'] / 1e6:.2f}M bbl."),
    ),
    dict(
        id="03_recon", page="recon", actions=[("wait", 1200)],
        narration=(
            f"The biggest leak is volume that was allocated but never valued. [[slnc 300]] The volume to "
            f"revenue reconciliation sizes it: [[slnc 200]] {money(F['recon_at_risk_usd'])} of revenue at risk. "
            f"[[slnc 300]] Most of it, {money(RC['New well not yet set up for valuation'])}, comes from new "
            "wells that nobody set up for valuation."
        ),
        popup=dict(title="Volume-to-Revenue Recon", figure=fig(F["recon_at_risk_usd"]),
                   body=f"{F['reconciled_pct']:.1f}% reconciled · new wells not set up "
                        f"{fig(RC['New well not yet set up for valuation'])} · never valued {fig(RC['Volume never valued'])}."),
    ),
    dict(
        id="04_doi", page="division-orders", actions=[("wait", 1200)],
        narration=(
            f"Division orders are next. [[slnc 300]] {words(F['doi_exceptions'])} lines disagree with the "
            f"land deck, [[slnc 200]] putting {money(F['doi_at_risk_usd'])} at risk. [[slnc 300]] Some owners "
            "are underpaid, others overpaid. [[slnc 200]] Both are audit risk."
        ),
        popup=dict(title="Division Orders", figure=fig(F["doi_at_risk_usd"]),
                   body=f"{F['doi_exceptions']} exceptions on {F['doi_wells']} wells · underpaid "
                        f"{fig(F['doi_underpaid_usd'])} · overpaid {fig(F['doi_overpaid_usd'])}."),
    ),
    dict(
        id="05_revenue", page="revenue", actions=[("wait", 1200)],
        narration=(
            f"On revenue and royalties, [[slnc 200]] {money(F['royalty_usd'])} went to royalty owners. "
            f"[[slnc 300]] {money(F['suspense_usd'])} of owner revenue sits in suspense, [[slnc 200]] "
            "for bad addresses and title curative work."
        ),
        popup=dict(title="Revenue & Royalties", figure=fig(F["suspense_usd"]) + " suspense",
                   body=f"Royalty {fig(F['royalty_usd'])} · partner WI {fig(F['partner_wi_usd'])} · "
                        f"company net {fig(F['company_net_usd'])}."),
    ),
    dict(
        id="06_netbacks", page="netbacks", actions=[("wait", 1200)],
        narration=(
            f"Netbacks differ by basin. [[slnc 300]] The Gulf of Mexico earns {usd(NB['Gulf of Mexico'])} "
            f"per barrel of oil equivalent. [[slnc 250]] Eagle Ford earns {usd(NB['Eagle Ford'])}."
        ),
        popup=dict(title="Netbacks", figure=f"${F['netback_boe']:.2f}/BOE",
                   body=" · ".join(f"{k} ${v:.2f}" for k, v in NB.items())),
    ),
    dict(
        id="07_loe", page="loe", actions=[("wait", 1200)],
        narration=(
            f"Lease operating expense compares S A P invoices with approved field tickets. [[slnc 300]] "
            f"Vendors billed {money(F['overbilled_usd'])} above the tickets, [[slnc 250]] and "
            f"{money(F['unbilled_usd'])} of approved work is not yet invoiced."
        ),
        popup=dict(title="Lease Operating Expense", figure=fig(F["loe_usd"]),
                   body=f"Overbilled {fig(F['overbilled_usd'])} on {F['overbilled_n']} lines · unbilled "
                        f"{fig(F['unbilled_usd'])} · ticket match {F['ticket_match_pct']:.1f}%."),
    ),
    dict(
        id="08_sources", page="data-sources", actions=[("wait", 1500)],
        narration=(
            "Now the technical point. [[slnc 300]] S A P instance A runs on E C C, instance B on S 4 HANA. "
            "[[slnc 250]] Each can switch to B W or S A P B D C. [[slnc 300]] B D C has no data products for "
            "upstream volumes, valuation or division orders, [[slnc 200]] so the app records those as gaps "
            "instead of showing zeros."
        ),
        popup=dict(title="Data Sources", figure="ECC · S/4 · BW · BDC",
                   body="Four SAP source types per instance · BDC gaps recorded, not zero-filled · Apply runs dbt."),
    ),
    lineage("[[slnc 250]] The upstream S A P tables in this demo are simulated; in a project, the adapters "
            "point at your own tables."),
    ask("Analyse hydrocarbon accounting", "One click and Cortex looks across volumes, valuation, owners and "
        "costs for where revenue is leaking."),
    close("So: production, revenue, land and field costs, [[slnc 200]] on any S A P, [[slnc 200]] in one "
          "view on Snowflake.", "Wellhead to owner check, one view", "Any SAP",
          "ECC, S/4HANA, BW or BDC, with land, field ticket and price feeds."),
]
