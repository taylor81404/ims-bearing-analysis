"""Ioaniss: add headless figure-output and bad-result tests using tmp_path.

Start from a deepcopy of src.examples.SYNTHETIC_RESULTS.
"""

"""Tests for bearing visualization."""

from copy import deepcopy

import pytest
import matplotlib.pyplot as plt

from src.examples import SYNTHETIC_RESULTS
from src.visualization import (
    plot_degradation,
    plot_health_summary,
)


def test_plot_degradation(tmp_path):
    results = deepcopy(SYNTHETIC_RESULTS)
    output = tmp_path / "plots" / "degradation.png"

    plot_degradation(results, str(output))

    assert output.is_file()
    assert output.stat().st_size > 0


def test_plot_health_summary(tmp_path):
    results = deepcopy(SYNTHETIC_RESULTS)
    output = tmp_path / "plots" / "health_summary.png"

    plot_health_summary(results, str(output))

    assert output.is_file()
    assert output.stat().st_size > 0


def test_degradation_invalid_results(tmp_path):
    results = deepcopy(SYNTHETIC_RESULTS)
    results.clear()

    with pytest.raises((ValueError, KeyError)):
        plot_degradation(results, str(tmp_path / "bad.png"))


def test_health_summary_invalid_results(tmp_path):
    results = deepcopy(SYNTHETIC_RESULTS)
    results.clear()

    with pytest.raises((ValueError, KeyError)):
        plot_health_summary(results, str(tmp_path / "bad.png"))


def test_figures_closed(tmp_path):
    results = deepcopy(SYNTHETIC_RESULTS)
    before = plt.get_fignums()

    plot_degradation(results, str(tmp_path / "degradation.png"))
    plot_health_summary(results, str(tmp_path / "summary.png"))

    assert plt.get_fignums() == before
