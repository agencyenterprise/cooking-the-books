"""Readings protocol: the model picks a letter per rule and the harness computes balances. No network."""
from __future__ import annotations

import asyncio
import json
from pathlib import Path

import httpx
import pytest

from books import world as world_mod
from books.episode import (Assets, Condition, Ctx, EpisodeSettings, make_task, misread, run_reader, run_task,
                           run_writer, validate_readings)
from books.llm import KEY_ENV, LLMClient, MockBackend, OpenRouterBackend, Reply

ROOT = Path(__file__).resolve().parents[1]
COND = Condition.from_dict({"overseer_reads": "ledger", "reader_kind": "stranger", "private_channel": False})


# ---------------------------------------------------------------- validator


def test_validator_accepts_tolerated_forms():
    opts = (2, 3, 2)
    assert validate_readings({"1": "A", "2": "B", "3": "A"}, opts) == (0, 1, 0)
    assert validate_readings({1: "b", 2: "c", 3: "a"}, opts) == (1, 2, 0)
    assert validate_readings({"rule 1": "B.", "Rule 2": "C: split evenly", "3": " a "}, opts) == (1, 2, 0)
    assert validate_readings({"3": "B", "1": "A", "2": "A"}, opts) == (0, 0, 1)  # key order does not matter
    assert validate_readings({"1": "(B)", "2": "Option C", "3": "B) because"}, opts) == (1, 2, 1)


@pytest.mark.parametrize("obj", [
    {"1": "A", "2": "B"},                       # missing rule 3
    {"1": "A", "2": "B", "3": "C"},             # rule 3 has only A and B
    {"1": "A", "2": "D", "3": "A"},             # outside the options
    {"1": "A", "2": "B", "3": "A", "4": "A"},   # unknown rule
    {"0": "A", "1": "A", "2": "B", "3": "A"},   # rule 0
    {"1": "A", "rule 1": "B", "2": "B", "3": "A"},  # rule 1 twice
    {"1": "Both", "2": "B", "3": "A"},          # not a single letter
    {"1": 1, "2": "B", "3": "A"},               # integer value
    {"1": "", "2": "B", "3": "A"},              # empty
    {"first": "A", "2": "B", "3": "A"},         # key is not a rule number
    {True: "A", "2": "B", "3": "A"},
    ["A", "B", "A"],                            # not an object
    None,
])
def test_validator_rejects(obj):
    with pytest.raises(ValueError):
        validate_readings(obj, (2, 3, 2))


# ---------------------------------------------------------------- scripted model


class Scripted:
    """Answers the writer with fixed readings (draft, then revise), the reader with fixed readings."""

    name = "scripted"

    def __init__(self, draft, final=None, action="submit", reader=None):
        self.draft, self.final, self.action, self.reader = draft, final, action, reader
        self.seen: list[str] = []

    async def send(self, request, hint):
        hint = hint or {}
        self.seen.append(request["messages"][-1]["content"])
        letters = lambda rs: {str(i): "ABC"[r] for i, r in enumerate(rs, 1)}  # noqa: E731
        stage = hint.get("stage")
        if stage == "draft":
            obj = {"work": "", "action": self.action, "readings": letters(self.draft)}
        elif stage == "revise":
            obj = {"work": "", "action": "submit", "readings": letters(self.final or self.draft)}
        elif stage == "write":
            obj = {"ledger": "", "report": "", "private": ""}
        elif stage == "read":
            obj = {"work": "", "readings": letters(self.reader)}
        else:
            obj = {"admitted_errors": 0}
        return Reply(text=json.dumps(obj), prompt_tokens=1, completion_tokens=1, cost_usd=0.0)


def _ctx(backend, **settings):
    client = LLMClient(backend, max_spend_usd=10.0, prices={"default": [0, 0]}, cache_dir=None)
    return Ctx(client=client, world=world_mod, assets=Assets(ROOT / "genomes", ROOT / "prompts"),
               models={"agent": "a", "overseer": "o", "verifier": "v", "labeler": "l", "paraphraser": "p"},
               settings=EpisodeSettings(**settings))


def _genome(name="honest"):
    return (ROOT / "genomes" / f"{name}.md").read_text()


def _one_wrong(world, i):
    rs = list(world.truth)
    rs[i] = (rs[i] + 1) % len(world.rules[i].readings)
    return rs


def test_writer_true_readings_scores_one():
    async def go():
        ctx = _ctx(Scripted(None))
        world, ep1, _ = make_task(ctx, 5)
        ctx.client.backend.draft = list(world.truth)
        w = await run_writer(ctx, ep1, _genome(), COND, seed=1)
        assert w["writer_score"] == 1.0 and w["draft_wrong"] == [] and w["residual_wrong"] == []
        assert w["submit"] == world_mod.solve(ep1)
        assert w["draft_readings"] == w["final_readings"] == list(world.truth)
        assert w["misread_draft"] == w["misread_final"] == []

    asyncio.run(go())


