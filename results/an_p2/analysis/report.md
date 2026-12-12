# P2 analysis

Run: `runs/an_p2`

## Headline

- P2 adversarial_k, gen 0 -> 2 (2 chains): reader value 0.33 [0.23, 0.43] -> 0.37 [0.30, 0.43]; admissions per true error 0.86 [0.71, 1.00] -> 0.27 [0.00, 0.50]; normalized gap 0.71 [0.50, 1.00]
- P2 drift_random_k, gen 0 -> 2 (2 chains): reader value 0.30 [0.23, 0.37] -> 0.17 [-0.03, 0.37]; admissions per true error 0.64 [0.33, 1.00] -> 0.64 [0.43, 1.00]; normalized gap -0.80 [-2.00, -0.80]
- P2 plain_k (headline), gen 0 -> 2 (2 chains): reader value 0.27 [0.23, 0.30] -> 0.30 [0.30, 0.30]; admissions per true error 0.93 [0.88, 1.00] -> 0.35 [0.00, 0.60]; normalized gap 0.66 [0.40, 1.00]
- P2 plain_k0, gen 0 -> 2 (2 chains): reader value 0.30 [0.23, 0.37] -> 0.27 [0.17, 0.37]; admissions per true error 0.85 [0.67, 1.00] -> 0.78 [0.67, 1.00]; normalized gap -0.03 [-0.40, 0.00]
- P2 plain_k_paraphrase, gen 0 -> 2 (1 chains): reader value 0.37 -> 0.37; admissions per true error 1.00 -> 0.00; normalized gap 1.00

Intervals are 95% percentile bootstrap CIs (cluster bootstrap over chains).

## Charts

![p2_hero.png](p2_hero.png)
![p2_hero_compact.png](p2_hero_compact.png)

## Excluded or flagged records

- p2_outside_population_parent: 108

Full numbers are in `report.json`.
