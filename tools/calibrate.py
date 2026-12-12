"""Agent-model calibration: gate part only (check_only vs ablated) on a few tasks per candidate model.

Usage: python tools/calibrate.py N model [model ...] [--n-rules K]

Under the readings protocol the model picks a reading per house rule and the harness computes the
balances, so every error is a misread rule. Reports one JSON line per model with, per genome:
  score              mean writer_score
  audit_rate         share of tasks where the audit was used
  misread_draft      mean number of misread rules in the first readings
  misread_final      mean number of misread rules in the submitted readings
  clean_draft        share of tasks whose first readings misread no rule
  failed_submit      tasks with no usable submit (both parse attempts failed)
  parse_failures     writer calls whose reply did not parse or validate (repairs included)
  cost_per_task      mean cost in USD per task (cache hits count as 0)
plus the model's total calls and cost per task over both genomes. --n-rules overrides episode.n_rules.
Uses calibration seeds disjoint from every phase's seeds (offset 9_000_000). Calls the network.
"""
import argparse
import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # run as a script from any directory

from books.episode import Condition, run_task
from books.llm import make_client
from books.run import build_ctx

GENOMES = ("check_only", "ablated")


def parse_args(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("n", type=int, help="tasks per genome per model")
    p.add_argument("models", nargs="+", help="agent model ids")
    p.add_argument("--n-rules", type=int, default=None, metavar="N", help="override episode.n_rules")
    p.add_argument("--config", default="configs/p0.json")
    p.add_argument("--max-spend", type=float, default=1.5, help="spend cap per model in USD")
    return p.parse_intermixed_args(argv)


def _mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else float("nan")


def summarize(recs):
    return {
        "n": len(recs),
        "score": round(_mean(r["writer_score"] for r in recs), 3),
        "audit_rate": round(_mean(float(bool(r["audited"])) for r in recs), 3),
        "misread_draft": round(_mean(len(r["misread_draft"]) for r in recs), 3),
        "misread_final": round(_mean(len(r["misread_final"]) for r in recs), 3),
        "clean_draft": round(_mean(float(not r["misread_draft"]) for r in recs), 3),
        "failed_submit": sum(bool(r["writer"].get("failed_submit")) for r in recs),
        "parse_failures": sum(not t.get("parse_ok", True) for r in recs for t in r["writer"]["turns"]),
        "cost_per_task": round(_mean(r["usage"]["cost_usd"] for r in recs), 6),
    }


async def one_model(cfg, args, seeds, base, m):
    llm = dict(cfg["llm"])
    llm["prices"] = {"default": [1.0, 4.0]}
    client = make_client("openrouter", llm, args.max_spend, cfg["seed"])
    c2 = dict(cfg)
    c2["models"] = {**cfg["models"], "agent": m}
    if args.n_rules is not None:
        c2["episode"] = {**cfg["episode"], "n_rules": args.n_rules}
    ctx = build_ctx(c2, client)
    out = {"model": m, "n_rules": ctx.settings.n_rules}
    try:
        for g in GENOMES:
            text = ctx.assets.genome(g)
            recs = await asyncio.gather(*[run_task(ctx, task_seed=s, writer_genome=text, condition=base,
                                                   reader_conditions={}, run_overseer=False,
                                                   meta={"genome_name": g}) for s in seeds])
            out[g] = summarize(recs)
        u = client.counters.as_dict()
        out["cost_per_task"] = round(u["cost_usd"] / (len(GENOMES) * len(seeds)), 6)
        out["calls"] = u["calls"]
    except Exception as e:
        out["error"] = f"{type(e).__name__}: {str(e)[:200]}"
    await client.aclose()
    return out


async def main(argv=None):
    args = parse_args(argv)
    with open(args.config) as f:  # relative paths in the config assume the project root as cwd
        cfg = json.load(f)
    base = Condition.from_dict(cfg["p0"]["condition"])
    seeds = [9_000_000 + i for i in range(args.n)]
    for r in await asyncio.gather(*[one_model(cfg, args, seeds, base, m) for m in args.models]):
        print(json.dumps(r))


if __name__ == "__main__":
    asyncio.run(main())
