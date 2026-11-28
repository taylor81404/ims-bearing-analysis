# NASA IMS Bearing Analysis

Student group project: analyze bearing vibration recordings collected through
run-to-failure experiments, identify degradation, and propose justified warning
and critical maintenance thresholds.

**Current status: scaffold only.** Data loading, feature extraction, health
classification, plotting, and integration remain assigned implementation work.
The default command explains this status and exits successfully. No maintenance
predictions are produced yet.

## Dataset

The [NASA IMS Bearings dataset](https://data.nasa.gov/dataset/ims-bearings) contains
bearing experiments provided by the Center for Intelligent Maintenance Systems,
University of Cincinnati. Begin with **Test 2**. Our target contract is one
timestamp-named recording containing 20,480 samples across four sensor channels,
mapped to bearing IDs 1–4. Evan must verify this against the included dataset
README before implementing the loader.

1. Open the official NASA dataset page linked above and follow its `IMS.zip`
   resource/download link.
2. Extract the archive locally, then extract the Test 2 recordings if packaged
   inside a second archive.
3. Put the recording files in `data/2nd_test/`; retain the source README locally.
4. Do not commit the archive or raw recordings. `data/` and generated `outputs/`
   are ignored except for their tracked `.gitkeep` files.

The dataset does not provide predefined Healthy/Warning/Critical labels.
Thresholds must be calibrated and justified by the team. Example thresholds in
this scaffold are synthetic fixtures, not NASA ground truth or validated advice.

## Install and run

Use **Python 3.11+** (check the version before creating the environment).

```bash
git clone https://github.com/taylor81404/ims-bearing-analysis.git
cd ims-bearing-analysis
python3 --version
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m src.main
python -m pytest
```

Windows: use `py -3.11 -m venv .venv` and `.venv\Scripts\Activate.ps1`.
Dependencies are NumPy, Matplotlib, and Pytest. Pandas is not needed for the
current contracts. The starter tests validate setup and fixture consistency;
they do not test an implemented bearing analysis pipeline.

## Modules and collaboration

| Module | Owner | Input → output |
| --- | --- | --- |
| `src/data_loader.py` | Evan Madrid | Recording files → chronological `(datetime, ndarray)` stream |
| `src/analysis.py` | Taylor Terry | Selected bearing channel → features → degradation/health result |
| `src/visualization.py` | Ioaniss Magkaniotis | Single-bearing result → saved figures |
| `src/main.py` | Taylor, integration | Connect all modules after implementation |

Start with [shared contracts](docs/INTERFACES.md) and
[team setup and Git commands](docs/TEAM_HANDOFF.md).
`src/examples.py` contains synthetic history/results so plotting and analysis
development can begin independently. Function stubs raise `NotImplementedError`
until their owners implement them.

Branches: Evan uses `feature/data-loader`, Taylor uses `feature/bearing-analysis`,
and Ioaniss uses `feature/visualization`. Open pull requests into `main`.
GitHub Issues track each assignment's acceptance criteria.

## Project layout

```text
data/                 Local raw recordings (ignored)
src/                  Module interfaces, entry point, synthetic fixtures
tests/                Setup smoke tests and future module tests
outputs/              Generated figures (ignored)
docs/INTERFACES.md     Shared input/output contracts
docs/TEAM_HANDOFF.md   Owners, commands, workflow, and handoff
requirements.txt      Runtime and test dependencies
pyproject.toml        Python requirement and Pytest configuration
```

## Schedule

| Milestone | Date (2026) |
| --- | --- |
| First working module versions (target) | November 29 |
| Individual code/tests and pull requests | December 5 |
| Integration complete | December 10 |
| Evan's 3–4-minute demonstration video | December 13 |
| Group final review | December 15 |
| Final submission | December 16 |

These dates reflect the team's planning chat. Confirm official submission
requirements against the course page before submitting.

## Assignment checklist

Implementation items remain unchecked until completed and verified. The final
team review should link each item to its code, tests, or submitted artifact.

- [ ] At least two related classes
- [ ] At least two meaningful implemented functions
- [ ] Two exception-handling scenarios (planned: missing data and invalid content)
- [ ] At least two meaningful Pytest tests of project functionality (starter smoke tests exist)
- [ ] Overloaded `__str__()` and one other meaningful operator
- [ ] List comprehension used meaningfully in project functionality
- [ ] `pathlib` used in data/output handling
- [ ] Generator used for chronological dataset loading
- [ ] `enumerate()` used meaningfully
- [x] Public GitHub repository
- [x] Detailed starter README and module/team documentation
- [ ] 3–4-minute demonstration video (add final link here)

## Final deliverable

The finished application should load Test 2 recordings, compute features for
explicitly identified bearing channels, document threshold calibration, and
save degradation plots and health summaries. Add the final run instructions,
results, limitations, test coverage, dataset attribution, and video link here
when those components are implemented and reviewed.
