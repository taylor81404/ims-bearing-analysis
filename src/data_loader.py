"""Evan's module. See docs/INTERFACES.md before implementing."""

from collections.abc import Iterator
from datetime import datetime

import numpy as np


def load_bearing_file(filepath: str) -> np.ndarray:
    """Read one Test 2 recording as a finite float array shaped (20480, 4).

    Use pathlib. Raise FileNotFoundError for missing files and ValueError for
    nonnumeric/nonfinite values or unexpected dimensions. Not implemented yet.
    """
    raise NotImplementedError("Evan: implement Test 2 file loading and validation")


def load_dataset(directory: str) -> Iterator[tuple[datetime, np.ndarray]]:
    """Yield (naive recording datetime, measurements) in chronological order.

    Parse YYYY.MM.DD.HH.MM.SS filenames; stream one recording at a time.
    Missing directories raise FileNotFoundError; empty datasets or malformed
    recording names raise ValueError. Do not silently omit corrupted data.
    """
    raise NotImplementedError("Evan: implement chronological dataset generator")
