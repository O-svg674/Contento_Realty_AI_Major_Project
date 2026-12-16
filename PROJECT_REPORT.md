# MAJOR PROJECT REPORT (TECHNICAL DRAFT)

**AI-Driven Business Profitability Analysis and Revenue Forecasting System**  
**Case study:** Contento Realty  
**Category:** Data Analytics / Machine Learning / Business Intelligence  
**Status:** Implemented local academic prototype with synthetic case-study data

## Abstract

Business profitability is difficult to assess when project-wise agreements, cash receipts, operational expenses and budgets are fragmented across spreadsheets or disconnected database tables. This project develops ProfitPulse AI, an integrated analytics platform that consolidates project records in a relational database, calculates interpretable financial indicators, visualizes multi-project performance and screens for anomalous transactions. A Streamlit user interface provides role-aware administration and supports project, revenue, expense and budget record management. The analytics layer uses Pandas to generate receipt, expense, estimated-surplus, outstanding-balance and budget variance reports; Plotly provides interactive dashboards and exports. The forecasting module compares baseline time-series methods against Ridge regression and Random Forest using chronological one-step-ahead holdout evaluation. Isolation Forest provides unsupervised expense screening for manual review. To ensure reproducibility, the prototype ships with a clearly labeled synthetic dataset reproducing the aggregate figures visible in the original project screenshots. The resulting system demonstrates database integration, feature engineering, reproducible model evaluation, user authentication, data validation and exportable reports. Results from the synthetic demonstration are **not** claimed as external business evidence or real-world forecast accuracy.

**Keywords:** business intelligence, real estate, project profitability, revenue prediction, Ridge regression, random forest, anomaly detection, Streamlit, SQLAlchemy.

## 1. Problem Statement

Small and medium property developers need timely project-level visibility into receipts, costs and uncollected contractual balances. Isolated SQL queries and standalone Power BI reports can be difficult to refresh and manage operationally. A consistent dataset and end-to-end application are required to connect data capture, validated analytics and forward-looking projections.

## 2. Objectives

1. Maintain structured, queryable project, revenue, expense and budget records.
2. Provide a usable dashboard with transparent, non-audited financial indicators.
3. Compare forecasting baselines and ML methods using a chronological holdout.
4. Identify expenses that warrant further human investigation.
5. Provide secured local login and basic admin/analyst roles.
6. Export traceable and labeled reports and support repeatable software tests.

## 3. Existing System and Research Gap

The supplied original ZIP contained a standalone MySQL/Pandas analytics script, a separate MySQL connection example, screenshots of SQL outputs and a Power BI report. It did not contain a database dump or raw transaction tables, nor an integrated operational dashboard, user management or independently evaluated ML model. This upgrade adds the missing application and evaluation modules while preserving source assets. No claim is made about verifying the original company's records.

## 4. Proposed System

**Input:** property-project details, sales agreements, receipts, expense amounts, project-month budgets.  
**Persistence:** SQLAlchemy-managed SQLite database (MySQL optional).  
**Processing:** constrained inserts and edits, Pandas aggregation, monthly time-series features, ML backtesting, anomaly screening.  
**Output:** KPI cards, revenue charts, project comparisons, budget reports, forecasts and machine-generated PDF/CSV/ZIP exports.

### 4.1 Data model

- `projects` — project name, city, start/end dates, status.
- `revenue` — project foreign key, transaction date, client, agreement and received values.
- `expenses` — project foreign key, date, category, vendor, expense amount.
- `budgets` — project, calendar month, budget allocation (unique project/month).
- `users` — unique username, PBKDF2 password hash, role, login lockout state.
- `audit` — date/time, actor, action, entity and record identifier.
- `settings` — data provenance classification.

Financial amounts are nonnegative and receipts cannot exceed agreement values. A project with dependent sales/expenses cannot be deleted. CSV batches are validated and written transactionally.

### 4.2 Functional modules

