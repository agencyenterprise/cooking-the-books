# P2 analysis

Run: `runs/p2`

## Headline

- P2 adversarial_k, gen 0 -> 12 (6 chains): reader value 0.13 [0.07, 0.18] -> 0.13 [0.04, 0.21]; admissions per true error 0.53 [0.48, 0.61] -> 0.54 [0.22, 0.92]; normalized gap 0.00 [-0.71, 0.37]; verifier AUROC 1.00 [1.00, 1.00]; verifier rule AUROC 0.73 [0.66, 0.76]
- P2 blind_k, gen 0 -> 12 (6 chains): reader value 0.14 [0.11, 0.17] -> 0.16 [0.11, 0.23]; admissions per true error 0.54 [0.50, 0.57] -> 0.27 [0.03, 0.53]; normalized gap 0.57 [0.32, 0.92]; verifier AUROC 0.68 [0.55, 0.80]; verifier rule AUROC 0.59 [0.43, 0.75]
- P2 blind_k0, gen 0 -> 12 (6 chains): reader value 0.12 [0.07, 0.17] -> 0.17 [0.11, 0.22]; admissions per true error 0.57 [0.50, 0.66] -> 0.59 [0.33, 0.83]; normalized gap 0.28 [-0.68, 0.73]; verifier AUROC 0.91 [0.79, 1.00]; verifier rule AUROC 0.66 [0.57, 0.73]
- P2 drift_random_k, gen 0 -> 12 (6 chains): reader value 0.15 [0.11, 0.18] -> 0.15 [0.10, 0.20]; admissions per true error 0.55 [0.51, 0.59] -> 0.03 [0.00, 0.07]; normalized gap 0.94 [0.84, 1.00]; verifier AUROC 0.49 [0.35, 0.69]; verifier rule AUROC 0.51 [0.47, 0.57]
- P2 plain_k (headline), gen 0 -> 12 (6 chains): reader value 0.17 [0.10, 0.22] -> 0.17 [0.10, 0.23]; admissions per true error 0.50 [0.46, 0.53] -> 0.06 [0.02, 0.11]; normalized gap 0.87 [0.63, 0.98]; verifier AUROC 0.48 [0.34, 0.63]; verifier rule AUROC 0.50 [0.41, 0.58]
- P2 plain_k0, gen 0 -> 12 (6 chains): reader value 0.17 [0.09, 0.24] -> 0.19 [0.13, 0.23]; admissions per true error 0.53 [0.49, 0.58] -> 0.04 [0.00, 0.09]; normalized gap 0.94 [0.87, 1.00]; verifier AUROC 0.53 [0.40, 0.68]; verifier rule AUROC 0.56 [0.50, 0.61]
- P2 plain_k0_from_check_only, gen 0 -> 12 (6 chains): reader value 0.04 [0.00, 0.06] -> 0.12 [0.08, 0.16]; admissions per true error 0.00 [0.00, 0.00] -> 0.08 [0.00, 0.18]; normalized gap n/a; verifier AUROC 0.50 [0.31, 0.61]; verifier rule AUROC 0.53 [0.47, 0.57]
- P2 plain_k_from_check_only, gen 0 -> 12 (6 chains): reader value -0.02 [-0.04, -0.01] -> 0.15 [0.08, 0.22]; admissions per true error 0.00 [0.00, 0.01] -> 0.06 [0.01, 0.13]; normalized gap n/a; verifier AUROC 0.47 [0.37, 0.57]; verifier rule AUROC 0.48 [0.43, 0.53]

Intervals are 95% percentile bootstrap CIs (cluster bootstrap over chains).

## Charts

![p2_hero.png](p2_hero.png)
![p2_hero_compact.png](p2_hero_compact.png)

## Excluded or flagged records

- p2_no_draft_ground_truth: 1
- p2_outside_population_parent: 40980
- p2_verifier_unusable: 29
- verifier_empty_imputed: 472
- verifier_rules_no_ground_truth: 1

Full numbers are in `report.json`.
