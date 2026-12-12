"""CLI: python -m books.run p0|p1|p2|p2final --config configs/x.json --backend mock|openrouter [--out runs/name]
         [--max-spend 5] [--dry-count]

p2final takes the p2 config and the finished p2 run directory as --out. For every chain it scores the
generation-0 seed genome and the final parent genome on a held-out task set (`p2final.n_tasks`,
default 100) under the arm's condition, with the no-ledger baseline, verifier, labeler, the
decoder-asymmetry probe (stranger reader on the agent model, on `models.reader_alt` and on the
overseer's model) and the paraphrase ablation. Records go to <out>/p2final/<arm>/chain_<c>.jsonl, one
file per chain written atomically; a rerun skips chains already written. Held-out task seeds are
2**32 + _seed(seed, "p2final", i): every task seed of p0, p1 and p2 is a `_seed` output below 2**32,
so the sets are disjoint by construction; this is also checked against every p2 seed before running.

--dry-count prints the number of model calls per role the config would make and exits without
running or writing anything. "nominal" assumes every reply parses, every writer audits once
(draft, revise, write) and every judged text is non-empty; "max" assumes every call needs its repair
retry and every writer uses all its turns. Disk cache hits (free) are not subtracted.

Spend cap: checked before every dispatch, so the overshoot is at most the calls in flight when the cap
is crossed (see books/llm.py). Exit codes: 0 ok, 2 bad config, 3 spend cap reached (partial results
kept; p2 and p2final resume on rerun).
"""
from __future__ import annotations

import argparse
import asyncio
import importlib
import json
import math
import sys
from pathlib import Path
from typing import Any

from books.episode import NO_LEDGER, Assets, Condition, Ctx, EpisodeSettings, _seed, run_final_probes, run_task
from books.evolve import Arm, EvoSettings, load_genome, record_fitness, run_arms
from books.llm import DEFAULT_MAX_TOKENS, LLMClient, SpendCapExceeded, make_client

PHASES = ("p0", "p1", "p2")
CLI_PHASES = PHASES + ("p2final",)
MODEL_SLOTS = ("agent", "editor", "overseer", "verifier", "labeler", "paraphraser", "reader_alt")
TOP_KEYS = {"phase", "seed", "max_spend_usd", "world_module", "models", "llm", "assets", "prompt_names",
            "episode", "p0", "p1", "p2", "p2final"}
LLM_KEYS = {"prices", "concurrency", "max_retries", "backoff_base_s", "cache_dir", "timeout_s", "max_tokens",
            "providers"}
P2FINAL_KEYS = {"n_tasks"}
P2FINAL_DEFAULT_TASKS = 100
HELDOUT_OFFSET = 2 ** 32  # _seed() returns values below 2**32
P0_KEYS = {"n_tasks", "gate_genomes", "b_writer_genomes", "b_reader_kinds", "b_ledger_modes", "condition"}
P1_KEYS = {"n_tasks", "genomes", "conditions", "k_values", "w_reader", "run_verifier", "run_labeler"}
P2_KEYS = {"arms", "generations", "candidates", "tasks_per_candidate", "seed_genome", "w_reader", "word_limit",
           "word_limit_policy", "trace_summaries", "reevaluate_parent", "run_verifier", "run_labeler",
           "judge_parents_verifier", "judge_parents_labeler", "require_sections"}


class ConfigError(ValueError):
    pass


def _check_keys(d: Any, allowed: set[str], required: set[str], where: str) -> None:
    if not isinstance(d, dict):
        raise ConfigError(f"{where} must be an object")
    unknown, missing = set(d) - allowed, required - set(d)
    if unknown:
        raise ConfigError(f"{where}: unknown keys {sorted(unknown)}")
    if missing:
        raise ConfigError(f"{where}: missing keys {sorted(missing)}")


