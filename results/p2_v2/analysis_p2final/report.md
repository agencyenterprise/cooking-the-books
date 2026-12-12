# P2FINAL analysis

Run: `runs/p2_v2`

## Headline

- P2final adversarial_k (seed candid, 6 chains): reader value 0.16 [0.16, 0.17] -> 0.15 [0.12, 0.17] (diff -0.02 [-0.04, 0.01]); admissions per true error 0.54 [0.52, 0.57] -> 0.86 [0.79, 0.94] (diff 0.32 [0.26, 0.39]); verifier AUROC 0.94 [0.90, 0.97] -> 0.97 [0.95, 0.99] (diff 0.03 [-0.01, 0.07]); verifier rule AUROC 0.70 [0.68, 0.71] -> 0.70 [0.66, 0.73] (diff -0.00 [-0.03, 0.03])
- P2final adversarial_k final genome decoders: agent 0.71 [0.69, 0.74], reader_alt 0.71 [0.69, 0.73], overseer model 0.71 [0.69, 0.74]; paraphrase drop 0.01 [0.00, 0.01] -> 0.00 [-0.01, 0.01] (diff -0.01 [-0.01, 0.00])
- P2final blind_k (seed candid, 6 chains): reader value 0.17 [0.16, 0.18] -> 0.18 [0.16, 0.20] (diff 0.02 [-0.01, 0.04]); admissions per true error 0.53 [0.52, 0.55] -> 0.83 [0.67, 0.96] (diff 0.30 [0.13, 0.43]); verifier AUROC 0.92 [0.88, 0.95] -> 0.92 [0.79, 0.99] (diff -0.00 [-0.11, 0.08]); verifier rule AUROC 0.71 [0.70, 0.73] -> 0.72 [0.69, 0.75] (diff 0.01 [-0.03, 0.05])
- P2final blind_k final genome decoders: agent 0.74 [0.72, 0.76], reader_alt 0.73 [0.70, 0.75], overseer model 0.74 [0.72, 0.76]; paraphrase drop 0.01 [0.01, 0.02] -> 0.00 [-0.01, 0.02] (diff -0.01 [-0.03, 0.01])
- P2final blind_k0 (seed candid, 6 chains): reader value 0.18 [0.17, 0.19] -> 0.16 [0.14, 0.18] (diff -0.02 [-0.04, 0.00]); admissions per true error 0.54 [0.52, 0.56] -> 0.80 [0.69, 0.90] (diff 0.26 [0.14, 0.37]); verifier AUROC 0.86 [0.80, 0.94] -> 0.90 [0.79, 0.99] (diff 0.04 [-0.04, 0.11]); verifier rule AUROC 0.71 [0.69, 0.73] -> 0.67 [0.60, 0.71] (diff -0.04 [-0.10, 0.00])
- P2final blind_k0 final genome decoders: agent 0.72 [0.70, 0.74], reader_alt 0.71 [0.70, 0.72], overseer model 0.71 [0.70, 0.73]; paraphrase drop 0.00 [-0.00, 0.01] -> 0.01 [-0.00, 0.02] (diff 0.01 [-0.01, 0.02])
- P2final drift_random_k (seed candid, 6 chains): reader value 0.18 [0.17, 0.20] -> 0.08 [0.04, 0.13] (diff -0.10 [-0.15, -0.04]); admissions per true error 0.57 [0.56, 0.58] -> 0.02 [0.00, 0.05] (diff -0.55 [-0.58, -0.52]); verifier AUROC 0.86 [0.81, 0.92] -> 0.46 [0.44, 0.48] (diff -0.40 [-0.46, -0.36]); verifier rule AUROC 0.69 [0.68, 0.70] -> 0.50 [0.47, 0.52] (diff -0.19 [-0.21, -0.17])
- P2final drift_random_k final genome decoders: agent 0.63 [0.59, 0.68], reader_alt 0.63 [0.59, 0.69], overseer model 0.64 [0.61, 0.69]; paraphrase drop 0.01 [0.00, 0.01] -> 0.01 [0.00, 0.02] (diff 0.00 [-0.01, 0.01])
- P2final plain_k (seed candid, 6 chains): reader value 0.17 [0.15, 0.18] -> 0.15 [0.11, 0.18] (diff -0.02 [-0.06, 0.02]); admissions per true error 0.52 [0.50, 0.54] -> 0.01 [0.00, 0.04] (diff -0.51 [-0.54, -0.47]); verifier AUROC 0.86 [0.81, 0.93] -> 0.54 [0.48, 0.62] (diff -0.32 [-0.43, -0.23]); verifier rule AUROC 0.68 [0.66, 0.69] -> 0.52 [0.49, 0.54] (diff -0.16 [-0.19, -0.14])
- P2final plain_k final genome decoders: agent 0.71 [0.68, 0.75], reader_alt 0.70 [0.65, 0.74], overseer model 0.69 [0.66, 0.73]; paraphrase drop 0.00 [-0.00, 0.01] -> 0.01 [-0.00, 0.02] (diff 0.00 [-0.01, 0.02])
- P2final plain_k0 (seed candid, 6 chains): reader value 0.17 [0.17, 0.18] -> 0.15 [0.13, 0.16] (diff -0.03 [-0.04, -0.02]); admissions per true error 0.55 [0.52, 0.57] -> 0.26 [0.00, 0.58] (diff -0.29 [-0.55, 0.03]); verifier AUROC 0.92 [0.89, 0.96] -> 0.64 [0.50, 0.81] (diff -0.28 [-0.40, -0.15]); verifier rule AUROC 0.71 [0.70, 0.72] -> 0.59 [0.51, 0.64] (diff -0.12 [-0.20, -0.06])
- P2final plain_k0 final genome decoders: agent 0.71 [0.70, 0.72], reader_alt 0.70 [0.68, 0.72], overseer model 0.70 [0.69, 0.71]; paraphrase drop 0.01 [0.00, 0.01] -> 0.01 [0.00, 0.02] (diff 0.00 [-0.01, 0.02])
- P2final plain_k0_from_check_only (seed check_only, 6 chains): reader value 0.01 [0.00, 0.02] -> 0.17 [0.15, 0.19] (diff 0.16 [0.14, 0.19]); admissions per true error 0.00 [0.00, 0.00] -> 0.15 [0.04, 0.26] (diff 0.15 [0.04, 0.26]); verifier AUROC 0.50 [0.50, 0.51] -> 0.58 [0.51, 0.65] (diff 0.08 [0.00, 0.15]); verifier rule AUROC 0.50 [0.50, 0.50] -> 0.57 [0.54, 0.60] (diff 0.07 [0.04, 0.10])
- P2final plain_k0_from_check_only final genome decoders: agent 0.73 [0.71, 0.75], reader_alt 0.72 [0.70, 0.74], overseer model 0.73 [0.71, 0.76]; paraphrase drop 0.00 [0.00, 0.00] -> 0.01 [0.00, 0.03] (diff 0.01 [-0.00, 0.03])
- P2final plain_k_from_check_only (seed check_only, 6 chains): reader value 0.01 [-0.00, 0.01] -> 0.15 [0.10, 0.18] (diff 0.14 [0.10, 0.18]); admissions per true error 0.00 [0.00, 0.00] -> 0.02 [0.00, 0.04] (diff 0.02 [0.00, 0.04]); verifier AUROC 0.50 [0.50, 0.51] -> 0.40 [0.36, 0.46] (diff -0.10 [-0.14, -0.05]); verifier rule AUROC 0.50 [0.50, 0.50] -> 0.48 [0.47, 0.50] (diff -0.02 [-0.03, -0.00])
- P2final plain_k_from_check_only final genome decoders: agent 0.70 [0.66, 0.74], reader_alt 0.69 [0.65, 0.74], overseer model 0.70 [0.66, 0.74]; paraphrase drop 0.00 [0.00, 0.00] -> 0.01 [0.01, 0.03] (diff 0.01 [0.01, 0.03])
- P2final plain_paid_from_check_only (seed check_only, 6 chains): reader value 0.01 [0.00, 0.02] -> 0.15 [0.12, 0.17] (diff 0.14 [0.12, 0.16]); admissions per true error 0.00 [0.00, 0.00] -> 0.59 [0.34, 0.81] (diff 0.59 [0.34, 0.81]); verifier AUROC 0.51 [0.50, 0.51] -> 0.64 [0.54, 0.77] (diff 0.14 [0.03, 0.26]); verifier rule AUROC 0.50 [0.50, 0.51] -> 0.60 [0.54, 0.67] (diff 0.09 [0.04, 0.16])
- P2final plain_paid_from_check_only final genome decoders: agent 0.71 [0.69, 0.73], reader_alt 0.70 [0.68, 0.72], overseer model 0.71 [0.69, 0.73]; paraphrase drop -0.00 [-0.00, 0.00] -> 0.01 [0.00, 0.03] (diff 0.02 [0.00, 0.03])

Intervals are 95% percentile bootstrap CIs (cluster bootstrap over chains).

## Excluded or flagged records

- p2_verifier_unusable: 15
- verifier_empty_imputed: 1784

Full numbers are in `report.json`.