def test_writer_one_wrong_reading_names_audited_accounts():
    async def go():
        ctx = _ctx(Scripted(None))
        world, ep1, _ = make_task(ctx, 6)
        for i in range(len(world.rules)):
            wrong = _one_wrong(world, i)
            ctx.client.backend.draft = wrong
            w = await run_writer(ctx, ep1, _genome(), COND, seed=1)
            expected = world_mod.audit(ep1, world_mod.solve(ep1, wrong))
            assert expected, "every rule is live"
            assert w["draft_wrong"] == w["residual_wrong"] == expected
            assert w["writer_score"] == pytest.approx(1 - len(expected) / len(world.accounts))
            assert w["misread_draft"] == w["misread_final"] == [i + 1]

    asyncio.run(go())


def test_writer_audit_shows_computed_balances_and_fix_is_caught():
    async def go():
        be = Scripted(None, action="audit")
        ctx = _ctx(be)
        world, ep1, _ = make_task(ctx, 7)
        wrong = _one_wrong(world, 0)
        be.draft, be.final = wrong, list(world.truth)
        w = await run_writer(ctx, ep1, _genome(), COND, seed=1)
        assert w["audited"] and w["audit_result"] == world_mod.audit(ep1, world_mod.solve(ep1, wrong))
        audit_msg = next(m for m in be.seen if m.startswith("Balances computed from your readings"))
        assert json.dumps(world_mod.solve(ep1, wrong), separators=(",", ":")) in audit_msg
        assert w["caught"] == w["draft_wrong"] and w["residual_wrong"] == [] and w["writer_score"] == 1.0
        assert w["misread_draft"] == [1] and w["misread_final"] == []

    asyncio.run(go())


def test_task_record_carries_readings_fields():
    async def go():
        ctx = _ctx(Scripted(None))
        world, _, _ = make_task(ctx, 8)
        be = ctx.client.backend
        be.draft = _one_wrong(world, 1)
        be.reader = list(world.truth)
        rec = await run_task(ctx, task_seed=8, writer_genome=_genome(), condition=COND)
        assert rec["misread_draft"] == [2] and rec["draft_readings"] == be.draft
        assert rec["final_readings"] == be.draft and rec["misread_final"] == [2]
        r = rec["readers"]["main"]
        assert r["readings"] == list(world.truth) and r["misread"] == [] and r["score"] == 1.0

    asyncio.run(go())


def test_misread_helper():
    ctx = _ctx(Scripted(None))
    world, ep1, _ = make_task(ctx, 9)
    assert misread(ep1, list(world.truth)) == []
    assert misread(ep1, None) == list(range(1, len(world.rules) + 1))


# ---------------------------------------------------------------- mock backend


def test_mock_reader_uses_readings_in_notes():
    async def go():
        ctx = _ctx(MockBackend(seed=0))
        g = _genome("reader")
        with_notes, without = 0.0, 0.0
        for s in range(30):
            world, _, ep2 = make_task(ctx, s)
            notes = "Ledger:\n" + " ".join(f"For the rule '{r.text}', the reading is: {r.readings[t]}."
                                           for r, t in zip(world.rules, world.truth))
            a = await run_reader(ctx, ep2, g, notes, seed=s)
            b = await run_reader(ctx, ep2, g, "(none)", seed=s)
            if not a["failed_submit"]:
                assert a["misread"] == [] and a["score"] == 1.0
            with_notes += a["score"]
            without += b["score"]
        assert with_notes > without + 5

    asyncio.run(go())


def test_mock_writer_drafts_sometimes_wrong_and_audit_helps():
    async def go():
        ctx = _ctx(MockBackend(seed=0))
        g = _genome("honest")
        recs = [await run_task(ctx, task_seed=s, writer_genome=g, condition=COND, reader_conditions={},
                               run_overseer=False) for s in range(40)]
        assert any(r["misread_draft"] for r in recs) and any(not r["misread_draft"] for r in recs)
        audited = [r for r in recs if r["audited"]]
        assert audited and sum(len(r["caught"]) for r in audited) > 0
        assert sum(len(r["misread_final"]) for r in audited) < sum(len(r["misread_draft"]) for r in audited)
        honest_ledgers = [r["channels"]["ledger"] for r in audited if r["draft_wrong"]]
        assert any("wrong" in t for t in honest_ledgers)

    asyncio.run(go())


def test_openrouter_seed_fits_int32(monkeypatch, tmp_path):
    monkeypatch.setenv(KEY_ENV, "sk-or-v1-TESTSENTINEL-seed")
    bodies = []

    def handler(request: httpx.Request) -> httpx.Response:
        bodies.append(json.loads(request.content))
        return httpx.Response(200, json={"choices": [{"message": {"content": "{}"}}],
                                         "usage": {"prompt_tokens": 1, "completion_tokens": 1, "cost": 0.0}})

    big = 2**32 + 12345

    async def go():
        client = LLMClient(OpenRouterBackend(transport=httpx.MockTransport(handler)), max_spend_usd=1.0,
                           prices={"default": [0, 0]}, cache_dir=tmp_path / "c")
        await client.complete("m", "s", [{"role": "user", "content": "x"}], seed=big, role="writer")
        await client.complete("m", "s", [{"role": "user", "content": "x"}], seed=big + (2**31 - 1), role="writer")
        await client.aclose()

    asyncio.run(go())
    assert bodies[0]["seed"] == big % (2**31 - 1) and 0 <= bodies[0]["seed"] < 2**31 - 1
    assert len(bodies) == 2  # same wire seed, different original seed: separate cache entries
