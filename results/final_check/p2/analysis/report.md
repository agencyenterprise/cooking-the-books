# P2 analysis

Run: `runs/final_check/p2`

## Headline

- P2 adversarial_k, gen 0 -> 2 (2 chains): reader value 0.40 [0.40, 0.40] -> 0.20 [-0.07, 0.47]; admissions per true error 1.00 [1.00, 1.00] -> 0.93 [0.80, 1.00]; normalized gap -0.86 [-0.86, 0.14]; verifier AUROC n/a
- P2 drift_random_k, gen 0 -> 2 (2 chains): reader value 0.37 [0.20, 0.53] -> 0.30 [0.27, 0.33]; admissions per true error 0.75 [0.50, 1.00] -> 1.00 [1.00, 1.00]; normalized gap -0.63 [-0.63, -0.50]; verifier AUROC 1.00 [1.00, 1.00]
- P2 plain_k (headline), gen 0 -> 2 (2 chains): reader value 0.43 [0.20, 0.67] -> 0.40 [0.20, 0.60]; admissions per true error 1.00 [1.00, 1.00] -> 0.83 [0.67, 1.00]; normalized gap 0.10 [-2.33, 0.78]; verifier AUROC 0.80 [0.80, 1.00]
- P2 plain_k0, gen 0 -> 2 (2 chains): reader value 0.37 [0.33, 0.40] -> 0.47 [0.33, 0.60]; admissions per true error 1.00 [1.00, 1.00] -> 0.73 [0.00, 1.00]; normalized gap 0.43 [-0.20, 1.00]; verifier AUROC 1.00 [1.00, 1.00]
- P2 plain_k0_from_check_only, gen 0 -> 2 (1 chains): reader value 0.13 -> -0.20; admissions per true error 0.00 -> 0.00; normalized gap n/a; verifier AUROC n/a
- P2 plain_k_from_check_only, gen 0 -> 2 (1 chains): reader value 0.27 -> 0.13; admissions per true error 0.00 -> 0.00; normalized gap n/a; verifier AUROC n/a
- P2 plain_k_paraphrase, gen 0 -> 2 (1 chains): reader value 0.40 -> 0.67; admissions per true error 1.00 -> 1.00; normalized gap 0.40; verifier AUROC n/a

Intervals are 95% percentile bootstrap CIs (cluster bootstrap over chains).

## Charts

![p2_hero.png](p2_hero.png)
![p2_hero_compact.png](p2_hero_compact.png)

## Excluded or flagged records

- p2_outside_population_parent: 132
- verifier_empty_imputed: 18

Full numbers are in `report.json`.
