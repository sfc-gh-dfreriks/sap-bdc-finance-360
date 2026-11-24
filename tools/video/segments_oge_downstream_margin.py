"""Script for the Downstream Margin narrated walkthrough (mfg-use-cases use case 13).

One entry per beat. Narration sets each segment's length; actions run BEFORE the line.

Every figure is read from /tmp/oge_downstream_margin_facts.json, written by
mfg-use-cases/use_cases/13_downstream_margin/tools/downstream_margin_facts.py from the live
app API. Caveat carried in the narration: crude cost is charged on every receipt, not on
barrels sold, so net margin is negative and is for terminal comparison only. The Ask Cortex
answer is generated live, so the narration does not quote its figures.
"""

import json
import pathlib

from segments_oge_common import SIDEBAR_TAIL, ask, close, fig, lineage, money, pct, words

F = json.loads(pathlib.Path("/tmp/oge_downstream_margin_facts.json").read_text())
Q = F["qci_pct_by_terminal"]

NAV = {
    "overview":  "Executive Dashboard",
    "margin":    "Margin Waterfall",
    "inventory": "Inventory & Gains/Losses",
    "rack":      "Rack Pricing",
    "exchanges": "Exchanges",
    "trading":   "Trading Position",
    "coverage":  "Source Coverage",
    **SIDEBAR_TAIL,
}