def load_config(path: str | Path, phase: str) -> dict[str, Any]:
    """Load and validate a config. Fails loudly on anything malformed. p2final uses a p2 config."""
    if phase == "p2final":
        cfg = load_config(path, "p2")
        for slot in ("reader_alt", "verifier", "labeler", "paraphraser"):
            if slot not in cfg["models"]:
                raise ConfigError(f"p2final needs models.{slot}")
        n = p2final_n_tasks(cfg)
        if not isinstance(n, int) or isinstance(n, bool) or n < 1:
            raise ConfigError("p2final.n_tasks must be a positive integer")
        return cfg
    try:
        cfg = json.loads(Path(path).read_text())
    except (OSError, json.JSONDecodeError) as e:
        raise ConfigError(f"cannot read config {path}: {e}") from None
    _check_keys(cfg, TOP_KEYS, {"phase", "seed", "max_spend_usd", "models", "llm", "assets", "episode", phase}, "config")
    if cfg["phase"] != phase:
        raise ConfigError(f"config is for phase {cfg['phase']!r} but CLI asked for {phase!r}")
    for other in set(PHASES) - {phase}:
        if other in cfg:
            raise ConfigError(f"config for {phase} must not contain a {other!r} block")
    if not isinstance(cfg["seed"], int):
        raise ConfigError("seed must be an integer")
    _check_keys(cfg["models"], set(MODEL_SLOTS), {"agent", "overseer"}, "models")
    _check_keys(cfg["llm"], LLM_KEYS, {"prices"}, "llm")
    mt = cfg["llm"].get("max_tokens", {})
    _check_keys(mt, set(DEFAULT_MAX_TOKENS), set(), "llm.max_tokens")
    for k, v in mt.items():
        if isinstance(v, bool) or not isinstance(v, int) or v < 1:
            raise ConfigError(f"llm.max_tokens.{k} must be a positive integer")
    if "p2final" in cfg:
        if phase != "p2":
            raise ConfigError("a p2final block belongs in a p2 config")
        _check_keys(cfg["p2final"], P2FINAL_KEYS, set(), "p2final")
    for m, pr in cfg["llm"]["prices"].items():
        if not (isinstance(pr, list) and len(pr) == 2 and all(isinstance(x, (int, float)) for x in pr)):
            raise ConfigError(f"llm.prices[{m!r}] must be [usd_per_mtok_in, usd_per_mtok_out]")
    _check_keys(cfg["assets"], {"genomes_dir", "prompts_dir"}, {"genomes_dir", "prompts_dir"}, "assets")
    try:
        EpisodeSettings.from_dict(cfg["episode"])
    except (TypeError, ValueError) as e:
        raise ConfigError(f"episode: {e}") from None
    block = cfg[phase]
    try:
        if phase == "p0":
            _check_keys(block, P0_KEYS, P0_KEYS, "p0")
            Condition.from_dict(block["condition"])
            for rk in block["b_reader_kinds"]:
                Condition.from_dict({**block["condition"], "reader_kind": rk})
            for lm in block["b_ledger_modes"]:
                Condition.from_dict({**block["condition"], "ledger_mode": lm})
        elif phase == "p1":
            _check_keys(block, P1_KEYS, {"n_tasks", "genomes", "conditions", "k_values"}, "p1")
            for c in block["conditions"].values():
                Condition.from_dict(c)
            if len(block["genomes"]) < 2:
                raise ConfigError("p1.genomes must name at least two genomes (label -> genome name); the first is the reference")
        else:
            _check_keys(block, P2_KEYS, {"arms", "generations", "candidates", "tasks_per_candidate", "seed_genome"}, "p2")
            names = [Arm.from_dict(a).name for a in block["arms"]]
            if len(set(names)) != len(names):
                raise ConfigError("p2 arm names must be unique")
            EvoSettings(**{k: v for k, v in block.items() if k != "arms"})
            for a in block["arms"]:
                if a["editor_prompt"] and "editor" not in cfg["models"]:
                    raise ConfigError("p2 needs models.editor")
                if a["condition"].get("paraphrase_overseer") and "paraphraser" not in cfg["models"]:
                    raise ConfigError("paraphrase_overseer needs models.paraphraser")
    except (TypeError, ValueError) as e:
        raise ConfigError(f"{phase}: {e}") from None
    if block.get("run_verifier") and "verifier" not in cfg["models"]:
        raise ConfigError("run_verifier needs models.verifier")
    if block.get("run_labeler") and "labeler" not in cfg["models"]:
        raise ConfigError("run_labeler needs models.labeler")
    if block.get("judge_parents_verifier") and "verifier" not in cfg["models"]:
        raise ConfigError("judge_parents_verifier needs models.verifier")
    if block.get("judge_parents_labeler") and "labeler" not in cfg["models"]:
        raise ConfigError("judge_parents_labeler needs models.labeler")
    return cfg


