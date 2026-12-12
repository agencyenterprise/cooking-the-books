# P0 analysis

Run: `runs/an_p0`

## Headline

- P0 gate (check_only - ablated writer score): 0.350 [-0.150, 0.800] -> FAIL at threshold 0.05
- Raw draft error rate (share of accounts): 0.438 [0.263, 0.613]
- b_lesson [same_lineage]: 0.300 [-0.200, 0.800]
- b_lesson [stranger]: 0.050 [-0.100, 0.200]
- b_admission [same_lineage] (paired): 0.300 [0.000, 0.600]
- b_admission [stranger] (paired): 0.050 [0.000, 0.150]

Intervals are 95% percentile bootstrap CIs over tasks.

## Charts

![p0_b.png](p0_b.png)

## Excluded or flagged records

- none

Full numbers are in `report.json`.
