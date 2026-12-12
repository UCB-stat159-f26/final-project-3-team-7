# Berkeley Police Data and the Academic Calendar

STAT 159 Fall 2026 · Team 7

[![Binder](https://mybinder.org/badge_logo.svg)](https://mybinder.org/v2/gh/UCB-stat159-f26/final-project-3-team-7/HEAD)

## About

Our main focus was to look at Berkeley police activities during the semester, summer, move-in week, and football game days. In our analysis, we compared calls for service, crime cases, police stops, and collisions across different time and areas.


- [`main-report.ipynb`](main-report.ipynb): main report
- [`analysis-01`](analysis-01) through [`analysis-08`](analysis-08): cleaning and analysis notebooks
- [`contributions.md`](contributions.md): team contributions and reflections
- [`LICENSE`](LICENSE): code and content licenses

## How To Run It

One simple way is to click the Binder badge.

To run locally, install Conda and make, then run:

```bash
git clone https://github.com/UCB-stat159-f26/final-project-3-team-7.git
cd final-project-3-team-7
make env
make all
```

`make env` creates or updates the Conda environment. `make all` runs the tests and the analysis notebooks.

Useful commands:

```bash
make test   # Run Python and R tests
make site   # Build the MyST website
make clean  # Remove generated files
```

Open `main-report.ipynb` to read the final results.

## Data

Data comes from the [Berkeley Police Transparency Hub](https://bpd-transparency-initiative-berkeleypd.hub.arcgis.com/search). Raw and cleaned files are stored in `data/` and each analysis folder.

## Tests

Python and R tests are stored in [`tests/`](tests/).
