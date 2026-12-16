"""Run the full IMS bearing pipeline: load -> features -> health -> figures.

Usage:
    python -m src.main [--data data/2nd_test] [--out outputs] [--baseline 50]
"""

import argparse
import sys
from pathlib import Path

import numpy as np

from src.analysis import extract_features
from src.bearing import Bearing, FeatureHistory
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


def build_bearings(timestamps: list, rms_by_bearing: dict[int, list[float]],
                   baseline: int) -> list[Bearing]:
    """Create, calibrate and analyze one Bearing per sensor channel.

    Thresholds for each bearing come from its first `baseline` recordings
    only, so later (possibly damaged) data never sets its own limits.
    """
    bearings = []
    for bearing_id in BEARING_IDS:
        history = FeatureHistory(bearing_id)
        for timestamp, rms in zip(timestamps, rms_by_bearing[bearing_id]):
            history.add(timestamp, rms)
        bearing = Bearing(history)
        bearing.calibrate(baseline)
        bearing.analyze()
        bearings.append(bearing)
    return bearings


def save_figures(bearings: list[Bearing], output_dir: str) -> list[Path]:
    """Save a degradation plot and a health summary for every bearing."""
    out = Path(output_dir)
    paths = []
    for bearing in bearings:
        degradation = out / f"bearing_{bearing.bearing_id}_degradation.png"
        summary = out / f"bearing_{bearing.bearing_id}_summary.png"
        plot_degradation(bearing.result, str(degradation))
        plot_health_summary(bearing.result, str(summary))
        paths += [degradation, summary]
    return paths


def run_pipeline(data_dir: str = DEFAULT_DATA_DIR,
                 output_dir: str = DEFAULT_OUTPUT_DIR,
                 baseline: int = DEFAULT_BASELINE) -> list[Bearing]:
    """Load, clean, analyze and plot every bearing; return the Bearings."""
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

    bearings = build_bearings(timestamps, rms_by_bearing, baseline)
    save_figures(bearings, output_dir)
    return bearings


def format_summary(bearings: list[Bearing]) -> str:
    """Return a plain-text table of each bearing's status, then a ranking."""
    def when(timestamp):
        return timestamp.strftime("%b %d %H:%M") if timestamp else "never"

    lines = [f"{'Bearing':<8}{'Latest RMS':>11}{'Warning':>9}{'Critical':>10}"
             f"  {'First Warning':<14}{'First Critical':<15}Status"]
    for bearing in bearings:
        result = bearing.result
        lines.append(
            f"{result['bearing_id']:<8}{result['rms'][-1]:>11.4f}"
            f"{result['warning_threshold']:>9.4f}{result['critical_threshold']:>10.4f}"
            f"  {when(first_crossing(result, 'warning_threshold')):<14}"
            f"{when(first_crossing(result, 'critical_threshold')):<15}"
            f"{result['health_status']}: {result['recommendation']}"
        )
    lines.append("\nMost worn first:")
    lines += [f"  {bearing}" for bearing in sorted(bearings, reverse=True)]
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
        bearings = run_pipeline(args.data, args.out, args.baseline)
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

    print(format_summary(bearings))
    print(f"\nFigures saved in {Path(args.out).resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