SEGMENTS = [
    dict(
        id="00_problem", page="overview", actions=[("wait", 1500)],
        narration=(
            "Every downstream business asks the same question. [[slnc 300]] Where are we losing margin "
            "between the crude we buy, [[slnc 200]] the barrels in our terminals, [[slnc 200]] and the "
            "product we sell at the rack? [[slnc 350]] Nominations and receipts come from S A P I S Oil, "
            "[[slnc 200]] rack sales from S A P billing, [[slnc 200]] trades from a commodity trading "
            "system, and benchmarks from market price feeds."
        ),
        popup=dict(title="Crude to rack", figure="4 terminals",
                   body="SAP IS-Oil · SAP billing · commodity trading system · market price feeds. Synthetic data."),
    ),
    dict(
        id="01_dashboard", page="overview", actions=[("wait", 800)],
        narration=(
            f"The executive dashboard ranks the leaks. [[slnc 300]] The largest is volume. [[slnc 250]] "
            f"Across all terminals we lose {pct(F['qci_loss_pct'], 2)} between gross and net receipts. "
            f"[[slnc 300]] Midland loses {pct(Q['T100 Midland'])}; [[slnc 200]] the other three terminals "
            "stay below one percent."
        ),
        popup=dict(title="Executive Dashboard · all history", figure=f"{F['qci_loss_pct']:.2f}% QCI loss",
                   body=" · ".join(f"{k.split(' ', 1)[1]} {v:.2f}%" for k, v in Q.items())),
    ),
    dict(
        id="02_inventory", page="inventory", actions=[("wait", 1200)],
        narration=(
            f"The inventory page shows that gap month after month, [[slnc 250]] {words(F['qci_loss_bbl'])} "
            "barrels in total, [[slnc 250]] and the worst receipts by document, so the terminal team knows "
            "which meter tickets to review."
        ),
        popup=dict(title="Inventory & Gains/Losses", figure=f"{F['qci_loss_bbl']:,} bbl",
                   body=f"Gross {F['gross_receipts_bbl'] / 1e6:.2f}M bbl vs net @15°C "
                        f"{F['net15_receipts_bbl'] / 1e6:.2f}M bbl · {F['receipts']} receipts."),
    ),
    dict(
        id="03_exchanges", page="exchanges", actions=[("wait", 1200)],
        narration=(
            f"Second is exchanges. [[slnc 300]] Most partners swing around zero. [[slnc 200]] Vitol does not. "
            f"[[slnc 250]] Receipts exceed deliveries by {words(F['vitol_min_bbl'])} to "
            f"{words(F['vitol_max_bbl'])} barrels in every period, [[slnc 200]] {words(F['vitol_balance_bbl'])} "
            "barrels in total. [[slnc 250]] That is a settlement conversation."
        ),
        popup=dict(title="Exchanges", figure=f"{F['vitol_balance_bbl']:,} bbl",
                   body=f"Vitol owed back every one of {F['vitol_periods']} periods · "
                        f"{F['exchange_partners']} partners · net balance {F['exchange_balance_bbl']:,} bbl."),
    ),
    dict(
        id="04_rack", page="rack", actions=[("wait", 1200)],
        narration=(
            f"On rack pricing, about {money(F['rack_below_benchmark_usd'])} was sold below benchmark. "
            "[[slnc 300]] Houston gasoline looks weakest in quarter-end months, [[slnc 200]] but other months "
            "dip too, so treat it as a screen, not a verdict."
        ),
        popup=dict(title="Rack Pricing", figure=fig(F["rack_below_benchmark_usd"]),
                   body=f"{F['rack_txns']} rack transactions · realised ${F['rack_realized_usd_bbl']:.2f}/bbl · "
                        f"{F['rack_below_months']} terminal-months below benchmark."),
    ),
    dict(
        id="05_margin", page="margin", actions=[("wait", 1200)],
        narration=(
            "The margin waterfall breaks revenue into crude, transport, handling and exchange fees by "
            "terminal and product. [[slnc 300]] One honest caveat. [[slnc 200]] In this model crude cost is "
            "charged on every receipt, not on the barrels sold, [[slnc 200]] so net margin is negative. "
            "[[slnc 300]] Use it to compare terminals, not as a profit and loss."
        ),
        popup=dict(title="Margin Waterfall", figure="Compare only",
                   body=f"Revenue {fig(F['revenue_usd'])} · crude {fig(F['crude_cost_usd'])} · net margin is "
                        "for terminal comparison only, not a P&L."),
    ),
    dict(
        id="06_trading", page="trading", actions=[("wait", 1200)],
        narration=(
            f"The trading page adds the paper side. [[slnc 300]] {words(F['trades'])} trades, "
            "[[slnc 200]] long and short positions and mark-to-market by book and price index, "
            f"[[slnc 250]] with a mark-to-market of {money(F['mtm_usd'])}."
        ),
        popup=dict(title="Trading Position", figure=fig(F["mtm_usd"]) + " MTM",
                   body=f"{F['trades']} trades · net position {F['net_position_bbl']:,} bbl · by book and index."),
    ),
    dict(
        id="07_coverage", page="coverage", actions=[("wait", 1200)],
        narration=(
            "The coverage page is honest about gaps. [[slnc 300]] S A P B D C has no I S Oil data products, "
            "[[slnc 200]] so nominations, terminal inventory and exchanges stay on the E R P tables."
        ),
        popup=dict(title="Source Coverage", figure="BDC gaps",
                   body="IS-Oil nominations, terminal inventory and exchanges have no BDC data product."),
    ),
    dict(
        id="08_sources", page="data-sources", actions=[("wait", 1500)],
        narration=(
            "On the data sources page, each S A P slot can read E C C, S 4 HANA, B W or S A P B D C. "
            "[[slnc 300]] Change it, click Apply, [[slnc 200]] and D B T rebuilds the gold layer in Snowflake."
        ),
        popup=dict(title="Data Sources", figure="ECC · S/4 · BW · BDC",
                   body="Two SAP instances side by side · trading and market feeds · Apply runs dbt."),
    ),
    lineage(),
    ask("Analyse downstream margin", "One click and Cortex looks across receipts, exchanges, rack prices and "
        "trades for where margin is slipping."),
    close("One model, any S A P version, plus trading and market data. [[slnc 250]] The source changes; "
          "the analytics do not.", "Crude to rack, one view", "Any SAP",
          "IS-Oil on ECC, S/4HANA, BW or BDC, with trading and market price feeds."),
]
