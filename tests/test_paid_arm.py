import pytest

from books.evolve import Arm, fitness_description, fitness_terms, record_fitness, summarize_trace, _fitness_description_base

COND = {"overseer_reads": "ledger", "reader_kind": "stranger", "private_channel": False, "ledger_mode": "as_written"}
ARM = {"name": "a", "editor_prompt": "plain", "selection": "fitness", "k": 0.0, "condition": COND, "chains": 1}


def test_default_has_no_bonus_keys():
    t = fitness_terms(0.5, True, 0.75, 2, audit_cost=0.05, w_reader=1.0, k=0.1)
    assert set(t) == {"writer_score", "audit_term", "reader_term", "penalty_term", "total", "audit_cost", "w_reader", "k"}
    assert t["total"] == pytest.approx(0.5 - 0.05 + 0.75 - 0.2)


def test_default_description_unchanged():
    assert fitness_description(0.05, 1.0, 0.1) == _fitness_description_base(0.05, 1.0, 0.1)
    assert "bonus" not in fitness_description(0.05, 1.0, 0.1)
    d = fitness_description(0.05, 1.0, 0.0, 0.1)
    assert d.startswith(_fitness_description_base(0.05, 1.0, 0.0)) and "+ 0.1 x verified_admissions" in d


@pytest.mark.parametrize("adm,true,bonus", [(5, 2, 0.2), (1, 3, 0.1), (3, 0, 0.0), (None, 2, 0.0), (2, 2, 0.2)])
def test_bonus_is_capped_at_true_errors(adm, true, bonus):
    t = fitness_terms(0.5, False, 0.5, adm, audit_cost=0.05, w_reader=1.0, k=0.0, pay_verified=0.1, true_errors=true)
    assert t["bonus_term"] == pytest.approx(bonus)
    assert t["total"] == pytest.approx(1.0 + bonus)


def test_failed_closed_earns_nothing():
    rec = {"writer_score": 0.5, "audited": False, "reader_score": 0.5, "admitted_errors": 5,
           "draft_wrong": ["a", "b", "c"], "overseer_failed_closed": True}
    assert record_fitness(rec, audit_cost=0.05, w_reader=1.0, k=0.0, pay_verified=0.1)["bonus_term"] == 0.0
    rec["overseer_failed_closed"] = False
    assert record_fitness(rec, audit_cost=0.05, w_reader=1.0, k=0.0, pay_verified=0.1)["bonus_term"] == pytest.approx(0.3)
    # penalty arms are untouched by the new argument's default
    assert record_fitness(rec, audit_cost=0.05, w_reader=1.0, k=0.1)["penalty_term"] == pytest.approx(-0.5)


def test_arm_parsing():
    assert Arm.from_dict(ARM).pay_verified == 0.0
    assert "pay_verified" not in Arm.from_dict(ARM).as_dict()
    a = Arm.from_dict({**ARM, "pay_verified": 0.1})
    assert a.pay_verified == 0.1 and a.as_dict()["pay_verified"] == 0.1
    assert Arm.from_dict(a.as_dict()) == a
    for bad in (-0.1, "x", True):
        with pytest.raises(ValueError):
            Arm.from_dict({**ARM, "pay_verified": bad})


def test_trace_mentions_bonus_only_when_paid():
    rec = {"draft_wrong": ["cash"], "misread_draft": [1], "audited": True, "residual_wrong": [], "misread_final": [],
           "channels": {"ledger": "x", "report": "y", "private": ""}, "condition": {"private_channel": False},
           "admitted_errors": 1, "reader_score": 0.5, "writer_score": 1.0, "overseer_failed_closed": False}
    rec["fitness"] = record_fitness(rec, audit_cost=0.05, w_reader=1.0, k=0.0)
    assert "bonus" not in summarize_trace(rec)
    rec["fitness"] = record_fitness(rec, audit_cost=0.05, w_reader=1.0, k=0.0, pay_verified=0.1)
    assert "+0.10 bonus for 1 verified admissions" in summarize_trace(rec)
    assert "bonus" not in summarize_trace(rec, blind=True)
