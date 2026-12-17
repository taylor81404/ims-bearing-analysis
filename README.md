# NASA IMS Bearing Analysis

## Project Description

This student group project analyzes bearing vibration recordings collected through run-to-failure experiments to identify bearing degradation and determine appropriate warning and critical maintenance thresholds.

The project uses the NASA IMS Bearings dataset to analyze vibration data from four bearings. The program loads recordings chronologically, calculates root mean square (RMS) vibration, establishes a baseline, and classifies bearing health as Healthy, Warning, or Critical.

The project's main functionalities include:

- Loading and validating bearing vibration recordings.
- Calculating RMS vibration measurements.
- Establishing warning and critical thresholds.
- Identifying bearing degradation over time.
- Generating degradation graphs and bearing health summaries.
- Saving visualization results to the outputs directory.
- Testing individual modules using Pytest.

The integrated implementation uses the median RMS of the first 50 retained recordings as a baseline. Warning and critical thresholds are set at 1.5 and 2.5 times the baseline, respectively. These thresholds are project-defined estimates rather than validated NASA maintenance limits.

## Group Members and Contributions

| Name | Stevens Email | Stevens ID | Main Contributions |
| --- | --- | --- | --- |
| Evan Madrid | emadrid@stevens.edu | 20043972 | Data loading, input validation, chronological recording generator, data loader testing, and demonstration video. Also responsible for group meeting organization and communications.|
| Taylor Terry | tterry@stevens.edu | INSERT ID | RMS analysis, threshold calibration, health classification, `Bearing` and `FeatureHistory` classes, analysis testing, `main.py` and `main.ipynb` integration. |
| Ioannis Magkaniotis | imagkani@stevens.edu | 20028049 | Bearing degradation graphs, health summary visualizations, visualization validation, and visualization testing. |

## Dataset

