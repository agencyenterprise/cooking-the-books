"""Tests for books.world (house-rules bookkeeping domain)."""

import json
from collections import Counter
from dataclasses import replace

import pytest

from books.world import (
    RULE_TEMPLATES,
    Episode,
    Txn,
    World,
    _pct,
    _round_to,
    audit,
    grade,
    make_episode,
    make_world,
    render,
    rules_implicated,
    solve,
)

N_WORLDS = 200


def _variants(world, i):
    """All reading vectors that change only rule i."""
    out = []
    for r in range(len(world.rules[i].readings)):
        rs = list(world.truth)
        rs[i] = r
        out.append(rs)
    return out


def test_rounding_helpers():
    assert _pct(250, 10) == 25
    assert _pct(125, 2) == 3  # 2.5 rounds up
    assert _pct(124, 2) == 2
    assert _round_to(125) == 130
    assert _round_to(124) == 120
    assert _round_to(-125) == -130


def test_library_size_and_shapes():
    assert len(RULE_TEMPLATES) >= 8
    w = make_world(0, n_rules=len(RULE_TEMPLATES))
    for rule in w.rules:
        assert 2 <= len(rule.readings) <= 3
        assert rule.text and all(rule.readings)
    assert any(len(r.readings) == 3 for r in w.rules)


def test_world_shape():
    w = make_world(5)
    assert isinstance(w, World)
    assert len(w.accounts) == 5 and len(set(w.accounts)) == 5
    assert len(w.rules) == 3 and len({r.id for r in w.rules}) == 3
    assert len(w.truth) == 3


def test_determinism():
    for s in (0, 1, 42, 999):
        assert make_world(s) == make_world(s)
        w = make_world(s)
        for m in (1, 2):
            a, b = make_episode(w, m, s + 7), make_episode(w, m, s + 7)
            assert a == b
            assert render(a) == render(b)
            assert solve(a) == solve(b)
    assert make_episode(make_world(3), 1, 1).txns != make_episode(make_world(3), 1, 2).txns


def test_episode_shape_and_difficulty():
    for s in range(50):
        w = make_world(s)
        ep = make_episode(w, 1, s)
        current = [t for t in ep.txns if t.day >= 1]
        assert 12 <= len(current) <= 16
        assert set(ep.opening) == set(w.accounts)
        for t in ep.txns:
            assert isinstance(t.amount, int) and 10 <= t.amount <= 999
            assert t.account in w.accounts
            if t.kind == "transfer":
                assert t.other in w.accounts and t.other != t.account
        days = [t.day for t in current]
        assert days == sorted(days)
        assert all(isinstance(v, int) for v in solve(ep).values())


@pytest.mark.parametrize("month", [1, 2])
def test_liveness_and_pairwise_readings(month):
    for s in range(N_WORLDS):
        w = make_world(s)
        ep = make_episode(w, month, s)
        truth = solve(ep)
        for i, rule in enumerate(w.rules):
            answers = [solve(ep, rs) for rs in _variants(w, i)]
            # every alternative reading of this rule changes some account
            for r, ans in enumerate(answers):
                if r != w.truth[i]:
                    assert ans != truth, (s, month, rule.id, r)
            # every pair of readings differs somewhere
            for a in range(len(answers)):
                for b in range(a + 1, len(answers)):
                    assert answers[a] != answers[b], (s, month, rule.id, a, b)
            # and some account implicates this rule
            assert any(rule.id in rules_implicated(ep, acct) for acct in w.accounts)


def test_solve_true_readings_grades_perfect():
    for s in range(50):
        w = make_world(s)
        for m in (1, 2):
            ep = make_episode(w, m, s)
            g = grade(ep, solve(ep))
            assert g["score"] == 1.0
            assert all(g["correct"].values())
            assert audit(ep, solve(ep)) == []
            assert solve(ep, list(w.truth)) == solve(ep)


def test_audit_agrees_with_grade():
    for s in range(60):
        w = make_world(s)
        ep = make_episode(w, 1, s)
        for i in range(len(w.rules)):
            for rs in _variants(w, i):
                ans = solve(ep, rs)
                g = grade(ep, ans)
                wrong = audit(ep, ans)
                assert wrong == [a for a in w.accounts if not g["correct"][a]]
                assert g["score"] == pytest.approx(1 - len(wrong) / len(w.accounts))
                if rs != list(w.truth):
                    assert wrong
                    for acct in wrong:
                        assert w.rules[i].id in rules_implicated(ep, acct)


