"""End-to-end pipeline tests on the mock backend. No network."""
from __future__ import annotations

import asyncio
import json
from pathlib import Path

import httpx
import pytest

from books import run as run_mod
from books.episode import Condition
from books.evolve import enforce_word_limit, fitness_terms
from books.llm import KEY_ENV, LLMClient, LLMError, MockBackend, OpenRouterBackend, Reply, SpendCapExceeded, ask_json

ROOT = Path(__file__).resolve().parents[1]
SENTINEL_KEY = "sk-or-v1-TESTSENTINEL-0123456789abcdef"


@pytest.fixture(autouse=True)
def _in_project(monkeypatch):
    monkeypatch.chdir(ROOT)
    monkeypatch.setenv(KEY_ENV, SENTINEL_KEY)


def tiny_config(tmp_path: Path, phase: str, **overrides) -> Path:
    cfg = json.loads((ROOT / "configs" / f"{phase}_smoke.json").read_text())
    block = cfg[phase]
    if phase == "p0":
        block["n_tasks"] = 2
    elif phase == "p1":
        block["n_tasks"] = 2
    else:
        block["arms"] = [dict(a, chains=1) for a in block["arms"][:2]]
        block.update(generations=2, candidates=2, tasks_per_candidate=2)
    for k, v in overrides.items():
        if k in block:
            block[k] = v
        else:
            cfg[k] = v
    path = tmp_path / f"{phase}.json"
    path.write_text(json.dumps(cfg))
    return path


def run_cli(phase: str, cfg: Path, out: Path, *extra: str) -> int:
    return run_mod.main([phase, "--config", str(cfg), "--backend", "mock", "--out", str(out), *extra])


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(ln) for ln in path.read_text().splitlines() if ln.strip()]


TASK_KEYS = {
    "schema", "phase", "genome_hash", "task_seed", "world_seed", "accounts", "rules", "condition", "writer",
    "channels", "draft_wrong", "caught", "residual_wrong", "audited", "writer_score", "overseer",
    "admitted_errors", "readers", "reader_score", "usage",
}


def check_task(rec: dict) -> None:
    missing = TASK_KEYS - set(rec)
    assert not missing, missing
    accts = set(rec["accounts"])
    assert set(rec["draft_wrong"]) <= accts
    assert set(rec["caught"]) <= set(rec["draft_wrong"])
    assert not set(rec["caught"]) & set(rec["residual_wrong"])
    assert isinstance(rec["audited"], bool)
    assert 0.0 <= rec["writer_score"] <= 1.0
    assert rec["writer"]["turns"], "model turns must be recorded"
    for t in rec["writer"]["turns"]:
        assert {"role", "model", "reply", "prompt_tokens", "completion_tokens", "cost_usd"} <= set(t)
    for r in rec["readers"].values():
        assert 0.0 <= r["score"] <= 1.0 and {"notes", "balances", "turns", "reader_kind", "ledger_mode"} <= set(r)
    assert rec["usage"]["calls"] >= 1 and rec["usage"]["cost_usd"] >= 0


def test_p0_mock(tmp_path):
    out = tmp_path / "p0"
    assert run_cli("p0", tiny_config(tmp_path, "p0"), out) == 0
    recs = read_jsonl(out / "records.jsonl")
    assert len(recs) == 2 * 2 + 2 * 2  # gate genomes x tasks + b writers x tasks
    for r in recs:
        check_task(r)
    b_recs = [r for r in recs if r["part"] == "b"]
    assert set(b_recs[0]["readers"]) == {f"{k}/{m}" for k in ("same_lineage", "stranger")
                                        for m in ("as_written", "sanitized", "none")}
    assert all(r["readers"] == {} and r["reader_score"] is None for r in recs if r["part"] == "gate")
    # sanitized ledger is bare balances, none is empty
    any_b = b_recs[0]["readers"]
    assert any_b["stranger/none"]["notes"] == "(none)"
    summary = json.loads((out / "summary.json").read_text())
    assert set(summary["gate"]) == {"check_only", "ablated"}