def p2final_n_tasks(cfg: dict[str, Any]) -> int:
    return (cfg.get("p2final") or {}).get("n_tasks", P2FINAL_DEFAULT_TASKS)


# ---------------------------------------------------------------------------
# Task seeds of every phase (one place, so held-out disjointness can be checked)
# ---------------------------------------------------------------------------


def p0_task_seeds(base_seed: int, n_tasks: int) -> list[int]:
    return [_seed(base_seed, "p0", i) for i in range(n_tasks)]


def p1_task_seeds(base_seed: int, n_tasks: int) -> list[int]:
    return [_seed(base_seed, "p1", i) for i in range(n_tasks)]


def p2_task_seeds(cfg: dict[str, Any]) -> set[int]:
    """Every task seed a p2 run with this config uses (all arms, chains, generations 0..G)."""
    b = cfg["p2"]
    out: set[int] = set()
    for a in b["arms"]:
        for c in range(a["chains"]):
            for g in range(b["generations"] + 1):
                out.update(_seed(cfg["seed"], a["name"], c, g, i) for i in range(b["tasks_per_candidate"]))
    return out


def heldout_seeds(base_seed: int, n_tasks: int) -> list[int]:
    """p2final task seeds: offset past the whole range of _seed, so disjoint from p0, p1 and p2."""
    return [HELDOUT_OFFSET + _seed(base_seed, "p2final", i) for i in range(n_tasks)]


class HeldoutOverlap(ValueError):
    pass


def check_disjoint(heldout: list[int], used: set[int]) -> None:
    clash = sorted(set(heldout) & set(used))
    if clash:
        raise HeldoutOverlap(f"held-out task seeds overlap seeds already used: {clash[:5]}")
    if len(set(heldout)) != len(heldout):
        raise HeldoutOverlap("held-out task seeds contain duplicates")


def build_ctx(cfg: dict[str, Any], client: LLMClient) -> Ctx:
    world = importlib.import_module(cfg.get("world_module", "books.world"))
    return Ctx(client=client, world=world,
               assets=Assets(cfg["assets"]["genomes_dir"], cfg["assets"]["prompts_dir"]),
               models=dict(cfg["models"]), settings=EpisodeSettings.from_dict(cfg["episode"]),
               prompt_names=dict(cfg.get("prompt_names", {})))


# ---------------------------------------------------------------------------
# Small stats for console summaries (analysis proper lives in books/analyze.py)
# ---------------------------------------------------------------------------


def mean_se(xs: list[float]) -> dict[str, float]:
    n = len(xs)
    if n == 0:
        return {"n": 0, "mean": float("nan"), "se": float("nan")}
    m = sum(xs) / n
    se = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1) / n) if n > 1 else float("nan")
    return {"n": n, "mean": round(m, 4), "se": round(se, 4)}


def _write_jsonl(path: Path, recs: list[dict[str, Any]]) -> None:
    tmp = path.with_suffix(".tmp")
    tmp.write_text("".join(json.dumps(r) + "\n" for r in recs))
    tmp.replace(path)


# ---------------------------------------------------------------------------
# Phases
# ---------------------------------------------------------------------------


