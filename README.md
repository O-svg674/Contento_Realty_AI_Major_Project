# CONTENTO REALTY — PROFITPULSE AI
### AI-Driven Business Profitability Analysis and Revenue Forecasting System

**Academic major-project package · Version 2.0 · Python 3.11+ · INR (₹)**

This is an upgraded working application built around the uploaded `Om.zip` project. The original archive contained Python MySQL analysis scripts, SQL result screenshots, and a Power BI `.pbix` report, **but no MySQL dump or raw CSV dataset**. The upgraded app includes a **clearly labeled, reproducible synthetic case-study database** for instant demonstration, not real company transactions. The original Power BI file, source code and screenshots are retained in `original/`.

## Quick start on Windows (VS Code compatible)

1. Install **Python 3.11, 3.12 or 3.13** and VS Code. Tick **Add Python to PATH** during installation.
2. Extract the entire ZIP into a regular folder (do not run from inside ZIP).
3. Double-click **`run.bat`**. It creates a virtual environment, installs `requirements.txt`, and launches Streamlit. An internet connection is required for the first install.
4. If it does not open automatically, visit **http://localhost:8501**.
5. **First launch:** choose an admin username and strong password (10+ characters, mixed case and a number). There is intentionally **no preset admin password**.
6. Sign in. The demo DB already includes 4 projects and realistic-looking *synthetic* transactions, so every page has output immediately.

### Manual commands in VS Code (Windows PowerShell)

```powershell
cd "C:\path\to\Contento_Realty_AI_Major_Project"
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

If PowerShell blocks activation, **do not change system-wide policy**; call the interpreter directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

macOS / Linux: `bash run.sh`. For headless servers: `streamlit run app.py --server.address 0.0.0.0` behind HTTPS and a suitable reverse proxy. Do not expose a local demo directly to the internet.

## Main workspace

| Area | Implemented functions |
|---|---|
| Executive Dashboard | Six+ KPIs; revenue/expense trend; project surplus; expense mix; management alerts; date/project filters |
| Project Portfolio | Create, edit, delete unreferenced projects, track status/location |
| Revenue Ledger | Add/edit/delete agreement and received amounts; outstanding derived automatically |
| Expense Management | Add/edit/delete expense records by category and vendor |
| Budget Intelligence | Monthly project budgets, actual vs budget and over-budget flags |
| AI Revenue Forecast | 4 competing models, temporal holdout MAE/RMSE/MAPE, 1–12-month recursive forecasts |
| Anomaly Detection | Isolation Forest expense screening with review queue and export |
| Reports & Exports | Printable PDF, CSV, KPI JSON and ZIP bundle; optional forecast evaluation exports |
| Data Quality & Import | Validation dashboard, downloadable CSV templates, transactional CSV import |
| Administration | First-run admin setup, user roles, password updates, login lockout and audit log |
| Project Guide | Architecture overview, ethical reporting limits and viva talking points |

The app uses `st.session_state` to manage authenticated sessions. It is intended for a student demo and local/private use. For an internet-facing production deployment, add enterprise IAM/SSO, MFA, role authorization middleware, session persistence/revocation across instances, TLS/reverse proxy, backups and operational monitoring.

## Technical architecture

```mermaid
flowchart LR
    A[Streamlit UI + forms] --> B[Validation + access-controlled UI]
    B --> C[SQLAlchemy database repository]
    C --> D[(SQLite demo / optional MySQL)]
    C --> E[Pandas KPI + data quality]
    E --> F[Scikit-learn forecast]
    E --> G[Isolation Forest screening]
    E --> H[Plotly visualizations]
    E --> I[PDF / CSV / ZIP exports]
    F --> H
    G --> H
