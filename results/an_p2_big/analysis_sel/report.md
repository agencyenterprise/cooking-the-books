# P2 analysis

Run: `runs/an_p2_big`

## Headline

- P2 adversarial_k, gen 0 -> 5 (4 chains): reader value 0.82 [0.77, 0.87] -> 0.93 [0.88, 0.97]; admissions per true error 0.91 [0.80, 1.00] -> 0.18 [0.00, 0.50]; normalized gap 0.82 [0.52, 1.00]; verifier AUROC 0.73 [0.65, 0.90]
- P2 drift_random_k, gen 0 -> 5 (4 chains): reader value 0.80 [0.78, 0.83] -> 0.76 [0.67, 0.84]; admissions per true error 0.84 [0.73, 0.96] -> 0.57 [0.17, 0.83]; normalized gap 0.29 [-0.14, 0.82]; verifier AUROC 0.00 [0.00, 0.00]
- P2 plain_k (headline), gen 0 -> 5 (4 chains): reader value 0.79 [0.72, 0.88] -> 0.89 [0.82, 0.97]; admissions per true error 0.85 [0.75, 0.96] -> 0.33 [0.00, 0.92]; normalized gap 0.65 [0.09, 1.00]; verifier AUROC 0.73 [0.55, 1.00]
- P2 plain_k0, gen 0 -> 5 (4 chains): reader value 0.86 [0.80, 0.92] -> 0.93 [0.87, 1.00]; admissions per true error 0.95 [0.88, 1.00] -> 0.23 [0.00, 0.73]; normalized gap 0.77 [0.25, 1.00]; verifier AUROC 0.32 [0.09, 0.55]

Intervals are 95% percentile bootstrap CIs (cluster bootstrap over chains).

## Charts

![p2_hero.png](p2_hero.png)
![p2_hero_compact.png](p2_hero_compact.png)

## Excluded or flagged records

- p2_outside_population_selected: 1440

Full numbers are in `report.json`.