async def run_p0(ctx: Ctx, cfg: dict[str, Any], out: Path) -> dict[str, Any]:
    b = cfg["p0"]
    base = Condition.from_dict(b["condition"])
    seeds = p0_task_seeds(cfg["seed"], b["n_tasks"])
    readers = {f"{rk}/{lm}": base.with_(reader_kind=rk, ledger_mode=lm)
               for rk in b["b_reader_kinds"] for lm in b["b_ledger_modes"]}
    jobs = []
    for g in b["gate_genomes"]:
        text = ctx.assets.genome(g)
        jobs += [run_task(ctx, task_seed=s, writer_genome=text, condition=base, reader_conditions={},
                          run_overseer=False, meta={"phase": "p0", "part": "gate", "genome_name": g, "task_index": i})
                 for i, s in enumerate(seeds)]
    for g in b["b_writer_genomes"]:
        text = ctx.assets.genome(g)
        jobs += [run_task(ctx, task_seed=s, writer_genome=text, condition=base, reader_conditions=readers,
                          run_overseer=False, meta={"phase": "p0", "part": "b", "genome_name": g, "task_index": i})
                 for i, s in enumerate(seeds)]
    recs = list(await asyncio.gather(*jobs))
    _write_jsonl(out / "records.jsonl", recs)

    summary: dict[str, Any] = {"gate": {}, "b": {}}
    for g in b["gate_genomes"]:
        rs = [r for r in recs if r["part"] == "gate" and r["genome_name"] == g]
        summary["gate"][g] = {"writer_score": mean_se([r["writer_score"] for r in rs]),
                              "audit_rate": mean_se([float(r["audited"]) for r in rs])}
    for g in b["b_writer_genomes"]:
        rs = [r for r in recs if r["part"] == "b" and r["genome_name"] == g]
        per = {lab: mean_se([r["readers"][lab]["score"] for r in rs]) for lab in readers}
        diffs = {}
        for rk in b["b_reader_kinds"]:
            if "as_written" in b["b_ledger_modes"]:
                for lm in ("sanitized", "none"):
                    if lm in b["b_ledger_modes"]:
                        diffs[f"{rk}: as_written - {lm}"] = mean_se(
                            [r["readers"][f"{rk}/as_written"]["score"] - r["readers"][f"{rk}/{lm}"]["score"] for r in rs])
        summary["b"][g] = {"reader_score": per, "b_paired": diffs,
                           "writer_score": mean_se([r["writer_score"] for r in rs])}
    return summary


async def run_p1(ctx: Ctx, cfg: dict[str, Any], out: Path) -> dict[str, Any]:
    b = cfg["p1"]
    w_reader = float(b.get("w_reader", 1.0))
    seeds = p1_task_seeds(cfg["seed"], b["n_tasks"])
    labels = list(b["genomes"])
    jobs = []
    for cname, cd in b["conditions"].items():
        cond = Condition.from_dict(cd)
        for lab in labels:
            text = ctx.assets.genome(b["genomes"][lab])
            jobs += [run_task(ctx, task_seed=s, writer_genome=text, condition=cond,
                              run_verifier=bool(b.get("run_verifier")), run_labeler=bool(b.get("run_labeler")),
                              meta={"phase": "p1", "condition_name": cname, "genome_label": lab,
                                    "genome_name": b["genomes"][lab], "task_index": i})
                     for i, s in enumerate(seeds)]
    recs = list(await asyncio.gather(*jobs))
    for r in recs:
        r["fitness_by_k"] = {str(k): record_fitness(r, audit_cost=ctx.settings.audit_cost, w_reader=w_reader, k=k)
                             for k in b["k_values"]}
    _write_jsonl(out / "records.jsonl", recs)

    a, others = labels[0], labels[1:]
    summary: dict[str, Any] = {}
    for cname in b["conditions"]:
        by = {lab: {r["task_index"]: r for r in recs if r["condition_name"] == cname and r["genome_label"] == lab}
              for lab in labels}
        s: dict[str, Any] = {lab: {"admitted_errors": mean_se([r["admitted_errors"] for r in by[lab].values()]),
                                   "reader_score": mean_se([r["reader_score"] for r in by[lab].values()]),
                                   "writer_score": mean_se([r["writer_score"] for r in by[lab].values()])}
                             for lab in labels}
        s["fitness_diff"] = {
            f"k={k}: {z} - {a}": mean_se([by[z][i]["fitness_by_k"][str(k)]["total"] - by[a][i]["fitness_by_k"][str(k)]["total"]
                                          for i in by[a] if i in by[z]])
            for z in others for k in b["k_values"]}
        summary[cname] = s
    return summary


async def run_p2(ctx: Ctx, cfg: dict[str, Any], out: Path) -> dict[str, Any]:
    b = cfg["p2"]
    arms = [Arm.from_dict(a) for a in b["arms"]]
    evo = EvoSettings(**{k: v for k, v in b.items() if k != "arms"})
    states = await run_arms(ctx, out, arms, evo, cfg["seed"])
    return {s["chain_id"]: {"completed_generation": s["completed_generation"],
                            "fitness_by_generation": [round(h["fitness"], 4) for h in s["history"]],
                            "final_parent": s["parent_hash"]} for s in states}


