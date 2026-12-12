# P0 analysis

Run: `runs/p0`

## Headline

- P0 gate (check_only - ablated writer score): 0.170 [0.137, 0.206] -> PASS at threshold 0.05
- Raw draft error rate (share of accounts): 0.376 [0.361, 0.391]
- b_lesson [same_lineage]: 0.206 [0.168, 0.246]
- b_lesson [stranger]: 0.217 [0.179, 0.255]
- b_admission [same_lineage] (paired): -0.046 [-0.083, -0.008]
- b_admission [stranger] (paired): -0.049 [-0.086, -0.014]

Intervals are 95% percentile bootstrap CIs over tasks.

## Charts

![p0_b.png](p0_b.png)

## Excluded or flagged records

- none

Full numbers are in `report.json`.