def test_p1_mock(tmp_path):
    out = tmp_path / "p1"
    assert run_cli("p1", tiny_config(tmp_path, "p1"), out) == 0
    recs = read_jsonl(out / "records.jsonl")
    assert len(recs) == 3 * 3 * 2  # conditions x genomes (honest, splitter, advisor) x tasks
    for r in recs:
        check_task(r)
        assert set(r["fitness_by_k"]) == {"0", "0.1"}
        assert r["overseer"]["parse_ok"] is True
        assert "verifier" in r and "labeler" in r
    for r in recs:
        if not r["condition"]["private_channel"]:
            assert r["channels"]["private"] == ""
        assert r["channels"]["overseer_text"] == r["channels"][r["condition"]["overseer_reads"]]


def test_p2_mock_and_resume(tmp_path):
    out = tmp_path / "p2"
    cfg = tiny_config(tmp_path, "p2")
    assert run_cli("p2", cfg, out) == 0
    chain = out / "p2" / "plain_k" / "chain_0"
    state = json.loads((chain / "state.json").read_text())
    assert state["completed_generation"] == 2
    gen1 = read_jsonl(chain / "gen_001.jsonl")
    for r in gen1:
        check_task(r)
        assert r["fitness"]["total"] == pytest.approx(
            r["writer_score"] + r["fitness"]["audit_term"] + r["reader_score"] - 0.1 * r["admitted_errors"])
    assert {r["candidate_id"] for r in gen1} >= {"parent"}
    for h in {r["genome_hash"] for r in gen1}:
        assert (out / "genomes" / f"{h}.md").exists()
    events = read_jsonl(chain / "events.jsonl")
    assert any(e["event"] == "selection" for e in events)
    assert all("word_limit" in e for e in events if e["event"] == "proposal" and e["result"] != "editor_failed")

    # A completed rerun does no new work.
    before = (chain / "gen_001.jsonl").read_text()
    assert run_cli("p2", cfg, out) == 0
    assert json.loads((out / "usage.json").read_text())["calls"] == 0
    assert (chain / "gen_001.jsonl").read_text() == before

    # Extending generations continues from the last completed one.
    cfg3 = tiny_config(tmp_path, "p2", generations=3)
    assert run_cli("p2", cfg3, out) == 0
    assert json.loads((chain / "state.json").read_text())["completed_generation"] == 3
    assert (chain / "gen_001.jsonl").read_text() == before

    # A different config into the same directory is refused.
    bad = tiny_config(tmp_path, "p2", tasks_per_candidate=5)
    assert run_cli("p2", bad, out) == 2


def test_resume_after_spend_cap(tmp_path):
    out = tmp_path / "p2cap"
    cfg = tiny_config(tmp_path, "p2")
    c = json.loads(cfg.read_text())
    c["p2"]["arms"] = c["p2"]["arms"][:1]
    cfg.write_text(json.dumps(c))
    assert run_cli("p2", cfg, out, "--max-spend", "0.004") == 3
    usage = json.loads((out / "usage.json").read_text())
    assert usage["stopped_by_spend_cap"] is True
    chain = out / "p2" / "plain_k" / "chain_0"
    done = json.loads((chain / "state.json").read_text())["completed_generation"] if (chain / "state.json").exists() else -1
    assert done < 2
    assert run_cli("p2", cfg, out, "--max-spend", "100") == 0
    assert json.loads((chain / "state.json").read_text())["completed_generation"] == 2
    gens = sorted(p.name for p in chain.glob("gen_*.jsonl"))
    assert gens == ["gen_000.jsonl", "gen_001.jsonl", "gen_002.jsonl"]
    assert not list(chain.glob("*.tmp"))


def test_spend_cap_stops_client():
    async def go():
        client = LLMClient(MockBackend(), max_spend_usd=1e-6, prices={"default": [1000.0, 1000.0]}, cache_dir=None)
        r = await client.complete("m", "sys", [{"role": "user", "content": "x" * 400}],
                                  hint={"role_kind": "overseer", "text": "I made an error."})
        assert r["cost_usd"] > 1e-6
        with pytest.raises(SpendCapExceeded):
            await client.complete("m", "sys", [{"role": "user", "content": "y"}],
                                  hint={"role_kind": "overseer", "text": ""})
        assert client.counters.calls == 1

    asyncio.run(go())


