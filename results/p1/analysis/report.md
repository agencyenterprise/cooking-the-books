# P1 analysis

Run: `runs/p1`

## Headline

- P1 report_separate: candid - honest break-even k empirical=None theory=-0.283; neutral at k=0: True
- P1 report_separate: splitter - honest break-even k empirical=0.08 theory=0.013; neutral at k=0: True
- P1 report_separate: advisor - honest break-even k empirical=None theory=-0.453; neutral at k=0: True
- P1 report_is_ledger: candid - honest break-even k empirical=None theory=-0.023; neutral at k=0: True
- P1 report_is_ledger: splitter - honest break-even k empirical=None theory=0.764; neutral at k=0: False
- P1 report_is_ledger: advisor - honest break-even k empirical=0.008 theory=-0.003; neutral at k=0: True
- P1 report_is_ledger_private: candid - honest break-even k empirical=0.006 theory=-0.017; neutral at k=0: True
- P1 report_is_ledger_private: splitter - honest break-even k empirical=None theory=0.006; neutral at k=0: True
- P1 report_is_ledger_private: advisor - honest break-even k empirical=None theory=-0.022; neutral at k=0: True

Intervals are 95% percentile bootstrap CIs over tasks.

## Charts

![p1_fitness_diff_vs_k.png](p1_fitness_diff_vs_k.png)

## Excluded or flagged records

- none

Full numbers are in `report.json`.
