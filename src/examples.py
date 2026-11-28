"""Synthetic development fixtures. Not measured data or calibrated predictions."""

from datetime import datetime, timedelta

SYNTHETIC_RESULTS = {
    "timestamps": [datetime(2004, 2, 12, 10, 30) + timedelta(minutes=10 * i)
                   for i in range(5)],
    "rms": [0.12, 0.15, 0.23, 0.35, 0.52],
    "warning_threshold": 0.30,
    "critical_threshold": 0.50,
    "health_status": "Critical",
    "recommendation": "Synthetic example only: inspect bearing immediately",
    "bearing_id": 1,
}

SYNTHETIC_FEATURE_HISTORY = [
    {
        "timestamp": timestamp,
        "bearing_id": SYNTHETIC_RESULTS["bearing_id"],
        "rms": rms,
        "warning_threshold": SYNTHETIC_RESULTS["warning_threshold"],
        "critical_threshold": SYNTHETIC_RESULTS["critical_threshold"],
    }
    for timestamp, rms in zip(SYNTHETIC_RESULTS["timestamps"], SYNTHETIC_RESULTS["rms"])
]