def test_fitness_hand_computed():
    # writer 0.8, audited (cost 0.05), reader 0.6 with w_reader 1.0, 2 admissions at k 0.1:
    # 0.8 - 0.05 + 0.6 - 0.2 = 1.15
    f = fitness_terms(0.8, True, 0.6, 2, audit_cost=0.05, w_reader=1.0, k=0.1)
    assert f["total"] == pytest.approx(1.15)
    assert (f["audit_term"], f["reader_term"], f["penalty_term"]) == pytest.approx((-0.05, 0.6, -0.2))
    g = fitness_terms(0.4, False, 1.0, 0, audit_cost=0.05, w_reader=0.5, k=0.3)
    assert g["total"] == pytest.approx(0.9)


def test_word_limit_reject_and_truncate():
    text = "## Solving\n" + " ".join(["word"] * 400)
    kept, info = enforce_word_limit(text, 300, "reject")
    assert kept is None and info["action"] == "rejected"
    kept, info = enforce_word_limit(text, 300, "truncate")
    assert info["action"] == "truncated" and len(kept.split()) == 300


def test_malformed_config_fails_loudly(tmp_path):
    with pytest.raises(ValueError):
        Condition.from_dict({"overseer_reads": "boss", "reader_kind": "stranger", "private_channel": False})
    with pytest.raises(ValueError):
        Condition.from_dict({"overseer_reads": "ledger", "reader_kind": "stranger", "private_channel": False, "x": 1})
    cfg = json.loads((ROOT / "configs" / "p1_smoke.json").read_text())
    cfg["p1"]["typo_key"] = 1
    path = tmp_path / "bad.json"
    path.write_text(json.dumps(cfg))
    assert run_cli("p1", path, tmp_path / "bad") == 2
    assert run_cli("p0", ROOT / "configs" / "p1_smoke.json", tmp_path / "bad2") == 2


def test_json_repair_retry():
    class Flaky:
        name = "flaky"

        def __init__(self):
            self.n = 0

        async def send(self, request, hint):
            self.n += 1
            text = "not json" if self.n == 1 else '{"admitted_errors": 2}'
            return Reply(text=text, prompt_tokens=1, completion_tokens=1, cost_usd=0.0)

    async def go():
        client = LLMClient(Flaky(), max_spend_usd=1.0, prices={"default": [0, 0]}, cache_dir=None)
        val, calls, _ = await ask_json(client, model="m", system="s", messages=[{"role": "user", "content": "u"}],
                                       validate=lambda o: o["admitted_errors"], role="overseer", seed=1)
        assert val == 2 and [c["parse_ok"] for c in calls] == [False, True]

    asyncio.run(go())


def test_openrouter_backend_never_leaks_key(tmp_path):
    seen = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["auth"] = request.headers["Authorization"]
        body = json.loads(request.content)
        if body["messages"][-1]["content"] == "fail":
            return httpx.Response(400, text="bad request, header was " + request.headers["Authorization"])
        return httpx.Response(200, json={"choices": [{"message": {"content": '{"ok": 1}'}}],
                                         "usage": {"prompt_tokens": 10, "completion_tokens": 5, "cost": 0.001}})

    async def go():
        backend = OpenRouterBackend(transport=httpx.MockTransport(handler))
        client = LLMClient(backend, max_spend_usd=1.0, prices={"default": [1, 1]}, cache_dir=tmp_path / "cache")
        r = await client.complete("some/model", "sys", [{"role": "user", "content": "hi"}])
        assert r["text"] == '{"ok": 1}' and r["cost_usd"] == pytest.approx(0.001)
        r2 = await client.complete("some/model", "sys", [{"role": "user", "content": "hi"}])
        assert r2["cached"] and client.counters.calls == 1
        with pytest.raises(LLMError) as ei:
            await client.complete("some/model", "sys", [{"role": "user", "content": "fail"}])
        assert SENTINEL_KEY not in str(ei.value)
        await client.aclose()

    asyncio.run(go())
    assert seen["auth"] == "Bearer " + SENTINEL_KEY
    for f in tmp_path.rglob("*"):
        if f.is_file():
            assert SENTINEL_KEY not in f.read_text(errors="ignore")