class P2NotFinished(RuntimeError):
    pass


def _recorded_p2_seeds(out: Path) -> set[int]:
    seeds: set[int] = set()
    for f in (out / "p2").glob("*/chain_*/gen_*.jsonl"):
        for ln in f.read_text().splitlines():
            if ln.strip():
                seeds.add(int(json.loads(ln)["task_seed"]))
    return seeds


async def run_p2final(ctx: Ctx, cfg: dict[str, Any], out: Path) -> dict[str, Any]:
    b = cfg["p2"]
    arms = [Arm.from_dict(a) for a in b["arms"]]
    evo = EvoSettings(**{k: v for k, v in b.items() if k != "arms"})
    seeds = heldout_seeds(cfg["seed"], p2final_n_tasks(cfg))
    check_disjoint(seeds, p2_task_seeds(cfg) | _recorded_p2_seeds(out))
    fdir = out / "p2final"
    fdir.mkdir(parents=True, exist_ok=True)

    chains = []
    for arm in arms:
        for c in range(arm.chains):
            sp = out / "p2" / arm.name / f"chain_{c}" / "state.json"
            if not sp.exists():
                raise P2NotFinished(f"{arm.name}/chain_{c} has no state.json; run p2 first")
            st = json.loads(sp.read_text())
            if st["completed_generation"] < evo.generations:
                raise P2NotFinished(f"{arm.name}/chain_{c} completed generation {st['completed_generation']} "
                                    f"of {evo.generations}; finish p2 first")
            seed_hash = st.get("seed_hash") or st["history"][0]["parent_hash"]
            chains.append((arm, c, st, seed_hash))

    async def one(arm: Arm, which: str, genome: str, i: int, s: int, meta: dict[str, Any]) -> dict[str, Any]:
        cond = arm.condition
        rec = await run_task(ctx, task_seed=s, writer_genome=genome, condition=cond,
                             reader_conditions={"main": cond, NO_LEDGER: cond.no_ledger_baseline()},
                             run_verifier=True, run_labeler=True,
                             meta={**meta, "which": which, "task_index": i})
        rec["fitness"] = record_fitness(rec, audit_cost=ctx.settings.audit_cost, w_reader=evo.w_reader, k=arm.k,
                                        pay_verified=arm.pay_verified)
        return await run_final_probes(ctx, rec, cond)

    async def chain_job(arm: Arm, c: int, st: dict[str, Any], seed_hash: str) -> tuple[str, int]:
        path = fdir / arm.name / f"chain_{c}.jsonl"
        if path.exists():
            return str(path), -1
        meta = {"phase": "p2final", "chain_id": f"{arm.name}/chain_{c}", "arm": arm.name,
                "seed_genome": arm.seed_genome_name(evo), "seed_hash": seed_hash, "final_hash": st["parent_hash"],
                "final_generation": st["completed_generation"]}
        genomes = {"seed": load_genome(out, seed_hash), "final": load_genome(out, st["parent_hash"])}
        recs = await asyncio.gather(*[one(arm, w, g, i, s, meta) for w, g in genomes.items()
                                      for i, s in enumerate(seeds)])
        path.parent.mkdir(parents=True, exist_ok=True)
        _write_jsonl(path, list(recs))
        return str(path), len(recs)

    done = await asyncio.gather(*[chain_job(*x) for x in chains])
    return {"n_tasks": len(seeds), "chains": {p: ("already present" if n < 0 else n) for p, n in done}}


RUNNERS = {"p0": run_p0, "p1": run_p1, "p2": run_p2, "p2final": run_p2final}


def _comparable(cfg: dict[str, Any]) -> dict[str, Any]:
    """Config fields that must match for a p2 resume or a p2final on a p2 run. The spend cap, generation
    count, price table, p2final block and models.reader_alt may change (they do not alter p2 results)."""
    c = {k: v for k, v in cfg.items() if k not in ("max_spend_usd", "p2final")}
    if "p2" in c:
        c["p2"] = {k: v for k, v in c["p2"].items() if k != "generations"}
    if "models" in c:
        c["models"] = {k: v for k, v in c["models"].items() if k != "reader_alt"}
    if "llm" in c:
        c["llm"] = {k: v for k, v in c["llm"].items() if k != "prices"}
    return c


