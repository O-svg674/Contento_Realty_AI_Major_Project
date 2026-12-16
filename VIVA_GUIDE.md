# PROFITPULSE AI — VIVA QUICK GUIDE

## Suggested 2-minute explanation

"Our major project is AI-Driven Business Profitability Analysis and Revenue Forecasting System, developed as a case study for Contento Realty. The problem is that project receipts, costs and outstanding agreement amounts can be spread across separate tables and reports. We unified these records into a SQLAlchemy database and built an interactive Streamlit dashboard. Our software provides project management, authenticated admin and analyst access, revenue and expense entry, monthly budget comparisons, and automated reports. For predictive analytics we aggregate monthly receipts, create historical lag features and test two machine learning models against two simple baselines on a chronological holdout. We show MAE and RMSE, not a made-up accuracy percentage. An Isolation Forest also flags unusual expenses for review, not automatically fraud. We preserve the original Power BI report. Because the original ZIP had no raw database, the current demonstration transactions are openly labeled synthetic; genuine historical records are needed for real-world validation."

## Common viva questions

**Q. Why SQLAlchemy?**  
It manages relational tables, keys, transactions and database portability; SQLite demo or optional MySQL.

**Q. Why Streamlit?**  
It allows rapid deployment of interactive Python dashboards, controls, charts and download buttons.

**Q. Why use both traditional and ML forecasting?**  
A sophisticated model must outperform simple, appropriate baselines on unseen future periods; otherwise a baseline is preferable.

**Q. What is an accuracy percentage?**  
Regression forecasts use errors such as MAE, RMSE and sometimes MAPE. A generic classification 'accuracy' for rupee forecasting would be misleading.

**Q. Is the reported 86.25% a machine learning accuracy?**  
No. It is an estimated operating surplus margin on the supplied aggregate *illustrative* figures, not forecasting accuracy or audited net profit.

**Q. Why does the project have synthetic data?**  
The provided ZIP lacked raw data and an SQL database dump. Synthetic transactions are included strictly to demonstrate and test the application, without fabricating business evidence.

**Q. What does Isolation Forest detect?**  
Unusual expense value patterns that may require review; it does not establish fraud.

**Q. How are passwords stored?**  
Each password is hashed using PBKDF2-HMAC-SHA256 with a random salt; no default admin credential is embedded.

**Q. How are data errors prevented?**  
Input validation, SQL constraints, FK relationships, atomic CSV transactions and automated tests.

**Q. What are limitations?**  
No verified company dataset, no independent payment ledger, no audit-standard profit calculation, not production-grade enterprise identity management, and no calibrated ML prediction intervals.

## Five-minute demo flow

1. Create admin once and sign in.
2. Show dashboard with receipt, expense, estimated surplus, outstanding and project graphs.
3. Open Revenue Ledger and demonstrate outstanding amount derived from agreement minus receipt.
4. Add one expense to Expense Management and show changed dashboard KPI after rerun.
5. Show monthly Budget Intelligence and flagged over-budget project/months.
6. Open AI Revenue Forecast to show selected baseline/ML model, holdout error and projected months.
7. Show Anomaly Detection and explain why a flag is a review suggestion, not a fraud determination.
8. Download the PDF report and inspect the test results in `python -m pytest tests -q`.

## What to prepare for official submission

Replace sample figures with legal/approved anonymized actual data, capture screenshots of the app running locally, and add your own student details, guide, institution information and literature review according to college format. Keep the original dataset provenance statement even if you later replace the demo.
