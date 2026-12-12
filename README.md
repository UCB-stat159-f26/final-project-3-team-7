# Berkeley Police Data and the Academic Calendar

STAT 159 Fall 2026 · Team 7

[![Binder](https://mybinder.org/badge_logo.svg)](https://mybinder.org/v2/gh/UCB-stat159-f26/final-project-3-team-7/HEAD)

## About

Our main focus was to look at Berkeley police activities during the semester, summer, move-in week, and football game days. In our analysis, we compared calls for service, crime cases, police stops, and collisions across different time and areas.


## Files for our Project

- [`main-report.ipynb`](main-report.ipynb) is the main report.
- [`analysis-01`](analysis-01) through [`analysis-08`](analysis-08) contain the cleaning and analysis notebooks.
- [`contributions.md`](contributions.md) lists team contributions and reflections.
- [`LICENSE`](LICENSE) has the code and content licenses.

## How To Run It

The easiest way is to click the Binder badge above.

To run locally:

```bash
git clone https://github.com/UCB-stat159-f26/final-project-3-team-7.git
cd final-project-3-team-7
jupyter notebook
```

Open `main-report.ipynb`, then run the notebooks in `analysis-*` folders.

## Data

Data comes from the [Berkeley Police Transparency Hub](https://bpd-transparency-initiative-berkeleypd.hub.arcgis.com/search). Raw and cleaned files are stored in `data/` and each analysis folder.

## Tests

Tests for the helper functions are in [`tests/`](tests/).