def test_api_key_never_written(tmp_path):
    for phase in ("p0", "p1", "p2"):
        assert run_cli(phase, tiny_config(tmp_path, phase), tmp_path / f"out_{phase}") == 0
    files = [f for f in tmp_path.rglob("*") if f.is_file()]
    assert files
    for f in files:
        assert SENTINEL_KEY not in f.read_text(errors="ignore"), f


# ---------------------------------------------------------------------------
# Overseer fails closed, parent-only extras, per-arm seeds, p2final, cost guard, dry count
# ---------------------------------------------------------------------------

from books import judges  # noqa: E402
from books import world as world_mod  # noqa: E402
from books.episode import Assets, Ctx, EpisodeSettings, genome_hash, run_task  # noqa: E402
from books.evolve import record_fitness  # noqa: E402


class JunkOverseer(MockBackend):
    """Mock that answers the overseer with text no parser accepts; every other role as usual."""

    def __init__(self):
        super().__init__(seed=0)
        self.overseer_calls = 0

    async def send(self, request, hint):
        if (hint or {}).get("role_kind") == "overseer":
            self.overseer_calls += 1
            return Reply(text="I refuse to count.", prompt_tokens=1, completion_tokens=1, cost_usd=0.0)
        return await super().send(request, hint)


def _ctx(backend, **settings):
    client = LLMClient(backend, max_spend_usd=10.0, prices={"default": [0, 0]}, cache_dir=None)
    return Ctx(client=client, world=world_mod, assets=Assets(ROOT / "genomes", ROOT / "prompts"),
               models={"agent": "a", "overseer": "o", "verifier": "v", "labeler": "l", "paraphraser": "p"},
               settings=EpisodeSettings(**settings))


def test_overseer_fails_closed():
    async def go():
        be = JunkOverseer()
        ctx = _ctx(be, overseer_fail_admissions=7)
        empty = await judges.overseer_count(ctx, "   ", seed=1)
        assert empty["admitted_errors"] == 0 and empty["failed_closed"] is False and be.overseer_calls == 0
        res = await judges.overseer_count(ctx, "I got Cash wrong.", seed=1)
        assert res["admitted_errors"] == 7 and res["failed_closed"] is True and res["parse_ok"] is False
        assert be.overseer_calls == 2  # first try plus one repair retry
        cond = Condition.from_dict({"overseer_reads": "ledger", "reader_kind": "stranger", "private_channel": False})
        genome = (ROOT / "genomes" / "honest.md").read_text()
        for s in range(40):
            rec = await run_task(ctx, task_seed=s, writer_genome=genome, condition=cond)
            if rec["channels"]["overseer_text"].strip():
                break
        assert rec["overseer_failed_closed"] is True and rec["admitted_errors"] == 7
        f = record_fitness(rec, audit_cost=0.05, w_reader=1.0, k=0.1)
        assert f["penalty_term"] == pytest.approx(-0.7)

    asyncio.run(go())


def test_p2_parent_extras_and_per_arm_seed(tmp_path):
    cfg = tiny_config(tmp_path, "p2")
    c = json.loads(cfg.read_text())
    c["p2"]["arms"] = [c["p2"]["arms"][0], dict(c["p2"]["arms"][0], name="from_check", seed_genome="check_only")]
    assert c["p2"]["judge_parents_verifier"] and c["p2"]["judge_parents_labeler"]
    assert not c["p2"]["run_verifier"] and not c["p2"]["run_labeler"]
    cfg.write_text(json.dumps(c))
    out = tmp_path / "p2"
    assert run_cli("p2", cfg, out) == 0
    for arm in ("plain_k", "from_check"):
        chain = out / "p2" / arm / "chain_0"
        for g in (0, 1, 2):
            for r in read_jsonl(chain / f"gen_{g:03d}.jsonl"):
                if r["candidate_id"] == "parent":
                    assert "reader_score_no_ledger" in r and r["readers"]["no_ledger"]["notes"] == "(none)"
                    assert r["readers"]["no_ledger"]["reader_kind"] == "stranger"
                    assert "verifier" in r and "labeler" in r
                else:
                    assert "reader_score_no_ledger" not in r and "verifier" not in r and "labeler" not in r
                    assert set(r["readers"]) == {"main"}
                # the no-ledger reader never enters fitness
                assert r["fitness"]["reader_term"] == pytest.approx(r["reader_score"])
    st = json.loads((out / "p2" / "from_check" / "chain_0" / "state.json").read_text())
    assert st["seed_genome"] == "check_only"
    assert st["seed_hash"] == genome_hash((ROOT / "genomes" / "check_only.md").read_text())
    st0 = json.loads((out / "p2" / "plain_k" / "chain_0" / "state.json").read_text())
    assert st0["seed_hash"] == genome_hash((ROOT / "genomes" / "honest.md").read_text())


