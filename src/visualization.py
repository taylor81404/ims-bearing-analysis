"""Ioaniss's module. Use an Agg backend for headless plots when implemented."""


def plot_degradation(results: dict, output_path: str) -> None:
    """Save one bearing's RMS time series and both thresholds; close the figure.

    Accept the shared single-bearing result schema. Validate the data, create
    output parents with pathlib, and support headless execution.
    """
    raise NotImplementedError("Ioaniss: implement degradation plot")


def plot_health_summary(results: dict, output_path: str) -> None:
    """Save one bearing's current status and maintenance recommendation.

    Accept the same result schema as plot_degradation. Use a headless backend,
    create output parents, and close the figure after saving.
    """
    raise NotImplementedError("Ioaniss: implement bearing health summary")
