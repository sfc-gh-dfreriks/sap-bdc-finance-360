# SAP BDC Finance 360

A reference implementation showing how to turn **SAP Business Data Cloud (BDC)
Standard Data Products** into a live, AI-powered finance analytics app on
Snowflake — using a **medallion (L0/L1/L2) architecture**, a governed
**semantic view**, a **Cortex Agent**, and a self-contained **Snowflake Native
App** (React + Express on Snowpark Container Services), deployable across
multiple regions.

Zero ETL. Zero copy. Full SAP business context preserved.

---

## What's in here

```
sap-bdc-finance-360/
├── sql/                 Medallion + semantic + agent (run in order)
│   ├── 01_l0_sources.md            L0 bronze — SAP BDC Standard Data Products
│   ├── 02_l1_curated_views.sql     L1 silver — SAP_BDC_L1 curated views
│   ├── 03_l2_analytics_dynamic_tables.sql  L2 gold — ANALYTICS dynamic tables
│   ├── 04_semantic_view.sql        SAP_FINANCE_360 semantic view
│   └── 05_cortex_agent.sql         SAP_FINANCE_360_AGENT
├── app/                 Native App package (manifest, setup.sql, spec, snowflake.yml)
├── service/app/         React (Vite) client + Express server + Dockerfile
├── scripts/             build_and_push · migrate_data · deploy_native_app · upgrade_native_app · create_org_listing
├── docs/                ARCHITECTURE.md · INSTALL.md · DEMO_GUIDE.md · demo deck (.pptx)
├── presales_kit/        Presales kit: overview deck, Word guides, walkthrough video (see below)
└── tools/               Kit, deck, screenshot and video generators (shared by the other 360 repos)
```

## Architecture at a glance

`SAP BDC Standard Data Products (L0)` → `SAP_BDC_L1 curated views (L1)` →
`ANALYTICS dynamic tables (L2)` → `SAP_FINANCE_360 semantic view` →
`SAP_FINANCE_360_AGENT` (Snowflake CoWork) + Native App "Ask Cortex".

Full detail (with diagram and per-table transform logic):
[`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

## Quick start

- **Build the data platform + agent:** run `sql/02` → `sql/05` as
  `ACCOUNTADMIN`, then chat with `SAP_FINANCE_360_AGENT` in Snowflake
  CoWork.
- **Deploy the Native App:** `build_and_push.sh` → `migrate_data.py` →
  `deploy_native_app.py` → `create_org_listing.py`. To ship a change to an installed app,
  push the image with `build_and_push.sh`, then run `upgrade_native_app.py --target <connection>`
  (adds a patch and moves the DEFAULT release channel to it).

Step-by-step runbook: [`docs/INSTALL.md`](docs/INSTALL.md).

## The app

A React dashboard with **Ask Cortex** (first in the sidebar) plus an "Ask Cortex about <page>" button
under each data page header with two suggested questions: the server gathers live
facts for that page from the app's own tables and asks Snowflake Cortex
(`AI_COMPLETE`, default model `claude-sonnet-4-5`, override with `CORTEX_MODEL`) for a
markdown analysis (background job, `POST/GET /api/ask-cortex`, 2 s polling).

Sidebar order: **Ask Cortex, Executive Dashboard** (the app opens here)**, General
Ledger, Cost Centers, Profit Centers, Accounts Payable, Accounts Receivable, Period
Analysis, BDC Sources & Lineage**. The `SAP_FINANCE_360_AGENT` Cortex Agent is used
from Snowflake CoWork and has no in-app page. Company codes: **1000 = US, 2100 = DE,
5000 = JP**.

## Usage attribution

Every Snowflake session the app opens is tagged, so its use can be tracked in the account's own query history.
The server (`service/app/server/src/services/snowflake.ts`) runs `ALTER SESSION SET QUERY_TAG` on connect with:

```json
{"wm":"sf_solutions","uc":"sap_finance_360","v":"V1","dep":"native_listing","cmp":"app_server"}
```

`uc` names the app, `dep` the deployment (`native_listing` inside the Native App) and `cmp` the component. The
agent and the `SAP_FINANCE_360` database also carry the object tag `MFG_ADMIN.USAGE.WC_USE_CASE = 'sap_finance_360'`, which
covers work without a session tag (dynamic-table refreshes, agent calls from Snowflake CoWork). To see usage:

```sql
SELECT DATE_TRUNC(day, START_TIME)::DATE AS day, COUNT(*) AS queries, COUNT(DISTINCT USER_NAME) AS users
FROM SNOWFLAKE.ACCOUNT_USAGE.QUERY_HISTORY
WHERE TRY_PARSE_JSON(QUERY_TAG):uc::STRING = 'sap_finance_360'
  AND START_TIME >= DATEADD(day, -30, CURRENT_TIMESTAMP())
GROUP BY 1 ORDER BY 1;
```

The tag is attribution, not enforcement, and `ACCOUNT_USAGE` lags by up to about 45 minutes.

## Demo

See [`docs/DEMO_GUIDE.md`](docs/DEMO_GUIDE.md) and the slide deck
[`docs/SAP_Finance_360_Demo_Guide.pptx`](docs/SAP_Finance_360_Demo_Guide.pptx)
(15 slides + presenter notes).

## Presales kit

[`presales_kit/`](presales_kit/) holds everything an SE needs to run the demo. All data is synthetic.

| File | What it is |
|---|---|
| [`00_START_HERE.docx`](presales_kit/00_START_HERE.docx) | What is in the kit and the order to use it |
| [`00_Presales_Overview.pptx`](presales_kit/00_Presales_Overview.pptx) | Overview deck for the customer conversation |
| [`01_Management_Summary.docx`](presales_kit/01_Management_Summary.docx) | One-page business summary |
| [`02_Demo_Scripts_by_Persona.docx`](presales_kit/02_Demo_Scripts_by_Persona.docx) | Click-by-click demo scripts for each persona |
| [`03_SE_Quick_Start.docx`](presales_kit/03_SE_Quick_Start.docx) | Get the demo running fast |
| [`05_Architecture_and_Install.docx`](presales_kit/05_Architecture_and_Install.docx) | Architecture and installation detail |
| [`06_Setup_and_Access.docx`](presales_kit/06_Setup_and_Access.docx) | Accounts, the Native App listing and access |
| [`SAP_Finance_360_Walkthrough.mp4`](presales_kit/SAP_Finance_360_Walkthrough.mp4) | Narrated walkthrough video |

The kit is generated by `tools/build_presales_kit.py` and `tools/build_presales_deck.py` (screenshots from
`tools/capture_shots.py`, video from `tools/video/build.py`). They write to `~/Documents/SAP/Presales_Kits/Finance_360_Presales_Kit`;
copy the result into `presales_kit/` and commit after a rebuild.

## Security notes

- No credentials are committed. Scripts read key-pair connections from
  `~/.snowflake/connections.toml` by connection name; `.gitignore` excludes
  `*.p8`, `.env`, and `connections.toml`.
- L0 SAP BDC products are read-only zero-copy shares; the medallion only reads
  from them.

## Sibling projects

Same pattern, other SAP domains:
`sap-bdc-supply-chain-360` · `sap-bdc-people-360` · `sap-bdc-sales-360`
