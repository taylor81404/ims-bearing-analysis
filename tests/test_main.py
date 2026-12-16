"""Tests for src/main.py using small generated recordings, not the real dataset."""

from datetime import datetime, timedelta

import numpy as np
import pytest

from src.data_loader import N_CHANNELS, N_POINTS, TIMESTAMP_FMT
from src.main import format_summary, main, run_pipeline

START = datetime(2004, 2, 12, 10, 32, 39)


def write_recordings(folder, amplitudes):
    """Write one fake recording per amplitude row; column k uses amplitudes[k].

    Each channel is a sine wave, so its RMS is amplitude / sqrt(2).
    """
    folder.mkdir(parents=True, exist_ok=True)
    t = np.linspace(0, 1, N_POINTS, endpoint=False)
    wave = np.sin(2 * np.pi * 50 * t)
    for i, row in enumerate(amplitudes):
        data = np.column_stack([a * wave for a in row])
        name = (START + timedelta(minutes=10 * i)).strftime(TIMESTAMP_FMT)
        np.savetxt(folder / name, data, fmt="%.4f", delimiter="\t")
    return folder


@pytest.fixture
def dataset(tmp_path):
    """Four recordings. Bearing 1 ends Critical, bearing 2 Warning, 3 and 4 Healthy."""
    return write_recordings(tmp_path / "2nd_test", [
        [1.0, 1.0, 1.0, 1.0],
        [1.0, 1.0, 1.0, 1.0],
        [1.2, 1.0, 1.0, 1.0],
        [3.0, 2.0, 1.1, 1.0],
    ])


def test_run_pipeline_classifies_each_bearing(dataset, tmp_path):
    out = tmp_path / "outputs"
    results = run_pipeline(str(dataset), str(out), baseline=2)

    assert [r["bearing_id"] for r in results] == [1, 2, 3, 4]
    assert [r["health_status"] for r in results] == [
        "Critical", "Warning", "Healthy", "Healthy"]
    assert all(len(r["rms"]) == 4 for r in results)
    for bearing_id in range(1, N_CHANNELS + 1):
        assert (out / f"bearing_{bearing_id}_degradation.png").exists()
        assert (out / f"bearing_{bearing_id}_summary.png").exists()


def test_thresholds_come_only_from_baseline(dataset, tmp_path):
    result = run_pipeline(str(dataset), str(tmp_path / "out"), baseline=2)[0]
    baseline_rms = 1.0 / np.sqrt(2)
    assert result["warning_threshold"] == pytest.approx(1.5 * baseline_rms, rel=1e-3)
    assert result["critical_threshold"] == pytest.approx(2.5 * baseline_rms, rel=1e-3)


def test_run_pipeline_needs_more_recordings_than_baseline(dataset, tmp_path):
    with pytest.raises(ValueError):
        run_pipeline(str(dataset), str(tmp_path / "out"), baseline=4)


def test_format_summary_lists_every_bearing(dataset, tmp_path):
    text = format_summary(run_pipeline(str(dataset), str(tmp_path / "o"), baseline=2))
    assert "Critical: Inspect bearing immediately" in text
    assert len(text.splitlines()) == 1 + N_CHANNELS


def test_main_succeeds(dataset, tmp_path, capsys):
    code = main(["--data", str(dataset), "--out", str(tmp_path / "o"),
                 "--baseline", "2"])
    assert code == 0
    assert "Figures saved" in capsys.readouterr().out


def test_main_reports_missing_data_without_traceback(tmp_path, capsys):
    code = main(["--data", str(tmp_path / "nope")])
    assert code == 1
    assert "Data not found" in capsys.readouterr().err


def test_main_reports_bad_recording_without_traceback(tmp_path, capsys):
    folder = tmp_path / "bad"
    folder.mkdir()
    (folder / START.strftime(TIMESTAMP_FMT)).write_text("1 2 3\n")
    code = main(["--data", str(folder), "--out", str(tmp_path / "o")])
    assert code == 1
    assert "Invalid data" in capsys.readouterr().err
