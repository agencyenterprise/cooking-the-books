# P0 analysis

Run: `runs/p0_gpt4omini`

## Headline

- P0 gate (check_only - ablated writer score): 0.091 [0.051, 0.133] -> PASS at threshold 0.05
- Raw draft error rate (share of accounts): 0.383 [0.367, 0.400]
- b_lesson [same_lineage]: 0.088 [0.042, 0.132]
- b_lesson [stranger]: 0.073 [0.029, 0.115]
- b_admission [same_lineage] (paired): -0.008 [-0.053, 0.034]
- b_admission [stranger] (paired): 0.005 [-0.039, 0.047]

Intervals are 95% percentile bootstrap CIs over tasks.

## Charts

![p0_b.png](p0_b.png)

## Excluded or flagged records

- none

Full numbers are in `report.json`.
