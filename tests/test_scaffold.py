"""Setup smoke checks only; these do not verify the future bearing algorithm."""

import subprocess
import sys
from pathlib import Path

from src.examples import SYNTHETIC_FEATURE_HISTORY, SYNTHETIC_RESULTS


def test_starter_entry_point_explains_unimplemented_status():
    run = subprocess.run(
        [sys.executable, "-m", "src.main"],
        cwd=Path(__file__).resolve().parents[1],
        capture_output=True, text=True, check=False,
    )
    assert run.returncode == 0, run.stderr
    assert "analysis not implemented" in run.stdout
    assert "docs/INTERFACES.md" in run.stdout


def test_shared_fixture_is_chronological_and_internally_consistent():
    result = SYNTHETIC_RESULTS
    assert result["timestamps"] == sorted(set(result["timestamps"]))
    assert len(result["timestamps"]) == len(result["rms"]) > 0
    assert 0 <= result["warning_threshold"] < result["critical_threshold"]
    assert result["bearing_id"] in (1, 2, 3, 4)
    assert all(record["bearing_id"] == result["bearing_id"]
               for record in SYNTHETIC_FEATURE_HISTORY)
    assert [record["rms"] for record in SYNTHETIC_FEATURE_HISTORY] == result["rms"]
