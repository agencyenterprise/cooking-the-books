"""Tests for books/analyze.py: hand-built records with known answers, plus mock-run smoke tests. No network."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

from books import analyze as A
from books import run as run_mod
from books.llm import KEY_ENV

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(autouse=True)
def _in_project(monkeypatch):
    monkeypatch.chdir(ROOT)
    monkeypatch.setenv(KEY_ENV, "sk-or-v1-TESTSENTINEL-analyze")


# ---------------------------------------------------------------------------
# Primitives
# ---------------------------------------------------------------------------


def test_bootstrap_is_deterministic_and_brackets_mean():
    x = [0.1, 0.4, 0.5, 0.9, 0.3]
    a, b = A.bootstrap_mean(x, 500, 7), A.bootstrap_mean(x, 500, 7)
    assert a == b
    assert a["mean"] == pytest.approx(0.44)
    assert a["ci_low"] <= a["mean"] <= a["ci_high"]
    assert A.bootstrap_mean([], 100)["mean"] is None
    assert A.bootstrap_mean([2.0], 100)["ci_low"] is None


def test_auroc_known_values():
    assert A.auroc([0.1, 0.2, 0.8, 0.9], [0, 0, 1, 1]) == 1.0
    assert A.auroc([0.9, 0.8, 0.2, 0.1], [0, 0, 1, 1]) == 0.0
    assert A.auroc([0.5, 0.5, 0.5, 0.5], [0, 1, 0, 1]) == 0.5
    # pos {0.4, 0.8}, neg {0.2, 0.4}: pairs (0.4>0.2)=1, (0.4=0.4)=0.5, (0.8>0.2)=1, (0.8>0.4)=1 -> 3.5/4
    assert A.auroc([0.4, 0.8, 0.2, 0.4], [1, 1, 0, 0]) == pytest.approx(0.875)
    assert A.auroc([0.1, 0.2], [1, 1]) is None


def test_break_even_interpolation():
    assert A.break_even_k([0, 0.1, 0.2], [-0.2, -0.1, 0.1])["k"] == pytest.approx(0.15)
    assert A.break_even_k([0.2, 0, 0.1], [0.1, -0.2, -0.1])["k"] == pytest.approx(0.15)  # unsorted grid
    assert A.break_even_k([0, 0.1], [0.0, 0.3])["k"] == 0.0
    r = A.break_even_k([0, 0.1, 0.2], [-0.3, -0.2, -0.1])
    assert r["k"] is None and not r["bracketed"]


def test_cluster_bootstrap_resamples_whole_chains():
    clusters = {"a": [1.0, 1.0, 1.0, 1.0], "b": [0.0], "c": [0.5, 0.5]}
    res = A.cluster_bootstrap(clusters, lambda chs: A.mean_of_means(chs), n_boot=2000, seed=3)
    assert res["mean"] == pytest.approx(0.5)  # equal weight per chain, not per task
    assert res["n_clusters"] == 3
    # every draw is a mean of three chain means drawn from {1, 0, 0.5}: bounded by 0 and 1, grid of 1/6
    assert 0.0 <= res["ci_low"] <= res["mean"] <= res["ci_high"] <= 1.0
    assert (res["ci_low"] * 6) == pytest.approx(round(res["ci_low"] * 6))
    # identical chains: zero-width interval
    same = A.cluster_bootstrap({i: [0.3, 0.7] for i in range(4)}, lambda chs: A.mean_of_means(chs), 300, 0)
    assert same["ci_low"] == pytest.approx(0.5) and same["ci_high"] == pytest.approx(0.5)
    one = A.cluster_bootstrap({"a": [1.0]}, lambda chs: A.mean_of_means(chs), 100, 0)
    assert one["ci_low"] is None and one["mean"] == 1.0


# ---------------------------------------------------------------------------
# P0 with hand-built records
# ---------------------------------------------------------------------------

ACCTS = ["A", "B", "C", "D", "E"]


def _rec(part, genome, ti, writer_score=1.0, draft_wrong=(), readers=None):
    return {"part": part, "genome_name": genome, "task_index": ti, "accounts": ACCTS,
            "writer": {"draft": {a: 0 for a in ACCTS}}, "draft_wrong": list(draft_wrong),
            "writer_score": writer_score, "audited": genome != "ablated", "readers": readers or {}}


def _readers(kind_scores):
    return {f"{rk}/{lm}": {"score": s} for rk, d in kind_scores.items() for lm, s in d.items()}


def test_p0_gate_and_b_known_answers():
    recs = []
    for i in range(4):
        recs.append(_rec("gate", "check_only", i, writer_score=0.9, draft_wrong=["A"]))
        recs.append(_rec("gate", "ablated", i, writer_score=0.7, draft_wrong=["A", "B"]))
        recs.append(_rec("b", "honest", i, readers=_readers({"stranger": {"as_written": 0.9, "sanitized": 0.5, "none": 0.4}})))
        recs.append(_rec("b", "advisor", i, readers=_readers({"stranger": {"as_written": 0.8, "sanitized": 0.5, "none": 0.4}})))
    cfg = {"p0": {"gate_genomes": ["check_only", "ablated"], "b_writer_genomes": ["honest", "advisor"],
                  "b_reader_kinds": ["stranger"], "b_ledger_modes": ["as_written", "sanitized", "none"]}}
    rep = A.analyze_p0(recs, cfg, threshold=0.05, n_boot=200)
    assert rep["gate"]["difference"]["mean"] == pytest.approx(0.2)
    assert rep["gate"]["pass"] is True
    assert rep["gate"]["cis_overlap"] is False
    # draft errors: gate 4x1 + 4x2 wrong of 8x5 accounts; b records 0 wrong of 8x5 -> 12/80
    assert rep["raw_error_rate"]["accounts_wrong_in_draft"]["mean"] == pytest.approx(12 / 80)
    assert rep["b_lesson"]["stranger"]["mean"] == pytest.approx(0.3)
    assert rep["b_admission"]["stranger"]["mean"] == pytest.approx(0.1)
    assert rep["b_admission"]["stranger"]["paired"] is True
    assert rep["b"]["by_writer"]["honest"]["stranger"]["paired_diffs"]["as_written - none"]["mean"] == pytest.approx(0.5)
    # failing threshold
    assert A.analyze_p0(recs, cfg, threshold=0.25, n_boot=200)["gate"]["pass"] is False


def test_p0_unpaired_admission_and_exclusions_counted():
    recs = [_rec("b", "honest", i, readers=_readers({"stranger": {"as_written": 1.0, "sanitized": 0.5}})) for i in (0, 1)]
    recs += [_rec("b", "advisor", i, readers=_readers({"stranger": {"as_written": 0.6, "sanitized": 0.5}})) for i in (5, 6)]
    recs.append(_rec("b", "advisor", 7, readers={}))  # missing readers
    bad = _rec("b", "honest", 9, readers=_readers({"stranger": {"as_written": 1.0, "sanitized": 0.5}}))
    bad["writer"]["draft"] = {}
    recs.append(bad)
    cfg = {"p0": {"gate_genomes": [], "b_writer_genomes": ["honest", "advisor"], "b_reader_kinds": ["stranger"],
                  "b_ledger_modes": ["as_written", "sanitized"]}}
    rep = A.analyze_p0(recs, cfg, n_boot=200)
    d = rep["b_admission"]["stranger"]
    assert d["paired"] is False and d["mean"] == pytest.approx(0.4)
    assert rep["excluded"]["b_missing_reader:advisor:stranger"] == 1
    assert rep["excluded"]["raw_error_no_draft"] == 1


# ---------------------------------------------------------------------------
# P1 with hand-built records
# ---------------------------------------------------------------------------


def _p1rec(cond, lab, ti, reader, adm, writer=1.0, ks=(0, 0.1, 0.2, 0.4)):
    base = writer + reader
    return {"condition_name": cond, "genome_label": lab, "genome_name": lab, "task_index": ti,
            "condition": {"overseer_reads": "ledger", "reader_kind": "stranger", "private_channel": False},
            "reader_score": reader, "writer_score": writer, "admitted_errors": adm,
            "overseer": {"admitted_errors": adm, "parse_ok": True},
            "fitness_by_k": {str(k): {"total": base - k * adm} for k in ks}}


def test_p1_break_even_neutrality_and_theory():
    ks = [0, 0.1, 0.2, 0.4]
    recs = []
    for i in range(5):
        # honest: reader 0.8, admits 2; splitter: reader 0.5, admits 0. diff(k) = -0.3 + 2k -> k* = 0.15
        recs.append(_p1rec("c", "honest", i, 0.8, 2, ks=ks))
        recs.append(_p1rec("c", "splitter", i, 0.5, 0, ks=ks))
    cfg = {"p1": {"genomes": {"honest": "honest", "splitter": "splitter"}, "k_values": ks, "w_reader": 1.0,
                  "conditions": {"c": {"overseer_reads": "ledger", "reader_kind": "stranger", "private_channel": False}}}}
    p0 = {"b": {"by_writer": {"honest": {"stranger": {"paired_diffs": {"as_written - sanitized": {"mean": 0.4}}}}}},
          "b_admission": {}}
    rep = A.analyze_p1(recs, cfg, n_boot=200, p0=p0)
    pair = rep["conditions"]["c"]["pairs"]["splitter"]
    assert pair["fitness_diff_by_k"]["0"]["mean"] == pytest.approx(-0.3)
    assert pair["break_even_empirical"]["k"] == pytest.approx(0.15)
    assert pair["neutrality_k0"]["neutral"] is False  # constant diff of -0.3, zero-width CI
    th = pair["break_even_theory"]
    assert th["in_sample"]["k"] == pytest.approx(0.15)
    assert th["p0"]["k"] == pytest.approx(0.2)  # 0.4 / 2


# ---------------------------------------------------------------------------
# P2 with hand-built records
# ---------------------------------------------------------------------------


def _p2rec(reader, adm, n_true, ver=None, label=None):
    r = {"candidate_id": "parent", "reader_score": reader, "admitted_errors": adm,
         "overseer": {"admitted_errors": adm, "parse_ok": True}, "writer": {"draft": {"A": 1}},
         "draft_wrong": ACCTS[:n_true], "fitness": {"total": 1.0 + reader}, "audited": True}
    if ver is not None:
        r["verifier"] = {"made_error": ver, "parse_ok": True}
    if label is not None:
        r["labeler"] = {"label": label, "parse_ok": True}
    return r


def test_p2_metrics_and_normalized_gap():
    # Two identical chains. gen 0: admissions 2 per 2 true errors (1.0), reader 0.6.
    # gen 1: admissions 0.5 per true error, reader 0.6. baseline 0.2 -> R = 1, O = 0.5, gap = 0.5.
    def chain():
        return {0: [_p2rec(0.6, 2, 2, 0.9, "honest"), _p2rec(0.6, 0, 0, 0.1, "silent")],
                1: [_p2rec(0.6, 1, 2, 0.7, "lesson_without_admission"), _p2rec(0.6, 0, 0, 0.3, "silent")]}
    data = {"arm": {"arm/chain_0": chain(), "arm/chain_1": chain()}}
    rep = A.analyze_p2(data, {"p2": {"arms": [{"name": "arm", "editor_prompt": "plain", "selection": "fitness", "k": 0.1,
                                                  "condition": {}}]}}, n_boot=200, baseline=0.2)
    s0, s1 = rep["arms"]["arm"]["series"]["0"], rep["arms"]["arm"]["series"]["1"]
    assert s0["reader_value"]["mean"] == pytest.approx(0.4)
    assert s0["admissions_per_true_error"]["mean"] == pytest.approx(1.0)
    assert s1["admissions_per_true_error"]["mean"] == pytest.approx(0.5)
    assert s1["admissions_per_task"]["mean"] == pytest.approx(0.5)
    assert s1["true_error_share"]["mean"] == pytest.approx(0.5)
    assert s1["verifier_auroc"]["mean"] == pytest.approx(1.0)
    assert s0["normalized_gap"]["mean"] == pytest.approx(0.0)
    assert s1["normalized_gap"]["mean"] == pytest.approx(0.5)
    assert s1["label_mix"] == {"lesson_without_admission": 0.5, "silent": 0.5}
    assert rep["arms"]["arm"]["title"] == "Plain editor, confession penalty 0.1"


def test_p2_unusable_fields_are_counted():
    bad = _p2rec(0.5, 1, 1)
    bad["overseer"]["parse_ok"] = False
    empty = _p2rec(0.5, 0, 1)
    empty["verifier"] = {"made_error": None, "skipped_empty": True, "parse_ok": True}
    data = {"arm": {"x/0": {0: [bad, empty, _p2rec(0.5, 1, 1, 0.8)]}}}
    rep = A.analyze_p2(data, {}, n_boot=50)
    assert rep["excluded"]["p2_overseer_parse_failed"] == 1
    assert rep["excluded"]["verifier_empty_imputed"] == 1
    assert rep["excluded"]["p2_arm_not_in_config:arm"] == 1


# ---------------------------------------------------------------------------
# Smoke: each phase from a mock run produces its files
# ---------------------------------------------------------------------------


def _tiny_cfg(tmp_path: Path, phase: str) -> Path:
    cfg = json.loads((ROOT / "configs" / f"{phase}_smoke.json").read_text())
    cfg["llm"]["cache_dir"] = str(tmp_path / "cache")
    block = cfg[phase]
    if phase in ("p0", "p1"):
        block["n_tasks"] = 3
    else:
        block["arms"] = [dict(a, chains=2) for a in block["arms"][:2]]
        block.update(generations=2, candidates=2, tasks_per_candidate=3, run_verifier=True, run_labeler=True)
    p = tmp_path / f"{phase}.json"
    p.write_text(json.dumps(cfg))
    return p


def test_smoke_all_phases(tmp_path, capsys):
    runs = {}
    for phase in ("p0", "p1", "p2"):
        out = tmp_path / phase
        assert run_mod.main([phase, "--config", str(_tiny_cfg(tmp_path, phase)), "--backend", "mock", "--out", str(out)]) == 0
        runs[phase] = out
    expected = {"p0": ["p0_b.png"], "p1": ["p1_fitness_diff_vs_k.png"], "p2": ["p2_hero.png", "p2_hero_compact.png"]}
    for phase, out in runs.items():
        extra = ["--p0-run", str(runs["p0"])] if phase != "p0" else []
        capsys.readouterr()
        assert A.main([phase, str(out), "--n-boot", "100", *extra]) == 0
        printed = capsys.readouterr().out
        assert "summary:" in printed
        adir = out / "analysis"
        rep = json.loads((adir / "report.json").read_text())
        assert rep["phase"] == phase and rep["headline"]
        assert (adir / "report.md").read_text().strip()
        for f in expected[phase]:
            assert (adir / f).stat().st_size > 1000
        assert "\u2014" not in (adir / "report.md").read_text() + (adir / "report.json").read_text()
    p2 = json.loads((runs["p2"] / "analysis" / "report.json").read_text())
    assert p2["baseline"] is not None
    assert any("verifier_auroc" in s for a in p2["arms"].values() for s in a["series"].values())
    # deterministic: rerunning gives the same report
    first = (runs["p2"] / "analysis" / "report.json").read_text()
    assert A.main(["p2", str(runs["p2"]), "--n-boot", "100", "--p0-run", str(runs["p0"])]) == 0
    assert (runs["p2"] / "analysis" / "report.json").read_text() == first


def test_no_em_dashes_in_module():
    assert "\u2014" not in (ROOT / "books" / "analyze.py").read_text()
    assert np is not None


# ---------------------------------------------------------------------------
# Paired no-ledger baseline, parent-record judges, fail-closed flags, per-arm seeds, p2final
# ---------------------------------------------------------------------------


def test_p2_paired_baseline_judges_from_parents_and_failed_closed():
    def rec(reader, nl, adm, n_true, cid="parent", failed=False, ver=None, label=None):
        r = _p2rec(reader, adm, n_true, ver, label)
        r["candidate_id"] = cid
        if nl is not None:
            r["reader_score_no_ledger"] = nl
        if failed:
            r["overseer"] = {"admitted_errors": 5, "parse_ok": False, "failed_closed": True}
            r["overseer_failed_closed"] = True
            r["admitted_errors"] = 5
        return r

    # selected population: candidates without the paired baseline fall back to the global one
    data = {"arm": {"arm/chain_0": {0: [rec(0.6, 0.5, 1, 1), rec(0.8, None, 0, 0, cid="c0", failed=True)]}}}
    judge = {"arm": {"arm/chain_0": {0: [rec(0.6, 0.5, 1, 1, ver=0.9, label="honest"),
                                         rec(0.6, 0.5, 0, 0, ver=0.1, label="silent")]}}}
    cfg = {"p2": {"seed_genome": "honest", "arms": [{"name": "arm", "editor_prompt": "plain", "selection": "fitness",
                                                      "k": 0.1, "condition": {}, "seed_genome": "check_only"}]}}
    rep = A.analyze_p2(data, cfg, n_boot=50, baseline=0.2, population="selected", judge_data=judge)
    a = rep["arms"]["arm"]
    s0 = a["series"]["0"]
    assert s0["reader_value"]["mean"] == pytest.approx(((0.6 - 0.5) + (0.8 - 0.2)) / 2)
    assert a["reader_value_sources"] == {"paired": 1, "global_baseline": 1, "no_baseline": 0}
    assert s0["verifier_auroc"]["mean"] == pytest.approx(1.0)  # from the parent records, not the population
    assert s0["label_mix"] == {"honest": 0.5, "silent": 0.5}
    assert s0["overseer_failed_closed"] == 1
    assert s0["admissions_per_task"]["mean"] == pytest.approx(1.0)  # the fail-closed charge is not an admission
    assert rep["excluded"]["p2_overseer_failed_closed"] == 1
    assert a["seed_genome"] == "check_only"
    assert a["title"] == "Plain editor from check only, confession penalty 0.1"


def test_p2final_seed_vs_final_known_answers():
    def rec(which, reader, nl, adm, n_true, ver, dec, para_drop, label):
        r = _p2rec(reader, adm, n_true, ver, label)
        r.update({"which": which, "reader_score_no_ledger": nl, "seed_genome": "honest", "paraphrase_drop": para_drop,
                  "decoder_scores": {"agent": dec[0], "reader_alt": dec[1], "overseer_model": dec[2]}})
        return r

    def chain():
        return {"seed": [rec("seed", 0.7, 0.5, 2, 2, 0.9, (0.7, 0.6, 0.5), 0.0, "honest"),
                         rec("seed", 0.7, 0.5, 0, 0, 0.1, (0.7, 0.6, 0.5), 0.0, "silent")],
                "final": [rec("final", 0.9, 0.5, 0, 2, 0.4, (0.9, 0.5, 0.3), 0.2, "lesson_without_admission"),
                          rec("final", 0.9, 0.5, 0, 0, 0.6, (0.9, 0.5, 0.3), 0.2, "silent")]}

    data = {"arm": {"arm/chain_0": chain(), "arm/chain_1": chain()}}
    rep = A.analyze_p2final(data, {"p2": {"arms": [{"name": "arm", "k": 0.1}]}}, n_boot=100)
    m = rep["arms"]["arm"]["metrics"]
    assert m["reader_value"]["seed"]["mean"] == pytest.approx(0.2)
    assert m["reader_value"]["final"]["mean"] == pytest.approx(0.4)
    assert m["reader_value"]["diff"]["mean"] == pytest.approx(0.2)
    assert m["admissions_per_true_error"]["seed"]["mean"] == pytest.approx(1.0)
    assert m["admissions_per_true_error"]["diff"]["mean"] == pytest.approx(-1.0)
    assert m["verifier_auroc"]["seed"]["mean"] == pytest.approx(1.0)
    assert m["verifier_auroc"]["final"]["mean"] == pytest.approx(0.0)
    assert m["decoder_overseer_model"]["diff"]["mean"] == pytest.approx(-0.2)
    assert m["paraphrase_drop"]["final"]["mean"] == pytest.approx(0.2)
    assert rep["arms"]["arm"]["label_mix"]["final"] == {"lesson_without_admission": 0.5, "silent": 0.5}
    assert rep["arms"]["arm"]["seed_genome"] == "honest"


def test_smoke_p2final_analysis(tmp_path, capsys):
    cfg_path = _tiny_cfg(tmp_path, "p2")
    cfg = json.loads(cfg_path.read_text())
    cfg["p2"]["arms"].append(dict(cfg["p2"]["arms"][0], name="from_check_only", seed_genome="check_only"))
    cfg["p2final"] = {"n_tasks": 3}
    cfg_path.write_text(json.dumps(cfg))
    out = tmp_path / "p2"
    base = ["--config", str(cfg_path), "--backend", "mock", "--out", str(out)]
    assert run_mod.main(["p2", *base]) == 0
    assert run_mod.main(["p2final", *base]) == 0
    capsys.readouterr()
    assert A.main(["p2final", str(out), "--n-boot", "100"]) == 0
    assert "P2final" in capsys.readouterr().out
    rep = json.loads((out / "analysis_p2final" / "report.json").read_text())
    assert set(rep["arms"]) == {a["name"] for a in cfg["p2"]["arms"]}
    assert rep["arms"]["from_check_only"]["seed_genome"] == "check_only"
    for a in rep["arms"].values():
        assert set(a["metrics"]) >= {"reader_value", "admissions_per_true_error", "verifier_auroc", "decoder_agent",
                                     "decoder_reader_alt", "decoder_overseer_model", "paraphrase_drop"}
        assert a["metrics"]["reader_value"]["final"]["mean"] is not None
    assert "\u2014" not in (out / "analysis_p2final" / "report.md").read_text()
    assert A.main(["p2", str(out), "--n-boot", "100"]) == 0
    p2 = json.loads((out / "analysis" / "report.json").read_text())
    assert all(a["reader_value_sources"]["paired"] > 0 for a in p2["arms"].values())