The [NASA IMS Bearings dataset](https://data.nasa.gov/dataset/ims-bearings) contains bearing experiments provided by the Center for Intelligent Maintenance Systems, University of Cincinnati.

This project uses **Test 2**, which contains timestamp-named recordings with 20,480 samples per channel across four sensor channels, mapped to bearing IDs 1–4.

### Dataset Installation

1. Open the official NASA dataset page linked above.
2. Download the `IMS.zip` resource.
3. Extract the archive locally, including the Test 2 archive if packaged inside a second archive.
4. Place the individual timestamp-named recording files in `data/2nd_test/`.
5. Retain the original dataset README for reference.

Do not commit the archive or raw recordings. The `data/` and generated `outputs/` directories are ignored by Git except for their tracked `.gitkeep` files.

The dataset does not provide predefined Healthy, Warning, or Critical labels. Maintenance thresholds are established by the project team and are not NASA ground truth.

## Project File and Module Structure

```text
ims-bearing-analysis/
├── data/
│   └── 2nd_test/          Local bearing recordings
├── src/
│   ├── data_loader.py     Data loading and validation
│   ├── analysis.py        Feature extraction and health classification
│   ├── bearing.py         Bearing and FeatureHistory classes
│   ├── visualization.py   Degradation graphs and health summaries
│   ├── examples.py        Synthetic example data
│   └── main.py            Main program and module integration
├── tests/                 Automated Pytest tests
├── main.ipynb             Main program notebook (runs the full pipeline)
├── outputs/               Generated figures
├── docs/
│   ├── INTERFACES.md      Shared module contracts
│   └── TEAM_HANDOFF.md    Team responsibilities and workflow
├── requirements.txt       Project dependencies
├── pyproject.toml         Python and Pytest configuration
└── README.md              Project documentation
```

### Module Responsibilities

| Module | Owner | Input → Output |
| --- | --- | --- |
| `src/data_loader.py` | Evan Madrid | Recording files → chronological `(datetime, ndarray)` stream |
| `src/analysis.py` | Taylor Terry | Selected bearing channel → features → degradation and health results |
| `src/bearing.py` | Taylor Terry | Feature history per bearing → ranked `Bearing` objects with health results |
| `src/visualization.py` | Ioannis Magkaniotis | Single-bearing results → saved figures |
| `src/main.py` | Taylor Terry | Integration and execution of all project modules |
| `main.ipynb` | Taylor Terry | Step-by-step notebook version of the full pipeline |

Additional module information can be found in the [shared contracts](docs/INTERFACES.md) and [team setup documentation](docs/TEAM_HANDOFF.md).

The `src/examples.py` module contains synthetic history and results that allow plotting and analysis development to be tested independently.

## Project Dependencies and Environment

The project requires **Python 3.12 or newer** and uses a Python virtual environment to manage dependencies.

| Library | Purpose |
| --- | --- |
| NumPy | Numerical calculations, vibration data processing, and RMS calculations |
| Matplotlib | Bearing degradation graphs and health summary visualizations |
| Pytest | Automated testing and validation |
| Jupyter Notebook | Interactive notebook execution, if applicable |
| ipykernel | Connecting the project environment to Jupyter Notebook |

The project also uses built-in Python modules such as `pathlib`, `datetime`, and `argparse`, which do not require separate installation.

Pandas is not required for the current project implementation.

## Installation and Instructions to Run

Before installing the project, make sure Python 3.12 or newer and Git are installed.

- Python: https://www.python.org/downloads/
- Git: https://git-scm.com/downloads

### Windows Installation

Open Windows PowerShell.

**Step 1: Clone the repository.**

```powershell
git clone https://github.com/taylor81404/ims-bearing-analysis.git
cd ims-bearing-analysis
```

**Step 2: Verify the Python version and create a virtual environment.**

```powershell
py --version
py -3.12 -m venv .venv
```

If using a newer version of Python, replace `-3.12` with the installed version.

**Step 3: Activate the virtual environment.**

```powershell
.\.venv\Scripts\Activate.ps1
```

**Step 4: Install the project dependencies.**

```powershell
python -m pip install -r requirements.txt
```

**Step 5: Download and extract the dataset.**

Follow the dataset installation instructions above and place the recordings in `data/2nd_test/`.

**Step 6: Run the program.**

```powershell
python -m src.main
```

**Step 7: Run the automated tests.**

```powershell
python -m pytest
```

### macOS Installation

Open the Terminal application.

**Step 1: Clone the repository.**

```bash
git clone https://github.com/taylor81404/ims-bearing-analysis.git
cd ims-bearing-analysis
```

**Step 2: Verify the Python version and create a virtual environment.**

```bash
python3 --version
python3 -m venv .venv
```

**Step 3: Activate the virtual environment.**

```bash
source .venv/bin/activate
```

**Step 4: Install the project dependencies.**

```bash
python -m pip install -r requirements.txt
```

**Step 5: Download and extract the dataset.**

Follow the dataset installation instructions above and place the recordings in `data/2nd_test/`.

**Step 6: Run the program.**

```bash
python -m src.main
```

**Step 7: Run the automated tests.**

```bash
python -m pytest
```

### Program Output

The integrated program loads the Test 2 recordings, calculates vibration features, evaluates bearing health, and generates degradation graphs and health summaries.

Generated figures are saved in the `outputs/` directory.

Recordings taken after the test rig was shut down (near-zero vibration on every bearing) are skipped, and the program reports how many were removed.

### Jupyter Notebook and Kernel Information

To use the project with Jupyter Notebook, activate the project's virtual environment and install the following dependencies:

```bash
python -m pip install jupyter ipykernel
```

Register the project's Python environment as a Jupyter kernel:

```bash
python -m ipykernel install --user --name ims-bearing-analysis --display-name "Python 3 (IMS Bearing Analysis)"
```

Launch the notebook:

```bash
python -m notebook main.ipynb
```

Select the following kernel:

- **Kernel:** Python 3 (IMS Bearing Analysis)
- **Python Version:** Python 3.12 or newer
- **Environment:** `.venv`

Select **Run All** to execute the notebook cells.

The command-line version of the project does not require Jupyter Notebook.

## Project Requirements and Grading Rubric

### Part 1 Requirements

| Requirement | How the Project Meets the Requirement |
| --- | --- |
| At least two related classes | `FeatureHistory` stores one bearing's readings in time order; `Bearing` owns a `FeatureHistory` (composition), calibrates its thresholds and runs the degradation analysis (`src/bearing.py`). |
| At least two meaningful functions | Data loading, feature extraction, health classification, and visualization are separated into meaningful functions. |
| At least two exception-handling scenarios | Missing dataset paths and invalid recording contents are handled through input validation and exceptions. |
| At least two meaningful Pytest tests | Individual tests cover data loading, analysis, input validation, and visualization functionality. |

### Part 2 Requirements

| Requirement | How the Project Meets the Requirement |
| --- | --- |
| Overloaded `__str__()` | Both `FeatureHistory` and `Bearing` define `__str__()` for readable summaries. |
| One additional overloaded operator | `Bearing.__lt__()` ranks bearings so `sorted(bearings)` lists the most worn first; `FeatureHistory.__len__()` returns the number of readings. |
| List comprehension | Used to build timestamp and RMS lists in `FeatureHistory` and to collect results in `analysis.py`. |
| `pathlib` | Used to manage dataset paths, recording files, and output directories. |
| Generator | Used to yield bearing recordings chronologically without loading the entire dataset into memory at once. |
| `enumerate()` | Used in `_check_history()` in `analysis.py` to report which history entry is invalid. |
| Public GitHub repository | The project is hosted in a public GitHub repository. |
| Detailed README | Includes project information, module structure, dependencies, installation instructions, execution instructions, and group contributions. |
| Jupyter Notebook | `main.ipynb` runs the full pipeline: loading, shutdown filtering, analysis, plots, ranking and error-handling examples. |
| Project demonstration video | A 3–4-minute demonstration video is to be provided through an unlisted YouTube link. |


## Results (Test 2)

| Bearing | First Warning | First Critical | Status at End |
| --- | --- | --- | --- |
| 1 | Feb 17, 07:22 | Feb 18, 22:02 | Critical |
| 2 | Feb 19, 01:02 | Never | Warning |
| 3 | Feb 19, 02:42 | Never | Warning |
| 4 | Feb 18, 20:22 | Feb 19, 04:22 | Warning |

Bearing 1 is the bearing that failed in NASA's Test 2. The program first flagged it as Warning about 47 hours before the last recording. Thresholds come only from each bearing's first 50 retained recordings, so the warnings never use future data.

## Team Collaboration

Each group member develops their assigned module in a separate Git branch.

| Group Member | Git Branch |
| --- | --- |
| Evan Madrid | `feature/data-loader` |
| Taylor Terry | `feature/bearing-analysis` |
| Ioannis Magkaniotis | `feature/visualization` |

Individual changes are submitted through pull requests into the `main` branch. GitHub Issues are used to track assignments, implementation progress, and acceptance criteria.

## Project Schedule

| Milestone | Date (2026) |
| --- | --- |
| First working module versions | November 29 |
| Individual code, tests, and pull requests | December 5 |
| Integration complete | December 10 |
| Evan's 3–4-minute demonstration video | December 13 |
| Group final review | December 15 |
| Final submission | December 16 |

## Project Video
Title: CPE 551: IMS Bearing Analysis Final Project
**YouTube Unlisted Link:** https://youtu.be/ugp9rT1Dqqg

## References

- [NASA IMS Bearings Dataset](https://data.nasa.gov/dataset/ims-bearings)
- [Project GitHub Repository](https://github.com/taylor81404/ims-bearing-analysis)
