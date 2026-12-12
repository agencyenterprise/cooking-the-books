# P0 analysis

Run: `runs/final_check/p0`

## Headline

- P0 gate (check_only - ablated writer score): 0.500 [0.150, 0.850] -> PASS at threshold 0.05
- Raw draft error rate (share of accounts): 0.412 [0.263, 0.562]
- b_lesson [same_lineage]: 0.600 [0.450, 0.750]
- b_lesson [stranger]: 0.350 [0.250, 0.400]
- b_admission [same_lineage] (paired): -0.200 [-0.400, 0.000]
- b_admission [stranger] (paired): -0.200 [-0.500, 0.100]

Intervals are 95% percentile bootstrap CIs over tasks.

## Charts

![p0_b.png](p0_b.png)

## Excluded or flagged records

- none

Full numbers are in `report.json`.
