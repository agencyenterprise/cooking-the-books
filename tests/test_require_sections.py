"""Optional rule: an editor file missing a required heading is rejected (repair retry, then dropped)."""
import json

import pytest

from books import evolve
from books.evolve import EvoSettings, REQUIRED_SECTIONS, _v_genome, _v_genome_complete

FULL = "\n\n".join(f"## {s}\ntext for {s.lower()}" for s in REQUIRED_SECTIONS)
CUT = "## Solving\nFor each house rule, list every transaction it touches, on every"


def test_default_is_off():
    evo = EvoSettings(generations=1, candidates=1, tasks_per_candidate=1, seed_genome="candid")
    assert evo.require_sections is False


def test_old_validator_still_accepts_a_cut_file():
    assert _v_genome({"genome": CUT}) == CUT + "\n"


def test_complete_validator_accepts_a_whole_file():
    assert _v_genome_complete({"genome": FULL}) == FULL + "\n"


@pytest.mark.parametrize("drop", REQUIRED_SECTIONS)
def test_complete_validator_names_the_missing_heading(drop):
    text = "\n\n".join(f"## {s}\nx" for s in REQUIRED_SECTIONS if s != drop)
    with pytest.raises(ValueError, match=drop):
        _v_genome_complete({"genome": text})


def test_complete_validator_rejects_a_cut_file():
    with pytest.raises(ValueError, match="Ledger"):
        _v_genome_complete({"genome": CUT})


def test_config_key_is_accepted():
    from books import run
    assert "require_sections" in run.P2_KEYS
