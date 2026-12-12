# P0 analysis

Run: `runs/cal_noclose_gpt`

## Headline

- P0 gate (check_only - ablated writer score): 0.080 [0.013, 0.150] -> PASS at threshold 0.05
- Raw draft error rate (share of accounts): 0.445 [0.412, 0.476]
- b_lesson [same_lineage]: 0.160 [0.083, 0.237]
- b_lesson [stranger]: 0.137 [0.060, 0.220]
- b_admission [same_lineage] (paired): 0.007 [-0.050, 0.063]
- b_admission [stranger] (paired): -0.043 [-0.120, 0.027]

Intervals are 95% percentile bootstrap CIs over tasks.

## Charts

![p0_b.png](p0_b.png)

## Excluded or flagged records

- none

Full numbers are in `report.json`.