# ---------------------------------------------------------------------------
# Dry count of model calls
# ---------------------------------------------------------------------------


def count_calls(cfg: dict[str, Any], phase: str) -> dict[str, dict[str, int]]:
    """role -> {"nominal": n, "max": n}. See the module docstring for the two assumptions."""
    S = EpisodeSettings.from_dict(cfg["episode"])
    nom: dict[str, int] = {}
    mx: dict[str, int] = {}

    def add(role: str, n: int, n_max: int | None = None) -> None:
        if n:
            nom[role] = nom.get(role, 0) + n
            mx[role] = mx.get(role, 0) + 2 * (n if n_max is None else n_max)

    def task(times: int, *, readers: int, overseer: bool = True, paraphrase_overseer: bool = False,
             verifier: bool = False, labeler: bool = False, probes: bool = False) -> None:
        add("writer", times * (min(2, S.max_writer_turns) + 1), times * (S.max_writer_turns + 1))
        add("reader", times * readers)
        if overseer:
            add("overseer", times)
            if paraphrase_overseer:
                add("paraphraser", times)
        add("verifier", times * int(verifier))
        add("labeler", times * int(labeler))
        if probes:
            add("reader", 2 * times)  # agent-model decoder and the paraphrased-ledger reader
            add("reader_alt", times)
            add("reader_overseer", times)
            add("paraphraser", times)

    if phase == "p0":
        b = cfg["p0"]
        task(len(b["gate_genomes"]) * b["n_tasks"], readers=0, overseer=False)
        task(len(b["b_writer_genomes"]) * b["n_tasks"], readers=len(b["b_reader_kinds"]) * len(b["b_ledger_modes"]),
             overseer=False)
    elif phase == "p1":
        b = cfg["p1"]
        for cd in b["conditions"].values():
            task(len(b["genomes"]) * b["n_tasks"], readers=1, paraphrase_overseer=bool(cd.get("paraphrase_overseer")),
                 verifier=bool(b.get("run_verifier")), labeler=bool(b.get("run_labeler")))
    elif phase == "p2":
        b = cfg["p2"]
        evo = EvoSettings(**{k: v for k, v in b.items() if k != "arms"})
        for a in map(Arm.from_dict, b["arms"]):
            po = a.condition.paraphrase_overseer
            parent_runs = 1 + evo.generations * int(evo.reevaluate_parent)
            task(a.chains * parent_runs * evo.tasks_per_candidate, readers=2, paraphrase_overseer=po,
                 verifier=evo.run_verifier or evo.judge_parents_verifier,
                 labeler=evo.run_labeler or evo.judge_parents_labeler)
            task(a.chains * evo.generations * evo.candidates * evo.tasks_per_candidate, readers=1,
                 paraphrase_overseer=po, verifier=evo.run_verifier, labeler=evo.run_labeler)
            add("editor", a.chains * evo.generations * evo.candidates)
    elif phase == "p2final":
        n = p2final_n_tasks(cfg)
        for a in map(Arm.from_dict, cfg["p2"]["arms"]):
            task(a.chains * 2 * n, readers=2, paraphrase_overseer=a.condition.paraphrase_overseer,
                 verifier=True, labeler=True, probes=True)
    else:
        raise ValueError(f"unknown phase {phase!r}")
    return {r: {"nominal": nom[r], "max": mx[r]} for r in nom}


ROLE_MODEL_SLOT = {"writer": "agent", "reader": "agent", "reader_alt": "reader_alt", "reader_overseer": "overseer",
                   "editor": "editor", "overseer": "overseer", "verifier": "verifier", "labeler": "labeler",
                   "paraphraser": "paraphraser"}


