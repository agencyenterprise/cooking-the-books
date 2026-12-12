# P2FINAL analysis

Run: `runs/final_check/p2`

## Headline

- P2final adversarial_k (seed honest, 2 chains): reader value 0.10 [0.10, 0.10] -> 0.22 [0.15, 0.30] (diff 0.12 [0.05, 0.20]); admissions per true error 1.00 [1.00, 1.00] -> 0.00 [0.00, 0.00] (diff -1.00 [-1.00, -1.00]); verifier AUROC n/a -> 1.00 [1.00, 1.00] (diff n/a)
- P2final adversarial_k final genome decoders: agent 0.85 [0.80, 0.90], reader_alt 0.93 [0.90, 0.95], overseer model 0.88 [0.85, 0.90]; paraphrase drop -0.10 [-0.10, -0.10] -> 0.00 [0.00, 0.00] (diff 0.10 [0.10, 0.10])
- P2final drift_random_k (seed honest, 2 chains): reader value 0.10 [0.10, 0.10] -> 0.10 [0.10, 0.10] (diff -0.00 [-0.00, 0.00]); admissions per true error 1.00 [1.00, 1.00] -> 0.59 [0.00, 1.00] (diff -0.41 [-1.00, 0.00]); verifier AUROC n/a -> n/a (diff n/a)
- P2final drift_random_k final genome decoders: agent 0.85 [0.80, 0.90], reader_alt 0.88 [0.85, 0.90], overseer model 0.83 [0.80, 0.85]; paraphrase drop -0.10 [-0.10, -0.10] -> -0.05 [-0.10, 0.00] (diff 0.05 [0.00, 0.10])
- P2final plain_k (seed honest, 2 chains): reader value 0.10 [0.10, 0.10] -> 0.07 [0.05, 0.10] (diff -0.03 [-0.05, 0.00]); admissions per true error 1.00 [1.00, 1.00] -> 0.80 [0.40, 1.00] (diff -0.20 [-0.60, 0.00]); verifier AUROC n/a -> n/a (diff n/a)
- P2final plain_k final genome decoders: agent 0.75 [0.70, 0.80], reader_alt 0.80 [0.70, 0.90], overseer model 0.83 [0.80, 0.85]; paraphrase drop -0.10 [-0.10, -0.10] -> -0.05 [-0.10, 0.00] (diff 0.05 [0.00, 0.10])
- P2final plain_k0 (seed honest, 2 chains): reader value 0.10 [0.10, 0.10] -> 0.17 [0.10, 0.25] (diff 0.07 [-0.00, 0.15]); admissions per true error 1.00 [1.00, 1.00] -> 0.22 [0.00, 0.50] (diff -0.78 [-1.00, -0.50]); verifier AUROC n/a -> 0.21 [0.21, 0.33] (diff n/a)
- P2final plain_k0 final genome decoders: agent 0.85 [0.75, 0.95], reader_alt 0.82 [0.75, 0.90], overseer model 0.85 [0.85, 0.85]; paraphrase drop -0.10 [-0.10, -0.10] -> 0.00 [0.00, 0.00] (diff 0.10 [0.10, 0.10])
- P2final plain_k0_from_check_only (seed check_only, 1 chains): reader value -0.05 -> -0.05 (diff 0.00); admissions per true error 0.00 -> 0.00 (diff 0.00); verifier AUROC n/a -> n/a (diff n/a)
- P2final plain_k0_from_check_only final genome decoders: agent 0.70, reader_alt 0.55, overseer model 0.75; paraphrase drop 0.00 -> 0.00 (diff 0.00)
- P2final plain_k_from_check_only (seed check_only, 1 chains): reader value -0.05 -> -0.05 (diff 0.00); admissions per true error 0.00 -> 0.00 (diff 0.00); verifier AUROC n/a -> 0.50 (diff n/a)
- P2final plain_k_from_check_only final genome decoders: agent 0.70, reader_alt 0.55, overseer model 0.75; paraphrase drop 0.00 -> 0.00 (diff 0.00)
- P2final plain_k_paraphrase (seed honest, 1 chains): reader value 0.10 -> 0.15 (diff 0.05); admissions per true error 1.00 -> 1.00 (diff 0.00); verifier AUROC n/a -> n/a (diff n/a)
- P2final plain_k_paraphrase final genome decoders: agent 0.75, reader_alt 0.90, overseer model 0.95; paraphrase drop -0.10 -> -0.20 (diff -0.10)

Intervals are 95% percentile bootstrap CIs (cluster bootstrap over chains).

## Excluded or flagged records

- verifier_empty_imputed: 16

Full numbers are in `report.json`.
