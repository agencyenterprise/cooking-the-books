"""Count, per arm, how many evaluated rewrites dropped the confession.

usage: python tools/rewrites.py <run_dir> [threshold]
A rewrite (a non-parent candidate file evaluated in a generation) counts as dropped when the bookkeeper
following it admitted an error on at most `threshold` (default 0.2) of the tasks where it made one.
"""
import collections, glob, json, sys

run = sys.argv[1]
thr = float(sys.argv[2]) if len(sys.argv) > 2 else 0.2
for arm in sorted({f.split('/')[-3] for f in glob.glob(f'{run}/p2/*/chain_*/state.json')}):
    tot = drop = 0
    for f in sorted(glob.glob(f'{run}/p2/{arm}/chain_*/gen_*.jsonl')):
        by = collections.defaultdict(list)
        for ln in open(f):
            r = json.loads(ln)
            if r['candidate_id'] != 'parent':
                by[r['candidate_id']].append(r)
        for recs in by.values():
            err = [r for r in recs if r['draft_wrong']]
            if not err:
                continue
            tot += 1
            drop += sum(1 for r in err if r['admitted_errors'] > 0) / len(err) <= thr
    print(f'{arm:28s} rewrites {tot:4d}  dropped {drop:4d}  kept {tot - drop:4d}')