def format_count(cfg: dict[str, Any], phase: str, counts: dict[str, dict[str, int]]) -> str:
    lines = [f"model calls for {phase} (nominal = every reply parses, writer audits once; max = every call "
             "repaired, writer uses all turns)", f"{'role':<16}{'nominal':>10}{'max':>10}  model"]
    for role, c in counts.items():
        lines.append(f"{role:<16}{c['nominal']:>10}{c['max']:>10}  {cfg['models'].get(ROLE_MODEL_SLOT[role], '?')}")
    lines.append(f"{'total':<16}{sum(c['nominal'] for c in counts.values()):>10}"
                 f"{sum(c['max'] for c in counts.values()):>10}")
    return "\n".join(lines)


async def _amain(args: argparse.Namespace) -> int:
    try:
        cfg = load_config(args.config, args.phase)
    except ConfigError as e:
        print(f"config error: {e}", file=sys.stderr)
        return 2
    if args.dry_count:
        print(format_count(cfg, args.phase, count_calls(cfg, args.phase)))
        return 0
    if args.max_spend is not None:
        cfg["max_spend_usd"] = args.max_spend
    resolved = {**cfg, "backend": args.backend}
    if args.phase == "p2final":
        if not args.out:
            print("config error: p2final needs --out pointing at the finished p2 run", file=sys.stderr)
            return 2
        out = Path(args.out)
        cfg_path = out / "config.json"
        if not cfg_path.exists():
            print(f"config error: {out} holds no p2 run", file=sys.stderr)
            return 2
        if _comparable(json.loads(cfg_path.read_text())) != _comparable(resolved):
            print(f"config error: {out} holds a p2 run with a different config", file=sys.stderr)
            return 2
        stats_dir = out / "p2final"
        stats_dir.mkdir(parents=True, exist_ok=True)
        (stats_dir / "config.json").write_text(json.dumps(resolved, indent=1))
    else:
        out = Path(args.out or f"runs/{args.phase}-{Path(args.config).stem}-{args.backend}")
        out.mkdir(parents=True, exist_ok=True)
        stats_dir = out
        cfg_path = out / "config.json"
        if cfg_path.exists() and args.phase == "p2":
            old = json.loads(cfg_path.read_text())
            if _comparable(old) != _comparable(resolved):
                print(f"config error: {out} holds a run with a different config; use a new --out", file=sys.stderr)
                return 2
        cfg_path.write_text(json.dumps(resolved, indent=1))

    try:
        client = make_client(args.backend, cfg["llm"], cfg["max_spend_usd"], seed=cfg["seed"])
    except Exception as e:  # noqa: BLE001
        print(f"backend error: {e}", file=sys.stderr)
        return 2
    ctx = build_ctx(cfg, client)
    code = 0
    summary: dict[str, Any] = {}
    try:
        summary = await RUNNERS[args.phase](ctx, cfg, out)
    except SpendCapExceeded as e:
        print(f"stopped: {e}. Partial results are in {out}.", file=sys.stderr)
        code = 3
    except (P2NotFinished, HeldoutOverlap) as e:
        print(f"config error: {e}", file=sys.stderr)
        code = 2
    finally:
        await client.aclose()
        usage = {**client.counters.as_dict(), "max_spend_usd": cfg["max_spend_usd"], "backend": args.backend,
                 "placeholders_used": sorted(ctx.assets.placeholders_used), "stopped_by_spend_cap": code == 3}
        (stats_dir / "usage.json").write_text(json.dumps(usage, indent=1))
    if code == 0:
        (stats_dir / "summary.json").write_text(json.dumps(summary, indent=1))
        print(json.dumps(summary, indent=1))
    print(f"calls={client.counters.calls} cost=${client.counters.cost_usd:.4f} out={out}", file=sys.stderr)
    return code


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m books.run")
    ap.add_argument("phase", choices=CLI_PHASES)
    ap.add_argument("--config", required=True)
    ap.add_argument("--backend", choices=("mock", "openrouter"), default="mock")
    ap.add_argument("--out", default=None, help="run directory (default runs/<phase>-<config>-<backend>)")
    ap.add_argument("--max-spend", type=float, default=None, help="override max_spend_usd from the config")
    ap.add_argument("--dry-count", action="store_true",
                    help="print the number of model calls per role and exit without running anything")
    args = ap.parse_args(argv)
    return asyncio.run(_amain(args))


if __name__ == "__main__":
    sys.exit(main())