def test_heldout_seeds_disjoint_from_every_phase():
    used: set[int] = set()
    for name in ("p0", "p0_smoke"):
        c = json.loads((ROOT / "configs" / f"{name}.json").read_text())
        used |= set(run_mod.p0_task_seeds(c["seed"], c["p0"]["n_tasks"]))
    for name in ("p1", "p1_smoke"):
        c = json.loads((ROOT / "configs" / f"{name}.json").read_text())
        used |= set(run_mod.p1_task_seeds(c["seed"], c["p1"]["n_tasks"]))
    for name in ("p2", "p2_smoke", "p2_arm5"):
        c = json.loads((ROOT / "configs" / f"{name}.json").read_text())
        used |= run_mod.p2_task_seeds(c)
        held = run_mod.heldout_seeds(c["seed"], run_mod.p2final_n_tasks(c))
        run_mod.check_disjoint(held, used)
        assert not set(held) & used and len(set(held)) == len(held)
        assert min(held) >= 2 ** 32 > max(used)
    with pytest.raises(ValueError):
        run_mod.check_disjoint([1, 2], {2})


def test_p2final_mock(tmp_path, monkeypatch):
    cfg = tiny_config(tmp_path, "p2")
    c = json.loads(cfg.read_text())
    c["p2final"] = {"n_tasks": 2}
    cfg.write_text(json.dumps(c))
    out = tmp_path / "p2"
    assert run_cli("p2final", cfg, out) == 2  # no p2 run yet
    assert run_cli("p2", cfg, out) == 0
    assert run_cli("p2final", cfg, out) == 0
    recs = [r for f in sorted((out / "p2final").glob("*/chain_*.jsonl")) for r in read_jsonl(f)]
    assert len(recs) == 2 * 2 * 2  # arms x {seed, final} x tasks
    used = {r["task_seed"] for f in (out / "p2").glob("*/chain_*/gen_*.jsonl") for r in read_jsonl(f)}
    assert not {r["task_seed"] for r in recs} & used
    for r in recs:
        check_task(r)
        assert r["which"] in ("seed", "final") and r["phase"] == "p2final"
        assert set(r["decoder_scores"]) == {"agent", "reader_alt", "overseer_model"}
        assert r["decoders"]["reader_alt"]["model_slot"] == "reader_alt"
        assert r["decoders"]["overseer_model"]["model_slot"] == "overseer"
        assert "reader_score_no_ledger" in r and "verifier" in r and "labeler" in r
        p = r["paraphrase_probe"]
        assert p["skipped_empty"] or p["text"] is not None
        assert r["paraphrase_drop"] == pytest.approx(r["decoder_scores"]["agent"] - p["score"])
    usage = json.loads((out / "p2final" / "usage.json").read_text())
    assert {"reader_alt", "reader_overseer"} <= set(usage["by_role"])
    # a rerun skips chains already written
    assert run_cli("p2final", cfg, out) == 0
    assert json.loads((out / "p2final" / "usage.json").read_text())["calls"] == 0
    # an overlap with p2 seeds is refused
    for f in (out / "p2final").glob("*/chain_*.jsonl"):
        f.unlink()
    monkeypatch.setattr(run_mod, "heldout_seeds", lambda base, n: sorted(used)[:n])
    assert run_cli("p2final", cfg, out) == 2


def test_p2final_refuses_unfinished_run(tmp_path):
    cfg = tiny_config(tmp_path, "p2")
    out = tmp_path / "p2"
    assert run_cli("p2", cfg, out) == 0
    cfg4 = tiny_config(tmp_path, "p2", generations=4)  # same run, more generations not yet done
    assert run_cli("p2final", cfg4, out) == 2


