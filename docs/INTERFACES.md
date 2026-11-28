# Shared module contracts

These interfaces are agreed starter conventions, not completed implementations.
Coordinate changes through a pull request so all three branches remain compatible.

## Recordings: Evan → Taylor

`load_bearing_file(filepath: str) -> np.ndarray` reads one whitespace-delimited
NASA IMS Test 2 recording. Return a finite float array of shape `(20480, 4)`.
Columns 0–3 map to bearing IDs 1–4. Keep original sensor units; do not normalize
silently. Validate the format against the README distributed with the dataset.

`load_dataset(directory: str) -> Iterator[tuple[datetime, np.ndarray]]` yields one
recording at a time, sorted by timestamp parsed using `%Y.%m.%d.%H.%M.%S`.
Use naive datetimes because the source filenames do not specify a timezone;
do not assign a guessed timezone. No full-dataset array should be retained.

Use `pathlib`. Raise `FileNotFoundError` for nonexistent inputs and `ValueError`
for empty datasets, invalid recording filenames, nonnumeric/nonfinite values,
and incorrect row/column counts. Ignore hidden metadata and README files, but
do not silently drop malformed recordings. Document the file-selection rule.

## Features and classifications: Taylor

`extract_features(data: np.ndarray) -> dict` accepts a **single bearing column**,
a nonempty finite 1-D array. Return `{"rms": float}` at minimum; any extra features
must be documented. The integration caller passes `measurements[:, bearing_id - 1]`.
It then attaches `timestamp`, `bearing_id`, and both calibrated thresholds.

`classify_health(features: dict, thresholds: dict) -> str` reads `features["rms"]`
and threshold keys `warning_threshold` and `critical_threshold`. Require finite,
nonnegative RMS and `0 <= warning_threshold < critical_threshold`.

| RMS | Status |
| --- | --- |
| Below warning | `Healthy` |
| At/above warning but below critical | `Warning` |
| At/above critical | `Critical` |

These labels and thresholds are project-defined. NASA does not supply these
three health labels as ground truth. Explain calibration, baseline selection,
units, and limitations in the final README; avoid calibrating on future data
when evaluating detection performance.

`analyze_degradation(feature_history: list[dict]) -> dict` consumes chronological
records for **one bearing**. Every record contains:

```python
{
    "timestamp": datetime(...),
    "bearing_id": 1,  # integer 1–4
    "rms": 0.12,
    "warning_threshold": 0.30,
    "critical_threshold": 0.50,
}
```

The caller supplies calibrated thresholds; there are no hidden defaults.
Thresholds must remain constant within a history. Reject missing/invalid fields,
nonfinite values, empty histories, duplicate/out-of-order timestamps, mixed IDs,
or inconsistent thresholds with `ValueError`. This same exception contract
applies to the other analysis functions for invalid input.

Return a single-bearing dictionary:

```python
{
    "timestamps": [datetime(...), ...],  # ordered, naive recording datetimes
    "rms": [0.12, ...],                # same length, original sensor units
    "warning_threshold": 0.30,
    "critical_threshold": 0.50,
    "health_status": "Critical",       # latest recording's status
    "recommendation": "Inspect bearing immediately",
    "bearing_id": 1,
}
```

All numeric values above are **synthetic examples**, not calibrated predictions.
Use `src/examples.py` for a complete, executable synthetic result and history.
Copy fixtures before mutating them. Analyze bearings separately and collect
results in a list at the integration layer.

## Figures: Taylor → Ioaniss

`plot_degradation(results: dict, output_path: str) -> None` saves a time-series
figure of RMS with warning and critical threshold lines.

`plot_health_summary(results: dict, output_path: str) -> None` saves the latest
health status and maintenance recommendation for the same single bearing.

Both accept the result above, label the bearing/channel and units, validate
matching nonempty series, use `pathlib` to create output parents, and close
figures after saving. Use Matplotlib's `Agg` backend before importing pyplot
for headless execution. Reject malformed results with `ValueError`; propagate
file-system errors with an informative message at the application boundary.
Generated figures belong under `outputs/` and are not tracked by Git.

## Integration and course requirements

Taylor owns wiring these interfaces into `src/main.py`. The current entry point
only reports scaffold status. It must eventually handle both unavailable data
and invalid recording content without an unexplained traceback.

Before implementation, agree how two related classes will support the domain
(for example, a bearing and its feature history), with meaningful `__str__` and
another operator. Do not add empty classes merely to satisfy the rubric.
Track remaining requirements in README and GitHub Issues.
