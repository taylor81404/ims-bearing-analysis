"""Tests for src/analysis.py: known-signal RMS, threshold boundaries, bad input."""

import copy
from datetime import timedelta

import numpy as np
import pytest

from src.analysis import (
    analyze_degradation,
    calibrate_thresholds,
    classify_health,
    extract_features,
)
from src.examples import SYNTHETIC_FEATURE_HISTORY

THRESHOLDS = {"warning_threshold": 0.30, "critical_threshold": 0.50}


def history():
    """Fresh copy of the shared fixture so tests can change it safely."""
    return copy.deepcopy(SYNTHETIC_FEATURE_HISTORY)


# extract_features

def test_rms_of_constant_signal_is_its_magnitude():
    assert extract_features(np.full(100, -2.0))["rms"] == pytest.approx(2.0)


def test_rms_of_sine_wave_is_amplitude_over_root_two():
    t = np.linspace(0, 1, 20480, endpoint=False)
    signal = 3.0 * np.sin(2 * np.pi * 50 * t)
    features = extract_features(signal)
    assert features["rms"] == pytest.approx(3.0 / np.sqrt(2), rel=1e-6)
    assert features["peak"] == pytest.approx(3.0, rel=1e-3)


@pytest.mark.parametrize("bad", [
    np.array([]),
    np.zeros((10, 4)),
    np.array([1.0, np.nan]),
    np.array([1.0, np.inf]),
])
def test_extract_features_rejects_bad_input(bad):
    with pytest.raises(ValueError):
        extract_features(bad)


def test_extract_features_rejects_non_array():
    with pytest.raises(ValueError):
        extract_features([1.0, 2.0])


# classify_health

@pytest.mark.parametrize("rms, expected", [
    (0.0, "Healthy"),
    (0.29, "Healthy"),
    (0.30, "Warning"),      # exactly at warning
    (0.49, "Warning"),
    (0.50, "Critical"),     # exactly at critical
    (5.0, "Critical"),
])
def test_classify_health_boundaries(rms, expected):
    assert classify_health({"rms": rms}, THRESHOLDS) == expected


@pytest.mark.parametrize("features, thresholds", [
    ({"rms": -0.1}, THRESHOLDS),
    ({"rms": float("nan")}, THRESHOLDS),
    ({}, THRESHOLDS),
    ({"rms": 0.2}, {"warning_threshold": 0.5, "critical_threshold": 0.5}),
    ({"rms": 0.2}, {"warning_threshold": 0.6, "critical_threshold": 0.5}),
    ({"rms": 0.2}, {"warning_threshold": 0.3}),
])
def test_classify_health_rejects_bad_input(features, thresholds):
    with pytest.raises(ValueError):
        classify_health(features, thresholds)


# calibrate_thresholds

def test_calibrate_thresholds_uses_median_of_baseline():
    result = calibrate_thresholds([0.10, 0.10, 0.10, 5.0], 1.5, 2.5)
    assert result["warning_threshold"] == pytest.approx(0.15)
    assert result["critical_threshold"] == pytest.approx(0.25)


@pytest.mark.parametrize("baseline, warning, critical", [
    ([], 1.5, 2.5),
    ([0.0, 0.0], 1.5, 2.5),
    ([0.1], 2.5, 1.5),
    ([0.1], 0.5, 2.5),
])
def test_calibrate_thresholds_rejects_bad_input(baseline, warning, critical):
    with pytest.raises(ValueError):
        calibrate_thresholds(baseline, warning, critical)


# analyze_degradation

def test_analyze_degradation_matches_shared_schema():
    records = history()
    result = analyze_degradation(records)
    assert result["timestamps"] == [r["timestamp"] for r in records]
    assert result["rms"] == [r["rms"] for r in records]
    assert result["warning_threshold"] == 0.30
    assert result["critical_threshold"] == 0.50
    assert result["health_status"] == "Critical"   # last RMS is 0.52
    assert result["recommendation"] == "Inspect bearing immediately"
    assert result["bearing_id"] == 1


def test_analyze_degradation_uses_latest_recording():
    records = history()
    records[-1]["rms"] = 0.10
    result = analyze_degradation(records)
    assert result["health_status"] == "Healthy"


def test_analyze_degradation_does_not_change_input():
    records = history()
    before = copy.deepcopy(records)
    analyze_degradation(records)
    assert records == before


def _out_of_order(records):
    records[1]["timestamp"] = records[0]["timestamp"] - timedelta(minutes=1)


def _duplicate_time(records):
    records[1]["timestamp"] = records[0]["timestamp"]


def _mixed_bearing(records):
    records[2]["bearing_id"] = 2


def _bad_bearing(records):
    for record in records:
        record["bearing_id"] = 5


def _changed_threshold(records):
    records[3]["warning_threshold"] = 0.25


def _missing_field(records):
    del records[0]["rms"]


def _nonfinite_rms(records):
    records[1]["rms"] = float("inf")


@pytest.mark.parametrize("break_it", [
    _out_of_order, _duplicate_time, _mixed_bearing, _bad_bearing,
    _changed_threshold, _missing_field, _nonfinite_rms,
])
def test_analyze_degradation_rejects_invalid_history(break_it):
    records = history()
    break_it(records)
    with pytest.raises(ValueError):
        analyze_degradation(records)


def test_analyze_degradation_rejects_empty_history():
    with pytest.raises(ValueError):
        analyze_degradation([])


def test_result_works_with_visualization(tmp_path):
    from src.visualization import plot_degradation, plot_health_summary

    result = analyze_degradation(history())
    plot_degradation(result, str(tmp_path / "degradation.png"))
    plot_health_summary(result, str(tmp_path / "summary.png"))
    assert (tmp_path / "degradation.png").exists()
    assert (tmp_path / "summary.png").exists()
