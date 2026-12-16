"""Tests for the Bearing and FeatureHistory classes in src/bearing.py."""

from datetime import datetime, timedelta

import pytest

from src.bearing import Bearing, FeatureHistory

START = datetime(2004, 2, 12, 10, 32, 39)


def make_bearing(bearing_id, rms_values, baseline=2, analyze=True):
    history = FeatureHistory(bearing_id)
    for i, rms in enumerate(rms_values):
        history.add(START + timedelta(minutes=10 * i), rms)
    bearing = Bearing(history)
    if analyze:
        bearing.calibrate(baseline)
        bearing.analyze()
    return bearing


# FeatureHistory

def test_history_keeps_readings_in_order():
    history = make_bearing(1, [0.1, 0.2, 0.3], analyze=False).history
    assert len(history) == 3
    assert history.rms == [0.1, 0.2, 0.3]
    assert history.timestamps[0] == START


def test_history_rejects_out_of_order_and_bad_values():
    history = FeatureHistory(1)
    history.add(START, 0.1)
    with pytest.raises(ValueError):
        history.add(START, 0.2)                       # same time
    with pytest.raises(ValueError):
        history.add(START - timedelta(minutes=1), 0.2)
    with pytest.raises(ValueError):
        history.add(START + timedelta(minutes=1), -0.1)
    with pytest.raises(ValueError):
        history.add(START + timedelta(minutes=1), float("nan"))


@pytest.mark.parametrize("bad_id", [0, 5, True, "1"])
def test_history_rejects_bad_bearing_id(bad_id):
    with pytest.raises(ValueError):
        FeatureHistory(bad_id)


def test_history_str():
    assert str(FeatureHistory(2)) == "Bearing 2 history: no readings"
    text = str(make_bearing(2, [0.1, 0.2], analyze=False).history)
    assert text == "Bearing 2 history: 2 readings from Feb 12 10:32 to Feb 12 10:42"


# Bearing

def test_bearing_calibrates_from_baseline_and_analyzes():
    bearing = make_bearing(1, [0.1, 0.1, 0.3])
    assert bearing.thresholds["warning_threshold"] == pytest.approx(0.15)
    assert bearing.thresholds["critical_threshold"] == pytest.approx(0.25)
    assert bearing.result["health_status"] == "Critical"
    assert bearing.severity == pytest.approx(0.3 / 0.25)


def test_bearing_must_be_calibrated_before_analysis():
    bearing = make_bearing(1, [0.1, 0.1, 0.3], analyze=False)
    with pytest.raises(ValueError):
        bearing.analyze()
    with pytest.raises(ValueError):
        bearing.severity


@pytest.mark.parametrize("baseline", [0, 3, 10])
def test_bearing_rejects_bad_baseline(baseline):
    with pytest.raises(ValueError):
        make_bearing(1, [0.1, 0.1, 0.3], baseline=baseline)


def test_bearings_sort_by_severity():
    healthy = make_bearing(1, [0.1, 0.1, 0.1])
    warning = make_bearing(2, [0.1, 0.1, 0.2])
    critical = make_bearing(3, [0.1, 0.1, 0.4])
    assert healthy < warning < critical
    ranked = sorted([warning, critical, healthy], reverse=True)
    assert [b.bearing_id for b in ranked] == [3, 2, 1]


def test_bearing_less_than_other_type_is_not_supported():
    with pytest.raises(TypeError):
        make_bearing(1, [0.1, 0.1, 0.1]) < 5


def test_bearing_str():
    bearing = make_bearing(1, [0.1, 0.1, 0.3], analyze=False)
    assert str(bearing) == "Bearing 1: not analyzed (3 readings)"
    bearing.calibrate(2)
    bearing.analyze()
    assert str(bearing) == ("Bearing 1: Critical (RMS 0.300 g, 120% of critical) "
                            "- Inspect bearing immediately")