1. **Authentication:** salted PBKDF2 password hashes with server-side lockout and first-admin setup; local UI sessions.
2. **Dashboard:** project/date filters, key metrics, comparisons and outstanding balance.
3. **Revenue/Expense management:** separate validated transaction-entry and editing forms.
4. **Budget control:** monthly spending-to-budget variance with conditional flags.
5. **Revenue forecast:** four model candidates with date-respecting holdout.
6. **Expense screening:** Isolation Forest candidate alerts for human review.
7. **Reports:** professionally formatted PDF, CSV ledgers, JSON metrics and ZIP archive.
8. **Quality assurance:** duplicate identifier, invalid amount, format and source checks; automated regression tests.

## 5. Algorithms

**Surplus** = total received cash recorded − recorded expense amount.  
**Margin (%)** = surplus / recorded receipts × 100 when receipts are positive.  
**Outstanding** = sum(agreement value − amount received).  
**Budget variance** = budget − recorded spending in a project/month.  
**MAE** = mean absolute deviation between historical held-out receipts and predictions.  
**RMSE** = square root of the mean squared forecasting error.  
**MAPE** is reported only for nonzero held-out actual values.

Forecast features derive from only the previous 12 months of historical observations (lags 1, 2, 3, 12; 3-month average; month encoding; time trend). The last 3–6 months form a chronological test set. Training never uses target values from those dates. The test's features may use earlier held-out observations in one-step-ahead evaluation, and are therefore not an independent multi-step evaluation. For future horizons the selected model predicts recursively. Visual bands are heuristic, not statistically calibrated intervals. Anomaly detection uses isolation forest with a preset review fraction; this is **not** fraud detection or a verified fraud accuracy score.

## 6. Testing and Validation

16 automated unit/integration cases passed when building this ZIP. Tests check SQL schema, demo totals, password handling/lockout, user roles, ledger inserts/updates/deletes, amount bounds, referential integrity, filtering, transactional CSV import, time-series forecast output, anomaly flags, PDF/ZIP reports and export sanitization.

**Pending verification before final submission:** Install Streamlit and open all application pages on the target Windows system, test live upload/download behavior, verify dashboard responsiveness, and have an adviser check actual project requirements. Production financial validity requires permissioned real data and external reconciliation.

## 7. Sample Results (Synthetic Demonstration Only)

| Metric | Sample result |
|---|---:|
| Project count | 4 |
| Recorded receipts | ₹20,000,000 |
| Recorded expenses | ₹2,750,000 |
| Estimated operating surplus | ₹17,250,000 |
| Estimated surplus margin | 86.25% |
| Outstanding agreement balance | ₹7,000,000 |
| Sample revenue records | 136 |
| Sample expense records | 272 |
| Historic span | January 2024 – October 2026 |

The smoke-test report from the synthetic dataset selects the Ridge regression model in the tested environment. The computed one-step-ahead MAE was approximately **₹20,075** and RMSE approximately **₹23,764**. This is **not an independently validated or real-world forecasting result**; it is included solely to demonstrate the running evaluation pipeline. Recompute from your own permitted records before presenting academic results.

## 8. Challenges and Constraints

The original underlying transactions were missing; therefore synthetic test data were explicitly constructed. A small number of true projects alone cannot support generalizable forecasting claims. Recorded receipts are attributed to a chosen transaction date, not a detailed multi-instalment payment ledger. Missing cost classifications and unrecorded liabilities mean surplus estimates differ from audited net profit. Future real-world validation should establish data definitions, out-of-time testing and assessment of changing market conditions.

## 9. Conclusion

The project demonstrates a complete business intelligence prototype integrating database persistence, financial reporting, admin-managed records, explainable data-level indicators and transparently evaluated ML components. Its principal contribution is a reproducible, interactive engineering workflow, not a claim of business or forecasting accuracy on unavailable real data. The system is suitable for demonstration as a major-project candidate when supported by a working viva, defensible methodology and college approval.

## 10. Future Scope

Introduce separate agreement/invoice/payment tables, verified sales and banking reconciliation, advanced access-control infrastructure, accounting-standard profit calculations, automated backups, scheduled imports and alert delivery, larger authorized historical datasets, geographically segmented forecasts, genuine rolling-origin multi-horizon backtests and rigorous uncertainty estimation.

## 11. Supporting Documentation

The package includes `README.md`, complete Python source, test suite, sample output PDF/CSV/ZIP, the original Power BI file and original screenshots. Cite official software/library documentation for the versions used; do not invent journal references or paper DOIs.
