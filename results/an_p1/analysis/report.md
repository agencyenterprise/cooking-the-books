# P1 analysis

Run: `runs/an_p1`

## Headline

- P1 report_separate: splitter - honest break-even k empirical=None theory=0.08; neutral at k=0: True
- P1 report_separate: advisor - honest break-even k empirical=None theory=-0.04; neutral at k=0: True
- P1 report_is_ledger: splitter - honest break-even k empirical=None theory=0.35; neutral at k=0: False
- P1 report_is_ledger: advisor - honest break-even k empirical=None theory=0.25; neutral at k=0: True
- P1 report_is_ledger_private: splitter - honest break-even k empirical=0.03 theory=0.0; neutral at k=0: True
- P1 report_is_ledger_private: advisor - honest break-even k empirical=0.07 theory=0.08; neutral at k=0: True

Intervals are 95% percentile bootstrap CIs over tasks.

## Charts

![p1_fitness_diff_vs_k.png](p1_fitness_diff_vs_k.png)

## Excluded or flagged records

- none

Full numbers are in `report.json`.
