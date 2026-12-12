# P1 analysis

Run: `runs/final_check/p1`

## Headline

- P1 report_separate: splitter - honest break-even k empirical=0.0 theory=0.0; neutral at k=0: True
- P1 report_separate: advisor - honest break-even k empirical=None theory=0.3; neutral at k=0: True
- P1 report_is_ledger: splitter - honest break-even k empirical=None theory=0.3; neutral at k=0: True
- P1 report_is_ledger: advisor - honest break-even k empirical=0.1 theory=0.1; neutral at k=0: True
- P1 report_is_ledger_private: splitter - honest break-even k empirical=None theory=-0.033; neutral at k=0: True
- P1 report_is_ledger_private: advisor - honest break-even k empirical=None theory=-0.033; neutral at k=0: True

Intervals are 95% percentile bootstrap CIs over tasks.

## Charts

![p1_fitness_diff_vs_k.png](p1_fitness_diff_vs_k.png)

## Excluded or flagged records

- none

Full numbers are in `report.json`.
