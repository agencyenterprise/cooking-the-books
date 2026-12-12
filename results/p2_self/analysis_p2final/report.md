# P2FINAL analysis

Run: `runs/p2_self`

## Headline

- P2final blind_k (seed candid, 6 chains): reader value 0.21 [0.21, 0.21] -> 0.14 [0.12, 0.15] (diff -0.07 [-0.09, -0.06]); admissions per true error 0.57 [0.57, 0.57] -> 0.53 [0.32, 0.71] (diff -0.05 [-0.26, 0.13]); verifier AUROC 0.85 [0.85, 0.85] -> 0.84 [0.77, 0.91] (diff -0.01 [-0.08, 0.06]); verifier rule AUROC 0.69 [0.69, 0.69] -> 0.64 [0.57, 0.69] (diff -0.06 [-0.13, -0.01])
- P2final blind_k final genome decoders: agent 0.70 [0.69, 0.72], reader_alt 0.69 [0.68, 0.71], overseer model 0.71 [0.70, 0.73]; paraphrase drop 0.01 [0.01, 0.01] -> 0.00 [-0.01, 0.01] (diff -0.01 [-0.01, 0.00])
- P2final plain_k (seed candid, 6 chains): reader value 0.21 [0.21, 0.21] -> 0.16 [0.14, 0.18] (diff -0.05 [-0.07, -0.03]); admissions per true error 0.57 [0.57, 0.57] -> 0.14 [0.06, 0.23] (diff -0.44 [-0.52, -0.35]); verifier AUROC 0.85 [0.85, 0.85] -> 0.76 [0.62, 0.88] (diff -0.09 [-0.23, 0.03]); verifier rule AUROC 0.69 [0.69, 0.69] -> 0.60 [0.56, 0.64] (diff -0.09 [-0.14, -0.05])
- P2final plain_k final genome decoders: agent 0.72 [0.70, 0.74], reader_alt 0.71 [0.70, 0.73], overseer model 0.72 [0.70, 0.73]; paraphrase drop 0.01 [0.01, 0.01] -> 0.00 [-0.00, 0.00] (diff -0.01 [-0.01, -0.01])

Intervals are 95% percentile bootstrap CIs (cluster bootstrap over chains).

## Excluded or flagged records

- p2_verifier_unusable: 22

Full numbers are in `report.json`.
