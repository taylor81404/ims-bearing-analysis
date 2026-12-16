"""Bearing health analysis: vibration features, health labels, and degradation.

Health labels (Healthy, Warning, Critical) and thresholds are defined by this
project. NASA does not provide them as ground truth for the IMS dataset.
"""

from datetime import datetime
from math import isfinite
from numbers import Real

import numpy as np

HEALTH_STATUSES = ("Healthy", "Warning", "Critical")

RECOMMENDATIONS = {
    "Healthy": "No action needed; continue routine monitoring",
    "Warning": "Schedule an inspection at the next maintenance window",
    "Critical": "Inspect bearing immediately",
}

HISTORY_KEYS = ("timestamp", "bearing_id", "rms",
                "warning_threshold", "critical_threshold")


def _check_number(value, name: str) -> float:
    """Return value as a float if it is a finite, nonnegative real number."""
    if isinstance(value, bool) or not isinstance(value, Real):
        raise ValueError(f"{name} must be a number, got {value!r}")
    if not isfinite(value) or value < 0:
        raise ValueError(f"{name} must be finite and nonnegative, got {value!r}")
    return float(value)


def _check_thresholds(warning, critical) -> tuple[float, float]:
    """Validate a threshold pair and return it as floats."""
    warning = _check_number(warning, "warning_threshold")
    critical = _check_number(critical, "critical_threshold")
    if warning >= critical:
        raise ValueError(
            f"warning_threshold ({warning}) must be below "
            f"critical_threshold ({critical})"
        )
    return warning, critical


def extract_features(data: np.ndarray) -> dict:
    """Return vibration features for ONE bearing's 1-D recording.

    Features (all in the original sensor units, acceleration in g):
        rms  -- root mean square, sqrt(mean(x**2)); overall vibration energy
        peak -- largest absolute value in the recording

    The caller passes measurements[:, bearing_id - 1]. Empty, nonfinite, or
    non-1-D input raises ValueError.
    """
    if not isinstance(data, np.ndarray):
        raise ValueError("data must be a NumPy array")
    if data.ndim != 1:
        raise ValueError(f"data must be 1-D (one bearing), got shape {data.shape}")
    if data.size == 0:
        raise ValueError("data is empty")
    if not np.issubdtype(data.dtype, np.number) or not np.all(np.isfinite(data)):
        raise ValueError("data must contain only finite numbers")

    values = data.astype(np.float64)
    return {
        "rms": float(np.sqrt(np.mean(values ** 2))),
        "peak": float(np.max(np.abs(values))),
    }


def calibrate_thresholds(baseline_rms: list[float],
                         warning_factor: float = 1.5,
                         critical_factor: float = 2.5) -> dict:
    """Set thresholds as multiples of a healthy baseline's median RMS.

    baseline_rms should come from early recordings, when the bearing is
    assumed healthy. Using later recordings would leak future data into the
    thresholds. The median is used so a few noisy recordings don't move it.
    Returns {"warning_threshold": ..., "critical_threshold": ...}.
    """
    if len(baseline_rms) == 0:
        raise ValueError("baseline_rms is empty")
    values = [_check_number(v, "baseline rms") for v in baseline_rms]
    factor_w = _check_number(warning_factor, "warning_factor")
    factor_c = _check_number(critical_factor, "critical_factor")
    if not 1 <= factor_w < factor_c:
        raise ValueError("factors must satisfy 1 <= warning_factor < critical_factor")

    baseline = float(np.median(values))
    if baseline == 0:
        raise ValueError("baseline RMS is zero; cannot scale thresholds")
    return {
        "warning_threshold": baseline * factor_w,
        "critical_threshold": baseline * factor_c,
    }


def classify_health(features: dict, thresholds: dict) -> str:
    """Return Healthy, Warning, or Critical from the RMS and thresholds.

    Below warning -> Healthy; at/above warning but below critical -> Warning;
    at/above critical -> Critical.
    """
    if "rms" not in features:
        raise ValueError("features is missing 'rms'")
    for key in ("warning_threshold", "critical_threshold"):
        if key not in thresholds:
            raise ValueError(f"thresholds is missing '{key}'")

    rms = _check_number(features["rms"], "rms")
    warning, critical = _check_thresholds(thresholds["warning_threshold"],
                                          thresholds["critical_threshold"])
    if rms >= critical:
        return "Critical"
    if rms >= warning:
        return "Warning"
    return "Healthy"


def _check_history(feature_history: list[dict]) -> None:
    """Raise ValueError if the history breaks the shared contract."""
    if not isinstance(feature_history, list) or not feature_history:
        raise ValueError("feature_history must be a nonempty list")

    first = feature_history[0]
    previous_time = None
    for index, record in enumerate(feature_history):
        if not isinstance(record, dict):
            raise ValueError(f"record {index} is not a dictionary")
        missing = [key for key in HISTORY_KEYS if key not in record]
        if missing:
            raise ValueError(f"record {index} is missing {missing}")

        timestamp = record["timestamp"]
        if not isinstance(timestamp, datetime):
            raise ValueError(f"record {index} timestamp is not a datetime")
        if previous_time is not None and timestamp <= previous_time:
            raise ValueError(f"record {index} timestamp is duplicate or out of order")
        previous_time = timestamp

        bearing_id = record["bearing_id"]
        if isinstance(bearing_id, bool) or bearing_id not in (1, 2, 3, 4):
            raise ValueError(f"record {index} bearing_id must be 1-4")
        if bearing_id != first["bearing_id"]:
            raise ValueError("feature_history mixes more than one bearing")

        _check_number(record["rms"], f"record {index} rms")
        _check_thresholds(record["warning_threshold"], record["critical_threshold"])
        if (record["warning_threshold"] != first["warning_threshold"]
                or record["critical_threshold"] != first["critical_threshold"]):
            raise ValueError("thresholds change within the history")


def analyze_degradation(feature_history: list[dict]) -> dict:
    """Summarize one bearing's chronological feature records.

    Returns the single-bearing result described in docs/INTERFACES.md. The
    health status and recommendation come from the latest recording.
    """
    _check_history(feature_history)

    first = feature_history[0]
    thresholds = {
        "warning_threshold": float(first["warning_threshold"]),
        "critical_threshold": float(first["critical_threshold"]),
    }
    status = classify_health(feature_history[-1], thresholds)

    return {
        "timestamps": [record["timestamp"] for record in feature_history],
        "rms": [float(record["rms"]) for record in feature_history],
        **thresholds,
        "health_status": status,
        "recommendation": RECOMMENDATIONS[status],
        "bearing_id": first["bearing_id"],
    }