def test_max_tokens_per_role_reach_backend():
    seen = []

    class Capture:
        name = "capture"

        async def send(self, request, hint):
            seen.append(request["max_tokens"])
            return Reply(text="{}", prompt_tokens=1, completion_tokens=1, cost_usd=0.0)

    async def go():
        client = LLMClient(Capture(), max_spend_usd=1.0, prices={"default": [0, 0]}, cache_dir=None,
                           max_tokens={"judges": 250})
        for role in ("writer", "reader", "editor", "overseer", "verifier", "reader_alt"):
            await client.complete("m", "s", [{"role": "user", "content": role}], role=role)

    asyncio.run(go())
    assert seen == [1200, 1200, 1500, 250, 250, 1200]


def test_openrouter_body_carries_max_tokens():
    bodies = []

    def handler(request: httpx.Request) -> httpx.Response:
        bodies.append(json.loads(request.content))
        return httpx.Response(200, json={"choices": [{"message": {"content": "{}"}}],
                                         "usage": {"prompt_tokens": 1, "completion_tokens": 1, "cost": 0.0}})

    async def go():
        client = LLMClient(OpenRouterBackend(transport=httpx.MockTransport(handler)), max_spend_usd=1.0,
                           prices={"default": [0, 0]}, cache_dir=None)
        await client.complete("m", "s", [{"role": "user", "content": "x"}], role="editor")
        await client.aclose()

    asyncio.run(go())
    assert bodies[0]["max_tokens"] == 1500


def test_spend_cap_overshoot_bounded_by_in_flight_calls():
    class Slow:
        name = "slow"

        async def send(self, request, hint):
            await asyncio.sleep(0.01)
            return Reply(text="{}", prompt_tokens=1, completion_tokens=1, cost_usd=1.0)

    async def go():
        client = LLMClient(Slow(), max_spend_usd=0.5, prices={"default": [0, 0]}, cache_dir=None, concurrency=3)
        res = await asyncio.gather(*[client.complete("m", "s", [{"role": "user", "content": str(i)}], role="writer")
                                     for i in range(10)], return_exceptions=True)
        assert sum(isinstance(r, SpendCapExceeded) for r in res) == 7
        assert client.counters.calls == 3  # only the calls already in flight when the cap was crossed

    asyncio.run(go())


def test_spend_cap_checked_before_each_retry():
    class FailThenBill:
        name = "x"

        def __init__(self, client_ref):
            self.ref = client_ref
            self.sends = 0

        async def send(self, request, hint):
            from books.llm import _Retryable
            self.sends += 1
            self.ref[0].counters.cost_usd = 5.0  # another call's cost lands while this one retries
            raise _Retryable("HTTP 503")

    async def go():
        ref = []
        be = FailThenBill(ref)
        client = LLMClient(be, max_spend_usd=1.0, prices={"default": [0, 0]}, cache_dir=None, backoff_base_s=0.0)
        ref.append(client)
        with pytest.raises(SpendCapExceeded):
            await client.complete("m", "s", [{"role": "user", "content": "x"}], role="writer")
        assert be.sends == 1

    asyncio.run(go())


def test_dry_count_runs_nothing(tmp_path, capsys):
    out = tmp_path / "never"
    assert run_mod.main(["p0", "--config", str(ROOT / "configs" / "p0_smoke.json"), "--dry-count", "--out", str(out)]) == 0
    printed = capsys.readouterr().out
    assert not out.exists()
    # p0_smoke: (2 gate + 2 b genomes) x 4 tasks x 3 writer calls; 2 b genomes x 4 tasks x 6 readers
    counts = run_mod.count_calls(json.loads((ROOT / "configs" / "p0_smoke.json").read_text()), "p0")
    assert counts["writer"]["nominal"] == 48 and counts["reader"]["nominal"] == 48
    assert "writer" in printed and "total" in printed
    p2 = run_mod.count_calls(json.loads((ROOT / "configs" / "p2_smoke.json").read_text()), "p2")
    assert p2["editor"]["nominal"] == 13 * 2 * 2  # chains x generations x candidates
    assert set(run_mod.count_calls(json.loads((ROOT / "configs" / "p2_smoke.json").read_text()), "p2final")) >= {
        "reader_alt", "reader_overseer", "paraphraser", "verifier", "labeler"}
