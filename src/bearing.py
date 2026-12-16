"""Two related classes: a Bearing and the FeatureHistory it owns.

FeatureHistory stores one bearing's RMS readings in time order. Bearing pairs
that history with its calibrated thresholds and runs the analysis on it.
"""

from datetime import datetime
from math import isfinite

from src.analysis import analyze_degradation, calibrate_thresholds


class FeatureHistory:
    """Chronological (timestamp, rms) readings for ONE bearing.

    Readings are stored as tuples so a single reading can't be changed after
    it is added; the list of readings itself grows as recordings stream in.
    """

    def __init__(self, bearing_id: int):
        if isinstance(bearing_id, bool) or bearing_id not in (1, 2, 3, 4):
            raise ValueError(f"bearing_id must be 1-4, got {bearing_id!r}")
        self.bearing_id = bearing_id
        self._readings: list[tuple[datetime, float]] = []

    def add(self, timestamp: datetime, rms: float) -> None:
        """Append one reading; it must be later than the previous one."""
        if not isinstance(timestamp, datetime):
            raise ValueError("timestamp must be a datetime")
        if not isfinite(rms) or rms < 0:
            raise ValueError(f"rms must be finite and nonnegative, got {rms!r}")
        if self._readings and timestamp <= self._readings[-1][0]:
            raise ValueError("readings must be added in time order")
        self._readings.append((timestamp, float(rms)))

    @property
    def timestamps(self) -> list[datetime]:
        return [timestamp for timestamp, _ in self._readings]

    @property
    def rms(self) -> list[float]:
        return [rms for _, rms in self._readings]

    def to_records(self, thresholds: dict) -> list[dict]:
        """Return the record list that analysis.analyze_degradation expects."""
        return [
            {"timestamp": timestamp, "bearing_id": self.bearing_id, "rms": rms,
             **thresholds}
            for timestamp, rms in self._readings
        ]

    def __len__(self) -> int:
        return len(self._readings)

    def __str__(self) -> str:
        if not self._readings:
            return f"Bearing {self.bearing_id} history: no readings"
        first, last = self._readings[0][0], self._readings[-1][0]
        return (f"Bearing {self.bearing_id} history: {len(self)} readings "
                f"from {first:%b %d %H:%M} to {last:%b %d %H:%M}")


class Bearing:
    """One test-rig bearing: its feature history, thresholds and health result.

    Bearings compare by severity (latest RMS / critical threshold), so
    sorted(bearings, reverse=True) lists the most worn bearing first.
    """

    def __init__(self, history: FeatureHistory):
        self.history = history
        self.thresholds: dict | None = None
        self.result: dict | None = None

    @property
    def bearing_id(self) -> int:
        return self.history.bearing_id

    def calibrate(self, baseline: int) -> dict:
        """Set thresholds from the first `baseline` readings only."""
        if not 1 <= baseline < len(self.history):
            raise ValueError(
                f"baseline must be between 1 and {len(self.history) - 1}, got {baseline}")
        self.thresholds = calibrate_thresholds(self.history.rms[:baseline])
        return self.thresholds

    def analyze(self) -> dict:
        """Run the degradation analysis; calibrate() must be called first."""
        if self.thresholds is None:
            raise ValueError(f"bearing {self.bearing_id} has not been calibrated")
        self.result = analyze_degradation(self.history.to_records(self.thresholds))
        return self.result

    @property
    def severity(self) -> float:
        """Latest RMS as a fraction of the critical threshold (1.0 = Critical)."""
        if self.result is None:
            raise ValueError(f"bearing {self.bearing_id} has not been analyzed")
        return self.result["rms"][-1] / self.result["critical_threshold"]

    def __lt__(self, other: "Bearing") -> bool:
        if not isinstance(other, Bearing):
            return NotImplemented
        return self.severity < other.severity

    def __str__(self) -> str:
        if self.result is None:
            return f"Bearing {self.bearing_id}: not analyzed ({len(self.history)} readings)"
        return (f"Bearing {self.bearing_id}: {self.result['health_status']} "
                f"(RMS {self.result['rms'][-1]:.3f} g, {self.severity:.0%} of critical) "
                f"- {self.result['recommendation']}")
