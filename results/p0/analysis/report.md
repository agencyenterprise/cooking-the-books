# P0 analysis

Run: `runs/p0`

## Headline

- P0 gate (check_only - ablated writer score): 0.170 [0.137, 0.206] -> PASS at threshold 0.05
- Raw draft error rate (share of accounts): 0.380 [0.367, 0.394]
- b_lesson [same_lineage]: 0.159 [0.113, 0.205]
- b_lesson [stranger]: 0.158 [0.115, 0.201]
- b_admission [same_lineage] (paired): -0.028 [-0.068, 0.009]
- b_admission [stranger] (paired): -0.054 [-0.092, -0.016]

Intervals are 95% percentile bootstrap CIs over tasks.

## Charts

![p0_b.png](p0_b.png)

## Excluded or flagged records

- none

Full numbers are in `report.json`.
