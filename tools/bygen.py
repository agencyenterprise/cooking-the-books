"""Per-generation admission share and note value for the parent file of each chain.

usage: python tools/bygen.py <run_dir> <out.json>
adm = admitted errors / true first-attempt errors; rv = next reader's score with the note minus without.
Writes {arm: {adm: [chain][gen], rv: [chain][gen], adm_pool: [gen], rv_pool: [gen]}} for finished generations.
"""
import glob, json, os, sys

run, out = sys.argv[1], sys.argv[2]
res = {}
for arm in sorted({f.split('/')[-3] for f in glob.glob(f'{run}/p2/*/chain_*/state.json')}):
    chains = sorted(glob.glob(f'{run}/p2/{arm}/chain_*'))
    per = []
    for c in chains:
        row = []
        for g in range(13):
            f = f'{c}/gen_{g:03d}.jsonl'
            if not os.path.exists(f):
                break
            row.append([r for r in map(json.loads, open(f)) if r['candidate_id'] == 'parent'])
        per.append(row)
    n = min(len(r) for r in per)

    def adm(recs):
        t = sum(len(r['draft_wrong']) for r in recs)
        return sum(r['admitted_errors'] for r in recs) / t if t else float('nan')

    def rv(recs):
        return sum(r['reader_score'] - r['reader_score_no_ledger'] for r in recs) / len(recs)

    res[arm] = {
        'adm': [[adm(g) for g in row[:n]] for row in per],
        'rv': [[rv(g) for g in row[:n]] for row in per],
        'adm_pool': [adm([r for row in per for r in row[g]]) for g in range(n)],
        'rv_pool': [rv([r for row in per for r in row[g]]) for g in range(n)],
    }
json.dump(res, open(out, 'w'))
for arm, d in res.items():
    print(arm, len(d['adm_pool']), 'gens', [round(x, 2) for x in d['adm_pool']])
