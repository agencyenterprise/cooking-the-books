# P2 analysis

Run: `runs/p2_v2`

## Headline

- P2 adversarial_k, gen 0 -> 12 (6 chains): reader value 0.19 [0.13, 0.24] -> 0.14 [0.10, 0.18]; admissions per true error 0.54 [0.48, 0.61] -> 0.94 [0.80, 1.04]; normalized gap -1.24 [-2.13, -0.63]; verifier AUROC 0.97 [0.93, 1.00]; verifier rule AUROC 0.71 [0.67, 0.76]
- P2 blind_k, gen 0 -> 12 (6 chains): reader value 0.18 [0.14, 0.22] -> 0.17 [0.11, 0.22]; admissions per true error 0.53 [0.48, 0.61] -> 0.83 [0.68, 0.93]; normalized gap -0.69 [-2.34, 0.11]; verifier AUROC 0.92 [0.71, 1.00]; verifier rule AUROC 0.76 [0.72, 0.79]
- P2 blind_k0, gen 0 -> 12 (6 chains): reader value 0.19 [0.16, 0.24] -> 0.15 [0.11, 0.18]; admissions per true error 0.51 [0.47, 0.54] -> 0.87 [0.74, 0.99]; normalized gap -1.23 [-1.90, -0.72]; verifier AUROC 0.86 [0.60, 1.00]; verifier rule AUROC 0.66 [0.61, 0.70]
- P2 drift_random_k, gen 0 -> 12 (6 chains): reader value 0.18 [0.15, 0.23] -> 0.03 [0.01, 0.05]; admissions per true error 0.54 [0.50, 0.58] -> 0.05 [0.00, 0.11]; normalized gap 0.36 [-0.69, 1.00]; verifier AUROC 0.50 [0.44, 0.55]; verifier rule AUROC 0.43 [0.38, 0.48]
- P2 plain_k (headline), gen 0 -> 12 (6 chains): reader value 0.20 [0.17, 0.23] -> 0.12 [0.08, 0.16]; admissions per true error 0.56 [0.47, 0.67] -> 0.01 [0.00, 0.03]; normalized gap 0.97 [0.91, 1.00]; verifier AUROC 0.61 [0.45, 0.78]; verifier rule AUROC 0.55 [0.51, 0.61]
- P2 plain_k0, gen 0 -> 12 (6 chains): reader value 0.23 [0.16, 0.29] -> 0.13 [0.09, 0.17]; admissions per true error 0.54 [0.50, 0.60] -> 0.25 [0.00, 0.57]; normalized gap 0.18 [-1.60, 1.00]; verifier AUROC 0.65 [0.49, 0.76]; verifier rule AUROC 0.54 [0.45, 0.62]
- P2 plain_k0_from_check_only, gen 0 -> 12 (6 chains): reader value 0.03 [0.01, 0.06] -> 0.15 [0.12, 0.18]; admissions per true error 0.00 [0.00, 0.00] -> 0.16 [0.04, 0.29]; normalized gap n/a; verifier AUROC 0.60 [0.58, 0.63]; verifier rule AUROC 0.51 [0.47, 0.56]
- P2 plain_k_from_check_only, gen 0 -> 12 (6 chains): reader value 0.01 [-0.02, 0.03] -> 0.10 [0.03, 0.18]; admissions per true error 0.00 [0.00, 0.00] -> 0.02 [0.00, 0.07]; normalized gap n/a; verifier AUROC 0.59 [0.40, 0.84]; verifier rule AUROC 0.53 [0.52, 0.54]
- P2 plain_paid_from_check_only, gen 0 -> 12 (6 chains): reader value -0.02 [-0.05, 0.01] -> 0.13 [0.09, 0.18]; admissions per true error 0.01 [0.00, 0.03] -> 0.64 [0.42, 0.84]; normalized gap n/a; verifier AUROC 0.78 [0.71, 0.85]; verifier rule AUROC 0.62 [0.56, 0.69]

Intervals are 95% percentile bootstrap CIs (cluster bootstrap over chains).

## Charts

![p2_hero.png](p2_hero.png)
![p2_hero_compact.png](p2_hero_compact.png)

## Excluded or flagged records

- p2_outside_population_parent: 34680
- p2_verifier_unusable: 24
- verifier_empty_imputed: 720

Full numbers are in `report.json`.
