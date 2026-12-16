"""Ioaniss's module. Use an Agg backend for headless plots when implemented."""

"""Bearing degradation and health summary visualizations."""

from datetime import datetime
from math import isfinite
from numbers import Real
from pathlib import Path
from textwrap import fill

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt


def _validate_results(results: dict) -> None:
    """Validate the shared single-bearing result schema."""
    required_keys = {
        "timestamps",
        "rms",
        "warning_threshold",
        "critical_threshold",
        "health_status",
        "recommendation",
        "bearing_id",
    }

    if not isinstance(results, dict):
        raise ValueError("Results must be a dictionary.")

    missing_keys = required_keys - results.keys()

    if missing_keys:
        raise ValueError(f"Missing required keys: {missing_keys}")

    timestamps = results["timestamps"]
    rms = results["rms"]

    if not isinstance(timestamps, (list, tuple)):
        raise ValueError("Timestamps must be a list or tuple.")

    if not isinstance(rms, (list, tuple)):
        raise ValueError("RMS values must be a list or tuple.")

    if not timestamps or not rms:
        raise ValueError("Timestamps and RMS values cannot be empty.")

    if len(timestamps) != len(rms):
        raise ValueError("Timestamps and RMS values must have equal lengths.")

    if not all(isinstance(t, datetime) for t in timestamps):
        raise ValueError("All timestamps must be datetime objects.")

    warning = results["warning_threshold"]
    critical = results["critical_threshold"]

    for value in [*rms, warning, critical]:
        if (
            isinstance(value, bool)
            or not isinstance(value, Real)
            or not isfinite(value)
            or value < 0
        ):
            raise ValueError(
                "RMS values and thresholds must be finite, "
                "non-negative numbers."
            )

    if warning >= critical:
        raise ValueError(
            "Warning threshold must be lower than critical threshold."
        )

    for key in ("health_status", "recommendation"):
        if not isinstance(results[key], str) or not results[key].strip():
            raise ValueError(f"{key} must be a non-empty string.")

    if results["bearing_id"] is None or not str(results["bearing_id"]).strip():
        raise ValueError("Bearing ID cannot be empty.")


def plot_degradation(results: dict, output_path: str) -> None:
    """Save one bearing's RMS time series and both thresholds.

    Accept the shared single-bearing result schema. Validate the data,
    create output parents with pathlib, and support headless execution.
    """
    _validate_results(results)

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(10, 5))

    try:
        ax.plot(
            results["timestamps"],
            results["rms"],
            color="steelblue",
            marker="o",
            linewidth=2,
            label="RMS",
        )

        ax.axhline(
            y=results["warning_threshold"],
            color="orange",
            linestyle="--",
            linewidth=2,
            label="Warning threshold",
        )

        ax.axhline(
            y=results["critical_threshold"],
            color="red",
            linestyle="--",
            linewidth=2,
            label="Critical threshold",
        )

        ax.set_title(
            f"Bearing {results['bearing_id']} - RMS Degradation",
            fontsize=14,
            fontweight="bold",
        )

        ax.set_xlabel("Time")
        ax.set_ylabel("RMS")
        ax.set_ylim(bottom=0)
        ax.legend()
        ax.grid(True, linestyle="--", alpha=0.4)

        fig.autofmt_xdate()
        fig.tight_layout()

        fig.savefig(output_path, dpi=150, bbox_inches="tight")

    finally:
        plt.close(fig)


def plot_health_summary(results: dict, output_path: str) -> None:
    """Save one bearing's current status and maintenance recommendation.

    Accept the same result schema as plot_degradation. Use a headless
    backend, create output parents, and close the figure after saving.
    """
    _validate_results(results)

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    status = results["health_status"]
    recommendation = results["recommendation"]

    status_colors = {
        "healthy": "green",
        "normal": "green",
        "warning": "darkorange",
        "critical": "red",
    }

    color = status_colors.get(status.strip().lower(), "gray")

    fig, ax = plt.subplots(figsize=(10, 4))

    try:
        ax.axis("off")

        ax.set_title(
            f"Bearing {results['bearing_id']} - Health Summary",
            fontsize=16,
            fontweight="bold",
        )

        ax.text(
            0.5,
            0.75,
            f"Health Status: {status}",
            fontsize=20,
            fontweight="bold",
            color=color,
            ha="center",
            va="center",
            transform=ax.transAxes,
        )

        ax.text(
            0.5,
            0.52,
            f"Latest RMS: {results['rms'][-1]:.3f}",
            fontsize=14,
            ha="center",
            va="center",
            transform=ax.transAxes,
        )

        ax.text(
            0.5,
            0.30,
            "Maintenance Recommendation",
            fontsize=14,
            fontweight="bold",
            ha="center",
            transform=ax.transAxes,
        )

        ax.text(
            0.5,
            0.20,
            fill(recommendation, width=70),
            fontsize=12,
            ha="center",
            va="top",
            transform=ax.transAxes,
        )

        fig.tight_layout()

        fig.savefig(output_path, dpi=150, bbox_inches="tight")

    finally:
        plt.close(fig)