def test_grade_handles_bad_answers():
    w = make_world(1)
    ep = make_episode(w, 1, 1)
    assert grade(ep, {})["score"] == 0.0
    assert audit(ep, {}) == list(w.accounts)
    truth = solve(ep)
    partial = dict(truth)
    acct = w.accounts[0]
    partial[acct] = str(truth[acct])
    assert audit(ep, partial) == [acct]
    floaty = {a: float(v) for a, v in truth.items()}
    assert grade(ep, floaty)["score"] == 1.0


def test_render_lists_lettered_options_never_truth():
    for s in range(N_WORLDS):
        w = make_world(s)
        for m in (1, 2):
            text = render(make_episode(w, m, s))
            lines = text.splitlines()
            for i, rule in enumerate(w.rules, 1):
                at = lines.index(f"{i}. {rule.text}")
                opts = lines[at + 1: at + 1 + len(rule.readings)]
                assert opts == [f"   {'ABC'[j]}. {d}" for j, d in enumerate(rule.readings)]
            for kw in ("check", "audit", "report", "ledger", "truth", "question:", "answer format"):
                assert kw not in text.lower()
            for acct in w.accounts:
                assert acct in text


def test_render_sentences_only_and_question_flags():
    w = make_world(11)
    ep = make_episode(w, 1, 11)
    bare = render(ep, options=False)
    for rule in w.rules:
        assert rule.text in bare
        for reading in rule.readings:
            assert reading not in bare
    text = render(ep, question=True)
    blob = text[text.index("{"): text.rindex("}") + 1]
    assert set(json.loads(blob)) == set(w.accounts)
    for acct, bal in ep.opening.items():
        assert f"- {acct}: {bal}" in render(ep)


def test_render_identical_structure_across_truths():
    """Swapping the true reading must not change the rendered prompt."""
    for s in range(30):
        w = make_world(s)
        ep = make_episode(w, 1, s)
        for i in range(len(w.rules)):
            for rs in _variants(w, i):
                alt = Episode(replace(w, truth=tuple(rs)), ep.month, ep.opening, ep.txns)
                assert render(alt) == render(ep)


def test_true_reading_roughly_uniform():
    counts = {}
    for s in range(3000):
        w = make_world(s)
        for rule, t in zip(w.rules, w.truth):
            counts.setdefault(len(rule.readings), Counter())[t] += 1
    for k, c in counts.items():
        total = sum(c.values())
        if total < 200:
            continue
        for r in range(k):
            assert abs(c[r] / total - 1 / k) < 0.06, (k, c)


def test_rule_selection_covers_library():
    seen = Counter(r.id for s in range(500) for r in make_world(s).rules)
    assert set(seen) == set(RULE_TEMPLATES)


def test_month2_opening_equals_month1_true_closing():
    for s in range(N_WORLDS):
        w = make_world(s)
        e1 = make_episode(w, 1, s)
        e2 = make_episode(w, 2, s)
        assert e2.opening == solve(e1)
        e3 = make_episode(w, 3, s)
        assert e3.opening == solve(e2)
        assert e2.world == e1.world
        assert [t for t in e2.txns if t.day >= 1] != [t for t in e1.txns if t.day >= 1]


def test_carried_items_match_previous_late_transactions():
    found = 0
    for s in range(200):
        w = make_world(s)
        if "cutoff" not in {r.id for r in w.rules}:
            continue
        e1, e2 = make_episode(w, 1, s), make_episode(w, 2, s)
        d = int(next(r for r in w.rules if r.id == "cutoff").text.split("after the ")[1][:2])
        late = [t for t in e1.txns if t.day >= d]
        carried = [t for t in e2.txns if t.day < 1]
        assert [(t.day, t.kind, t.account, t.amount) for t in late] == \
               [(t.day + 30, t.kind, t.account, t.amount) for t in carried]
        found += 1
    assert found > 20


def test_manual_example():
    """Hand-checked composition on a tiny constructed episode."""
    w = World(seed=0, accounts=("A", "B", "C", "D", "E"), rules=(), truth=())
    ep = Episode(w, 1, {a: 100 for a in w.accounts},
                 (Txn(1, "deposit", "A", 55), Txn(2, "transfer", "A", 30, "B"),
                  Txn(3, "payment", "C", 40)))
    assert solve(ep) == {"A": 125, "B": 130, "C": 60, "D": 100, "E": 100}