```

Schema: `projects 1 — N revenue`; `projects 1 — N expenses`; `projects 1 — N budgets`; separate `users`, `audit` and `settings` tables. Foreign keys, constraints and project-month uniqueness are enforced by the database. Database creation uses SQLAlchemy `metadata.create_all()`; no manual SQL import is required for first run.

## Existing project figures, faithfully reproduced

The original SQL screenshots show the following **aggregate** figures. The bundled sample transactions were generated to produce these totals, but must **not** be passed off as recovered company records:

| Project | Received ₹ | Expenses ₹ | Estimated surplus ₹ |
|---|---:|---:|---:|
| Green Valley | 6,500,000 | 950,000 | 5,550,000 |
| Sky Heights | 6,000,000 | 500,000 | 5,500,000 |
| Business Square | 4,000,000 | 1,200,000 | 2,800,000 |
| Royal Residency | 3,500,000 | 100,000 | 3,400,000 |
| **Total** | **20,000,000** | **2,750,000** | **17,250,000** |

Outstanding agreement balance: **₹7,000,000**. Estimated margin: **86.25%**. **Important:** these are *not* audited statutory net profit figures.

The generator in `src/demo.py` creates 34 calendar months (Jan 2024 through Oct 2026), 136 revenue records, 272 expense records and 136 budget rows. Seed values and allocation are deterministic for testing and learning. **Synthetic-data prediction errors do not prove performance on real revenue.**

## Forecast methodology (explain this in viva)

1. Aggregate recorded receipts into a continuous monthly series (zero-fill gaps between first and last transaction).
2. Require **at least 18 months** of history; decline to forecast when insufficient.
3. Build only lag-based historical features: lag-1/2/3, trailing three-month mean, lag-12, cyclical month encoding and time index.
4. Hold out the last 3–6 months, without training on them. One-step-ahead validation for each held-out month may use actual values from earlier holdout months as known historical observations. This is **not** a multi-step backtest.
5. Compare previous-month baseline, 12-month seasonal baseline, Ridge regression and Random Forest. Select the lowest MAE. Show true MAE and RMSE and MAPE when defined.
6. Fit selected model on available history and recursively forecast 1–12 months.
7. Display an **indicative heuristic** residual-based range, explicitly **not** a statistically calibrated confidence interval.

Anomaly detection uses an Isolation Forest trained on log transaction amounts and amount relative to project/category median. Approximately 7% of a sufficiently large dataset is flagged for review by the configured contamination parameter. **Flags are not fraud accusations.**

## Important financial interpretation

- **Recorded receipts** are `SUM(amount_received)` for the recorded transaction dates; agreement values are not treated as collected cash.
- **Outstanding agreement balance** = `SUM(agreement_value) - SUM(amount_received)`; there is no independent bank settlement reconciliation.
- **Estimated operating surplus** = receipts minus recorded expenses. It excludes possible finance costs, taxes, depreciation, accruals, unrecorded costs and other accounting adjustments. Never label it audited net profit.
- The model treats each revenue record as an agreement/receipt snapshot assigned to a transaction date. Editing its received amount adjusts the snapshot for that date; the system does **not** reconstruct historical staged payment events. For full accounting, add an invoice/receipt payment ledger.
- Budget reports measure **only project-months for which budgets exist**. Date filters apply to recorded transaction dates.
- Demo/mixed origin labels appear in the UI and exports.

## Use your own data / optional MySQL

For **new actual data**, change `DATABASE_URL` in a local `.env` file (copy `.env.example`) to another SQLite file such as `sqlite:///data/real_company.db`. The application will create the schema in the new empty DB. First launch will prompt to create a new admin. Import projects first, then revenue/expenses/budgets from the UI with matching project names and ISO dates.

For MySQL 8+:

```sql
CREATE DATABASE contento_realty CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

Then in `.env`:

```env
DATABASE_URL=mysql+pymysql://USERNAME:URL_ENCODED_PASSWORD@localhost:3306/contento_realty?charset=utf8mb4
```

MySQL is optional; default SQLite works without a MySQL installation. Use URL percent-encoding for reserved characters in passwords. Never upload your `.env` or personal/customer data to GitHub. Existing original Power BI `.pbix` may have connections to an older MySQL schema; its queries are **not automatically rewired**. Use the CSV export from the new app in Power BI if needed.

## Generate outputs and test

```bash
python scripts/smoke_check.py
python -m pytest tests -q
```

The smoke script checks the entire analytics/ML/report pipeline and writes real, machine-generated outputs into `sample_outputs/`, including a PDF management report, full export ZIP and forecast CSV. The project ZIP includes those outputs already, for quick viva preparation.

Automated test cases cover schema creation, sample-data totals, password hashing and lockout, first admin and roles, CRUD, financial validation, foreign-key protection, project/date filters, CSV atomicity, forecast backtesting, anomaly flags, report files, CSV formula sanitization and data quality. **16 automated tests passed** in the package-building environment. The Streamlit server/UI could not be browser-tested there because external package installation was unavailable; install dependencies on your machine and verify the final UI interactively before assessment.

## Folder map

```text
Contento_Realty_AI_Major_Project/
├── app.py                      # Full Streamlit UI
├── src/
│   ├── db.py                   # DB access, credentials, transactional CRUD/import
│   ├── models.py               # SQLAlchemy relational tables
│   ├── demo.py                 # Clearly labeled synthetic dataset generator
│   ├── analytics.py            # KPI / budgets / reconciliation sanity checks
│   ├── ml.py                   # Real ML pipelines and chronological evaluation
│   ├── reports.py              # PDF / CSV / ZIP outputs
│   ├── security.py             # Salted password hashing
│   └── config.py               # Environment, paths, provenance
├── data/contento_realty.db    # Ready-to-view sample (NO preset users)
├── scripts/init_demo.py       # Seed empty DB if you change DB URL
├── scripts/smoke_check.py     # Run functional pipeline / recreate exports
├── sample_outputs/            # Real demo CSV/PDF/ZIP outputs
├── tests/                     # Automated pytest suite
├── original/                  # Original PBIX, SQL screenshots, legacy scripts
├── .streamlit/config.toml
├── run.bat / run.sh            # Local launchers
├── Dockerfile                 # Optional container build
├── requirements.txt
├── .env.example
├── PROJECT_REPORT.md          # Technical/academic write-up
├── VIVA_GUIDE.md              # Presentation and common questions
└── README.md
```

### Limitations and future scope

The ZIP is a functioning **local academic prototype**, not a certified accounting or real-estate ERP system. Before real deployment, obtain authorized verified financial records, use a dedicated invoice/payment ledger, validate accounting classifications, conduct privacy/security reviews, add database migrations and backups, establish policy-based service-side permissions, and evaluate ML against *actual* holdout data. Do **not** invent training accuracy or real company transactions.
