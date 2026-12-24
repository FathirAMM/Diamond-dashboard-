# 💎 Diamond Dataset Dashboard

An interactive dark-theme dashboard for the classic **diamonds** dataset (~54,000 diamonds),
built with Dash and Bootstrap. My 3rd-year university project, now runnable as a normal app.

![Dashboard screenshot](https://github.com/FathirAMM/Diamond-dashboard-/assets/80596152/fa665abf-1bcf-4a93-8f4b-e45e7bac52f6)

## Features

- Filter by **color**, **cut** and **clarity** (any combination)
- Total count plus minimum, maximum and median price for the current filter
- Bar chart of color, cut or clarity (your current pick is highlighted)
- Price against size (x, y, z) and against carat, depth and table
- Box plot of any numeric column, following the filters
- Correlation heatmap of the numeric features
- **View dataset** page: sortable and filterable table, 25 rows per page

## Run it

```bash
git clone https://github.com/FathirAMM/Diamond-dashboard-.git
cd Diamond-dashboard-
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python app.py          # open http://127.0.0.1:8050
```

## Data cleaning

Rows are removed when x, y or z is 0, y ≥ 20, z ≥ 10, depth is outside 50–75, or table
is outside 45–80. These are physically impossible or extreme measurements. 53,908 rows remain.

## Files

```
app.py               The dashboard
diamond_data.py      Cleaning, filtering, counts, summaries (tested)
diamonds.csv         The data
Group 04_...ipynb    Original notebook version
tests/               Unit tests
```

## Tests

```bash
python -m unittest discover -s tests -v
```
