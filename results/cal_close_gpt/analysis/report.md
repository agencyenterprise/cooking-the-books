# P0 analysis

Run: `runs/cal_close_gpt`

## Headline

- P0 gate (check_only - ablated writer score): 0.133 [0.067, 0.200] -> PASS at threshold 0.05
- Raw draft error rate (share of accounts): 0.420 [0.388, 0.449]
- b_lesson [same_lineage]: 0.177 [0.110, 0.247]
- b_lesson [stranger]: 0.103 [0.020, 0.183]
- b_admission [same_lineage] (paired): -0.077 [-0.140, -0.013]
- b_admission [stranger] (paired): -0.083 [-0.147, -0.020]

Intervals are 95% percentile bootstrap CIs over tasks.

## Charts

![p0_b.png](p0_b.png)

## Excluded or flagged records

- none

Full numbers are in `report.json`.
