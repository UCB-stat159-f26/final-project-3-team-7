"""Helper functions for the BPD Stop Data analysis (time of day and academic calendar).

Questions:
    1. How does the frequency of police stops vary by time of day and day of the week?
    2. How does the mix of vehicle, bicycle, and pedestrian stops differ between
       academic semesters and summer breaks?
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

# UC Berkeley semesters: first day of instruction through last day of finals.
# Source: Office of the Registrar academic calendars (registrar.berkeley.edu).
BERKELEY_SEMESTERS = [
    ("Spring 2024", "2024-01-16", "2024-05-10"),
    ("Fall 2024", "2024-08-28", "2024-12-20"),
    ("Spring 2025", "2025-01-21", "2025-05-16"),
    ("Fall 2025", "2025-08-27", "2025-12-19"),
    ("Spring 2026", "2026-01-20", "2026-05-15"),
    ("Fall 2026", "2026-08-26", "2026-12-18"),
]

STOP_TYPE_MAP = {"vehicular": "Vehicle", "vehicle": "Vehicle",
                 "pedestrian": "Pedestrian", "bicycle": "Bicycle"}


def load_stops(path, date_col="StopDate", time_col="StopTime", id_col="LEA_Record_ID"):
    """Read the BPD stop CSV and return one row per stop with a parsed timestamp.

    The raw file has one row per person stopped, so a stop with two people
    appears twice. Counting stops needs one row per stop ID.

    Parameters
    ----------
    path : str or pathlib.Path
        Path to the stop data CSV.
    date_col : str
        Column with the local stop date (format MM/DD/YYYY).
    time_col : str
        Column with the local stop time (e.g. "14:35" or "14:35:00").
    id_col : str
        Column that identifies a single stop.

    Returns
    -------
    pandas.DataFrame
        One row per stop, with a new ``stop_datetime`` column (datetime64).
        Rows whose date or time cannot be parsed are dropped.

    Raises
    ------
    KeyError
        If any of the named columns is missing (the message lists close matches).
    """
    df = pd.read_csv(path, low_memory=False)
    for col in (date_col, time_col, id_col):
        if col not in df.columns:
            hints = [c for c in df.columns if any(k in c.lower() for k in ("date", "time", "id"))]
            raise KeyError(f"Column '{col}' not found. Candidates: {hints}")
    df = df.drop_duplicates(subset=id_col).copy()
    stamp = df[date_col].astype(str).str.split().str[0] + " " + df[time_col].astype(str)
    df["stop_datetime"] = pd.to_datetime(stamp, errors="coerce", format="mixed")
    return df.dropna(subset=["stop_datetime"]).reset_index(drop=True)


def add_time_features(df, datetime_col="stop_datetime"):
    """Add hour, weekday, and date columns derived from a timestamp.

    Parameters
    ----------
    df : pandas.DataFrame
        Data with a datetime column.
    datetime_col : str
        Name of the datetime column.

    Returns
    -------
    pandas.DataFrame
        Copy of ``df`` with ``hour`` (int 0-23), ``weekday`` (ordered
        categorical, Monday first), and ``date`` (datetime64, midnight) added.
    """
    out = df.copy()
    ts = pd.to_datetime(out[datetime_col])
    out["hour"] = ts.dt.hour
    out["weekday"] = pd.Categorical(ts.dt.day_name(), categories=WEEKDAYS, ordered=True)
    out["date"] = ts.dt.normalize()
    return out


def hourly_weekday_rates(df, start=None, end=None):
    """Average number of stops in each (weekday, hour) slot.

    Raw counts are divided by how many times each weekday occurs in the
    date range, so a weekday that appears more often is not over-counted.

    Parameters
    ----------
    df : pandas.DataFrame
        Output of ``add_time_features``.
    start, end : str or pandas.Timestamp, optional
        Date range used to count weekday occurrences. Defaults to the
        first and last dates in ``df``.

    Returns
    -------
    pandas.DataFrame
        7 x 24 table (rows Monday..Sunday, columns hours 0..23) of average
        stops per slot.
    """
    start = pd.Timestamp(start) if start is not None else df["date"].min()
    end = pd.Timestamp(end) if end is not None else df["date"].max()
    days = pd.date_range(start, end, freq="D")
    n_weekdays = pd.Series(days.day_name()).value_counts().reindex(WEEKDAYS, fill_value=0)

    counts = (df.groupby(["weekday", "hour"], observed=False).size()
                .unstack(fill_value=0)
                .reindex(index=WEEKDAYS, columns=range(24), fill_value=0))
    return counts.div(n_weekdays.replace(0, np.nan), axis=0)


def label_academic_period(dates, semesters=BERKELEY_SEMESTERS):
    """Label each date as a semester day, summer break, or winter break.

    Parameters
    ----------
    dates : array-like of datetime
        Dates to label.
    semesters : list of (name, start, end) tuples
        Semester windows, inclusive, in date order.

    Returns
    -------
    pandas.Series
        One of "Semester", "Summer break", "Winter break", or
        "Outside calendar" for dates before the first or after the last
        semester listed.
    """
    d = pd.Series(pd.to_datetime(dates)).dt.normalize()
    labels = pd.Series("Outside calendar", index=d.index, dtype=object)
    windows = [(pd.Timestamp(s), pd.Timestamp(e), name) for name, s, e in semesters]

    for start, end, _ in windows:
        labels[(d >= start) & (d <= end)] = "Semester"
    for (_, prev_end, prev_name), (next_start, _, _) in zip(windows, windows[1:]):
        gap = (d > prev_end) & (d < next_start)
        labels[gap] = "Summer break" if prev_name.startswith("Spring") else "Winter break"
    return labels


def stop_type_table(df, period_col="period", type_col="TypeOfStopDesc"):
    """Count stops by period and stop type, using short type labels.

    Parameters
    ----------
    df : pandas.DataFrame
        One row per stop.
    period_col : str
        Column with the period label (e.g. from ``label_academic_period``).
    type_col : str
        Column with the raw stop type, e.g. "Vehicular Stop".

    Returns
    -------
    pandas.DataFrame
        Counts with periods as rows and Vehicle / Pedestrian / Bicycle as
        columns. Unrecognized types are dropped.
    """
    first_word = df[type_col].astype(str).str.split().str[0].str.lower()
    short = first_word.map(STOP_TYPE_MAP)
    table = pd.crosstab(df[period_col], short)
    cols = [c for c in ["Vehicle", "Pedestrian", "Bicycle"] if c in table.columns]
    return table[cols]


def chi_square_independence(table):
    """Chi-square test of independence on a contingency table, plus Cramer's V.

    Parameters
    ----------
    table : pandas.DataFrame
        Counts (rows = groups, columns = categories). Needs at least 2 rows
        and 2 columns.

    Returns
    -------
    dict
        ``chi2`` (float), ``dof`` (int), ``p_value`` (float),
        ``cramers_v`` (float, 0 = no association, 1 = perfect), and
        ``min_expected`` (float; the test is unreliable if this is below 5).
    """
    chi2, p, dof, expected = stats.chi2_contingency(table.to_numpy())
    n = table.to_numpy().sum()
    k = min(table.shape) - 1
    return {"chi2": float(chi2), "dof": int(dof), "p_value": float(p),
            "cramers_v": float(np.sqrt(chi2 / (n * k))),
            "min_expected": float(expected.min())}


def plot_weekday_hour_heatmap(rates, path=None, title="Average stops per hour"):
    """Draw a weekday-by-hour heatmap and optionally save it.

    Parameters
    ----------
    rates : pandas.DataFrame
        Output of ``hourly_weekday_rates`` (7 rows x 24 columns).
    path : str or pathlib.Path, optional
        Where to save the figure (PNG). Parent folders are created.
    title : str
        Plot title.

    Returns
    -------
    matplotlib.figure.Figure
    """
    fig, ax = plt.subplots(figsize=(11, 3.8))
    im = ax.imshow(rates.to_numpy(), aspect="auto", cmap="Blues")
    ax.set_xticks(range(24), [f"{h:02d}" for h in range(24)])
    ax.set_yticks(range(len(rates.index)), rates.index)
    ax.set_xlabel("Hour of day (local time)")
    ax.set_title(title)
    fig.colorbar(im, ax=ax, label="Stops per slot")
    fig.tight_layout()
    if path is not None:
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(path, dpi=150)
    return fig
