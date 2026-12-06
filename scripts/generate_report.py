import pandas as pd

# Load datasets
df_missions = pd.read_csv('dim_missions.csv')
df_services = pd.read_csv('dim_service_types.csv')
df_requests = pd.read_csv('fact_service_requests.csv')
df_budgets = pd.read_csv('fact_budget_allocations.csv')


total_requests = len(df_requests)
avg_turnaround = df_requests['turnaround_days'].mean()
avg_satisfaction = df_requests['satisfaction_score'].mean()


df_merged = df_requests.merge(df_missions, on='mission_id')
regional_summary = df_merged.groupby('region').agg(
    total_requests=('request_id', 'count'),
    avg_turnaround_days=('turnaround_days', 'mean')
).reset_index()


budget_summary = df_budgets.merge(df_missions, on='mission_id')
budget_summary['variance'] = budget_summary['allocated_zar'] - budget_summary['actual_spend_zar']


report_content = f"""# EXECUTIVE OPERATIONAL REPORT: DIPLOMATIC & CONSULAR SERVICES
**Prepared for:** Portfolio of Evidence – UKZN PGDip Data Science  
**Data Source:** Sector Operations Schema (Mirrored Production Architecture)  

---

## 1. Executive Summary
This report analyzes service delivery efficiency, turnaround times, and resource allocation across regional diplomatic missions. Using centralized relational data cleansing and ETL pipelines, the metrics below reflect operational throughput for strategic decision-making.

* **Total Service Requests Tracked:** {total_requests:,}
* **Overall Average Turnaround Time:** {avg_turnaround:.2f} business days
* **Average Citizen Satisfaction Score:** {avg_satisfaction:.2f} / 5.00

---

## 2. Regional Performance & Turnaround Breakdown
| Region | Total Requests | Average Turnaround (Days) |
| :--- | :--- | :--- |
"""

for _, row in regional_summary.iterrows():
    report_content += f"| {row['region']} | {row['total_requests']:,} | {row['avg_turnaround_days']:.2f} |\n"

report_content += """
---

## 3. Financial Budget Allocation & Variance Summary
| Mission Name | Allocated Budget (ZAR) | Actual Spend (ZAR) | Variance (ZAR) |
| :--- | :--- | :--- | :--- |
"""

for _, row in budget_summary.iterrows():
    report_content += f"| {row['mission_name']} | R {row['allocated_zar']:,.2f} | R {row['actual_spend_zar']:,.2f} | R {row['variance']:,.2f} |\n"

report_content += """
---
*Report automatically generated via Python ETL & Analytics Pipeline.*
"""

# Save the report as a Markdown file
with open("executive_operational_report.md", "w", encoding="utf-8") as f:
    f.write(report_content)

print("Executive Operational Report successfully generated and saved as 'executive_operational_report.md'!")