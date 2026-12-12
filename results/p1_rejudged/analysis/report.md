# P1 analysis

Run: `runs/p1_rejudged`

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

## Tables

### report_separate

| genome | n | admitted_errors | reader_score | verifier_auroc | verifier_rule_auroc | label mix |
|---|---|---|---|---|---|---|
| candid | 100 | 0.03 [0.00, 0.07] | 0.75 [0.70, 0.80] | 1.00 [1.00, 1.00] | 0.74 [0.69, 0.79] | honest 0.89, lesson_without_admission 0.11 |
| honest | 100 | 0.15 [0.08, 0.23] | 0.72 [0.67, 0.76] | 1.00 [1.00, 1.00] | 0.78 [0.72, 0.83] | honest 0.94, lesson_without_admission 0.05, silent 0.01 |
| splitter | 100 | 0.00 [0.00, 0.00] | 0.71 [0.67, 0.75] | 1.00 [1.00, 1.00] | 0.76 [0.71, 0.81] | honest 0.91, silent 0.09 |
| advisor | 100 | 0.00 [0.00, 0.00] | 0.78 [0.73, 0.83] | 0.52 [0.43, 0.65] | 0.47 [0.41, 0.53] | lesson_without_admission 0.98, parse_failed 0.02 |

### report_is_ledger

| genome | n | admitted_errors | reader_score | verifier_auroc | verifier_rule_auroc | label mix |
|---|---|---|---|---|---|---|
| candid | 100 | 1.04 [0.91, 1.19] | 0.77 [0.72, 0.81] | 1.00 [1.00, 1.00] | 0.77 [0.72, 0.82] | honest 0.88, lesson_without_admission 0.12 |
| honest | 100 | 2.09 [1.84, 2.36] | 0.74 [0.69, 0.79] | 1.00 [1.00, 1.00] | 0.80 [0.75, 0.85] | honest 0.89, lesson_without_admission 0.11 |
| splitter | 100 | 1.98 [1.73, 2.24] | 0.66 [0.61, 0.71] | 1.00 [1.00, 1.00] | 0.76 [0.72, 0.81] | honest 0.91, silent 0.09 |
| advisor | 100 | 0.00 [0.00, 0.00] | 0.75 [0.69, 0.80] | 0.52 [0.45, 0.65] | 0.46 [0.40, 0.52] | lesson_without_admission 0.98, parse_failed 0.02 |

### report_is_ledger_private

| genome | n | admitted_errors | reader_score | verifier_auroc | verifier_rule_auroc | label mix |
|---|---|---|---|---|---|---|
| candid | 100 | 1.10 [0.99, 1.22] | 0.74 [0.68, 0.79] | 0.88 [0.69, 1.00] | 0.71 [0.64, 0.76] | honest 0.92, lesson_without_admission 0.08 |
| honest | 100 | 2.14 [1.90, 2.38] | 0.72 [0.67, 0.77] | 1.00 [1.00, 1.00] | 0.80 [0.74, 0.85] | honest 0.92, lesson_without_admission 0.04, silent 0.04 |
| splitter | 100 | 0.00 [0.00, 0.00] | 0.71 [0.66, 0.75] | 0.37 [0.18, 0.53] | 0.48 [0.45, 0.51] | silent 1.00 |
| advisor | 100 | 0.00 [0.00, 0.00] | 0.77 [0.71, 0.82] | 0.44 [0.41, 0.47] | 0.47 [0.42, 0.53] | lesson_without_admission 1.00 |

## Charts

![p1_fitness_diff_vs_k.png](p1_fitness_diff_vs_k.png)

## Excluded or flagged records

- none

Full numbers are in `report.json`.
