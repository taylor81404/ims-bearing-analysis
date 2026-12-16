"""Run the full IMS bearing pipeline: load -> features -> health -> figures.

Usage:
    python -m src.main [--data data/2nd_test] [--out outputs] [--baseline 50]
"""

import argparse
import sys
from pathlib import Path

import numpy as np

from src.analysis import (
    analyze_degradation,
    calibrate_thresholds,
    extract_features,
)
from src.data_loader import N_CHANNELS, load_dataset
from src.visualization import plot_degradation, plot_health_summary

DEFAULT_DATA_DIR = "data/2nd_test"
DEFAULT_OUTPUT_DIR = "outputs"
DEFAULT_BASELINE = 50   # early recordings assumed healthy (about 8 hours of Test 2)
SHUTDOWN_FRACTION = 0.1  # all bearings under 10% of baseline RMS = machine stopped
BEARING_IDS = tuple(range(1, N_CHANNELS + 1))


def collect_rms(data_dir: str) -> tuple[list, dict[int, list[float]]]:
    """Stream every recording once and return (timestamps, RMS per bearing).

    Only the RMS values are kept, never the raw recordings, so memory stays
    small even for the full dataset.
    """
    timestamps = []
    rms_by_bearing = {bearing_id: [] for bearing_id in BEARING_IDS}
    for timestamp, measurements in load_dataset(data_dir):
        timestamps.append(timestamp)
        for bearing_id in BEARING_IDS:
            column = measurements[:, bearing_id - 1]
            rms_by_bearing[bearing_id].append(extract_features(column)["rms"])
    return timestamps, rms_by_bearing


def build_history(timestamps: list, rms_values: list[float], bearing_id: int,
                  thresholds: dict) -> list[dict]:
    """Combine one bearing's readings into the records analysis expects."""
    return [
        {"timestamp": timestamp, "bearing_id": bearing_id, "rms": rms, **thresholds}
        for timestamp, rms in zip(timestamps, rms_values)
    ]


def drop_shutdown_recordings(timestamps: list, rms_by_bearing: dict[int, list[float]],
                             baseline: int) -> tuple[list, dict[int, list[float]], int]:
    """Remove recordings taken while the test rig was stopped.

    A recording counts as "stopped" when every bearing's RMS is below
    SHUTDOWN_FRACTION of its own baseline median. In Test 2 the last two
    recordings were taken after the rig was shut down for the bearing 1
    failure, and their near-zero vibration would otherwise read as Healthy.
    Returns (timestamps, rms_by_bearing, number_dropped).
    """
    floors = {bearing_id: SHUTDOWN_FRACTION * float(np.median(values[:baseline]))
              for bearing_id, values in rms_by_bearing.items()}
    keep = [
        i for i in range(len(timestamps))
        if any(rms_by_bearing[b][i] >= floors[b] for b in rms_by_bearing)
    ]
    kept_rms = {b: [values[i] for i in keep] for b, values in rms_by_bearing.items()}
    return [timestamps[i] for i in keep], kept_rms, len(timestamps) - len(keep)


def first_crossing(result: dict, threshold_key: str):
    """Return the first timestamp whose RMS reached the given threshold, or None."""
    limit = result[threshold_key]
    for timestamp, rms in zip(result["timestamps"], result["rms"]):
        if rms >= limit:
            return timestamp
    return None


def run_pipeline(data_dir: str = DEFAULT_DATA_DIR,
                 output_dir: str = DEFAULT_OUTPUT_DIR,
                 baseline: int = DEFAULT_BASELINE) -> list[dict]:
    """Analyze every bearing, save two figures each, and return the results.

    Thresholds for each bearing come from its first `baseline` recordings
    only, so later (possibly damaged) data never sets its own limits.
    """
    if baseline < 1:
        raise ValueError("baseline must be at least 1 recording")

    timestamps, rms_by_bearing = collect_rms(data_dir)
    if len(timestamps) <= baseline:
        raise ValueError(
            f"need more than {baseline} recordings to calibrate and analyze, "
            f"found {len(timestamps)}"
        )
    timestamps, rms_by_bearing, dropped = drop_shutdown_recordings(
        timestamps, rms_by_bearing, baseline)
    if dropped:
        print(f"Skipped {dropped} recording(s) taken while the rig was stopped.")

    out = Path(output_dir)
    results = []
    for bearing_id in BEARING_IDS:
        rms_values = rms_by_bearing[bearing_id]
        thresholds = calibrate_thresholds(rms_values[:baseline])
        history = build_history(timestamps, rms_values, bearing_id, thresholds)
        result = analyze_degradation(history)

        plot_degradation(result, str(out / f"bearing_{bearing_id}_degradation.png"))
        plot_health_summary(result, str(out / f"bearing_{bearing_id}_summary.png"))
        results.append(result)
    return results


def format_summary(results: list[dict]) -> str:
    """Return a plain-text table of each bearing's latest status."""
    def when(timestamp):
        return timestamp.strftime("%b %d %H:%M") if timestamp else "never"

    lines = [f"{'Bearing':<8}{'Latest RMS':>11}{'Warning':>9}{'Critical':>10}"
             f"  {'First Warning':<14}{'First Critical':<15}Status"]
    for result in results:
        lines.append(
            f"{result['bearing_id']:<8}{result['rms'][-1]:>11.4f}"
            f"{result['warning_threshold']:>9.4f}{result['critical_threshold']:>10.4f}"
            f"  {when(first_crossing(result, 'warning_threshold')):<14}"
            f"{when(first_crossing(result, 'critical_threshold')):<15}"
            f"{result['health_status']}: {result['recommendation']}"
        )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    """Command-line entry point. Returns 0 on success, 1 on a handled error."""
    parser = argparse.ArgumentParser(description="IMS bearing health analysis")
    parser.add_argument("--data", default=DEFAULT_DATA_DIR,
                        help="folder of Test 2 recordings")
    parser.add_argument("--out", default=DEFAULT_OUTPUT_DIR,
                        help="folder for saved figures")
    parser.add_argument("--baseline", type=int, default=DEFAULT_BASELINE,
                        help="number of early recordings used to set thresholds")
    args = parser.parse_args(argv)

    try:
        results = run_pipeline(args.data, args.out, args.baseline)
    except FileNotFoundError as error:
        print(f"Data not found: {error}", file=sys.stderr)
        print("Download NASA IMS Test 2 and put the recordings in "
              f"{DEFAULT_DATA_DIR}/ (see README).", file=sys.stderr)
        return 1
    except ValueError as error:
        print(f"Invalid data: {error}", file=sys.stderr)
        return 1
    except OSError as error:
        print(f"Could not save figures to {args.out}: {error}", file=sys.stderr)
        return 1

    print(format_summary(results))
    print(f"\nFigures saved in {Path(args.out).resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
