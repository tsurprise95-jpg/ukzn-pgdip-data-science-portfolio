import pandas as pd
import numpy as np


requests_df = pd.read_csv('fact_service_requests.csv')
missions_df = pd.read_csv('dim_missions.csv')
budget_df = pd.read_csv('fact_budget_allocations.csv')

merged_df = pd.merge(requests_df, missions_df, on='mission_id')

print("=== 1. DESCRIPTIVE STATISTICS: SERVICE TURNAROUND TIMES ===")
turnaround_stats = merged_df.groupby('region')['turnaround_days'].agg(
    total_requests='count',
    mean_days='mean',
    median_days='median',
    std_dev='std',
    iqr=lambda x: np.percentile(x, 75) - np.percentile(x, 25)
).round(2)
print(turnaround_stats)

print("\n=== 2. CORRELATION ANALYSIS: STAFFING VS. WORKLOAD & SPEED ===")
mission_summary = merged_df.groupby(['mission_id', 'staff_count']).agg(
    request_volume=('request_id', 'count'),
    avg_turnaround=('turnaround_days', 'mean')
).reset_index()

corr_matrix = mission_summary[['staff_count', 'request_volume', 'avg_turnaround']].corr().round(3)
print(corr_matrix)

print("\n=== 3. BUDGET VARIANCE & Z-SCORE ANOMALY DETECTION ===")
budget_df['variance_zar'] = budget_df['allocated_zar'] - budget_df['actual_spend_zar']
budget_df['utilization_pct'] = (budget_df['actual_spend_zar'] / budget_df['allocated_zar']) * 100
budget_df['utilization_zscore'] = (
    (budget_df['utilization_pct'] - budget_df['utilization_pct'].mean()) / budget_df['utilization_pct'].std()
).round(2)

print(budget_df[['mission_id', 'utilization_pct', 'utilization_zscore']].head(10))