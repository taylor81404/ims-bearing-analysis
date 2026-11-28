# Team handoff

Repository: https://github.com/taylor81404/ims-bearing-analysis

The repository currently provides interfaces, synthetic fixtures, and setup
smoke tests. The loader, analysis, plotting, and final integration are not yet
implemented. Everyone starts from the same scaffold and shared contracts in
[INTERFACES.md](INTERFACES.md).

## Owners and deadlines (2026)

| Person | Branch | Deliverables |
| --- | --- | --- |
| Evan Madrid | `feature/data-loader` | Loader, validation, timestamps, chronological generator, loader tests by December 5; record/edit/upload the 3–4-minute demo by December 13 |
| Taylor Terry | `feature/bearing-analysis` | Features, calibrated thresholds, degradation detection, classification, maintenance recommendations by December 5; integrate by December 10; finalize and submit by December 16 |
| Ioaniss Magkaniotis | `feature/visualization` | Headless Matplotlib plots, health summaries, Pytest coverage, README/documentation by December 5 |

Aim for initial working versions by November 29, final group review December 15,
and final submission December 16. These dates come from the project planning chat;
check the course submission page for the authoritative deadline.

## Get started

Accept the GitHub collaborator invitation first, then:

```bash
git clone https://github.com/taylor81404/ims-bearing-analysis.git
cd ims-bearing-analysis
git fetch origin
```

Switch to your own branch (run just the applicable command):

```bash
# Evan
git switch feature/data-loader
# Taylor
git switch feature/bearing-analysis
# Ioaniss
git switch feature/visualization
```

Create an environment using Python 3.11 or newer:

```bash
python3 --version
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m src.main
python -m pytest
```

On Windows use `py -3.11 -m venv .venv` and `.venv\Scripts\Activate.ps1`.
If `python3` is older than 3.11, select a newer installed interpreter explicitly.

## Work, test, and open a pull request

Keep changes focused on your module and its tests. Discuss interface changes
before implementing them. Bring in shared updates when needed:

```bash
git fetch origin
git merge origin/main
python -m pytest
git status
```

Stage your changed files explicitly. For Evan, for example:

```bash
git add src/data_loader.py tests/test_loader.py
git commit -m "Implement chronological IMS Test 2 loader"
git push -u origin HEAD
gh pr create --base main --fill
```

Without GitHub CLI, open the repository in a browser and use **Compare & pull
request** after pushing. Include the tests you ran and link your assignment issue
with `Closes #<issue-number>`. Taylor reviews and integrates PRs into `main`.
No restrictive branch rules are imposed; use PR review as the team convention.
One approving review can be added later if the group wants it.

## Independent development

- Evan: create temporary recording files in tests, verify Test 2's actual format,
  and stream `(datetime, ndarray)` pairs. Keep the raw dataset out of Git.
- Taylor: develop with generated vibration arrays and the synthetic history.
  Specify baseline/calibration and the planned related classes/operators.
- Ioaniss: use a copy of `src.examples.SYNTHETIC_RESULTS` immediately, without
  waiting for the algorithm. Clearly label synthetic data in development plots.

## Final review

Replace the starter entry point with the integrated workflow, add meaningful
module tests and exception handling, verify every README checklist item, and
record a 3–4-minute demo showing real input, results, and tests. Add the final
video link and reproducible run commands to README before submission.

## Message Taylor can send the team

> The project repo is https://github.com/taylor81404/ims-bearing-analysis.
> Accept your collaborator invitation, clone it, and read docs/TEAM_HANDOFF.md
> and docs/INTERFACES.md. Evan uses feature/data-loader; Ioaniss uses
> feature/visualization. The function interfaces and synthetic result examples
> are ready so you can work independently. Finish your code/tests and open a PR
> into main by December 5. Evan also owns the 3–4-minute demo due December 13.
