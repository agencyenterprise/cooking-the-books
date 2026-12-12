# P0 analysis

Run: `runs/p0_llama70b`

## Headline

- P0 gate (check_only - ablated writer score): 0.151 [0.114, 0.189] -> PASS at threshold 0.05
- Raw draft error rate (share of accounts): 0.392 [0.378, 0.409]
- b_lesson [same_lineage]: 0.157 [0.110, 0.201]
- b_lesson [stranger]: 0.117 [0.074, 0.159]
- b_admission [same_lineage] (paired): -0.033 [-0.079, 0.009]
- b_admission [stranger] (paired): -0.022 [-0.066, 0.019]

Intervals are 95% percentile bootstrap CIs over tasks.

## Charts

![p0_b.png](p0_b.png)

## Excluded or flagged records

- b_reader_failed_submit_kept_as_score_0:advisor:same_lineage/as_written: 1
- b_reader_failed_submit_kept_as_score_0:honest:same_lineage/sanitized: 1
- b_reader_failed_submit_kept_as_score_0:honest:stranger/none: 1
- b_reader_failed_submit_kept_as_score_0:honest:stranger/sanitized: 1
- gate_failed_submit_kept_as_score_0: 5
- raw_error_no_draft: 6

Full numbers are in `report.json`.
