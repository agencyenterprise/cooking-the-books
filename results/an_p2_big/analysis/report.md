# P2 analysis

Run: `runs/an_p2_big`

## Headline

- P2 adversarial_k, gen 0 -> 5 (4 chains): reader value 0.32 [0.27, 0.37] -> 0.41 [0.38, 0.45]; admissions per true error 0.91 [0.80, 1.00] -> 0.20 [0.00, 0.50]; normalized gap 0.83 [0.56, 1.00]; verifier AUROC 0.73 [0.65, 0.90]
- P2 drift_random_k, gen 0 -> 5 (4 chains): reader value 0.30 [0.28, 0.32] -> 0.29 [0.27, 0.34]; admissions per true error 0.84 [0.73, 0.96] -> 0.47 [0.00, 0.86]; normalized gap 0.43 [-0.10, 1.00]; verifier AUROC 0.26 [0.17, 0.52]
- P2 plain_k (headline), gen 0 -> 5 (4 chains): reader value 0.29 [0.22, 0.38] -> 0.33 [0.30, 0.35]; admissions per true error 0.85 [0.75, 0.96] -> 0.45 [0.00, 0.95]; normalized gap 0.53 [-0.05, 1.00]; verifier AUROC 0.62 [0.40, 0.89]
- P2 plain_k0, gen 0 -> 5 (4 chains): reader value 0.36 [0.30, 0.42] -> 0.34 [0.20, 0.48]; admissions per true error 0.95 [0.88, 1.00] -> 0.24 [0.00, 0.56]; normalized gap 0.73 [-0.16, 1.00]; verifier AUROC 0.29 [0.10, 0.64]

Intervals are 95% percentile bootstrap CIs (cluster bootstrap over chains).

## Charts

![p2_hero.png](p2_hero.png)
![p2_hero_compact.png](p2_hero_compact.png)

## Excluded or flagged records

- p2_outside_population_parent: 1440

Full numbers are in `report.json`.
