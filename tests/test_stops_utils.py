"""Tests for code/stops_utils.py. Run from the repo root with: pytest tests/"""

import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "code"))
import stops_utils as su  # noqa: E402


@pytest.fixture
def raw_csv(tmp_path):
    df = pd.DataFrame({
        "LEA_Record_ID": [1, 1, 2, 3, 4],          # stop 1 has two people
        "StopDate": ["01/22/2024", "01/22/2024", "06/15/2024", "12/25/2024", "bad"],
        "StopTime": ["08:15", "08:15", "23:59:00", "00:05", "10:00"],
        "TypeOfStopDesc": ["Vehicular Stop", "Vehicular Stop", "Bicycle Stop",
                           "Pedestrian Stop", "Vehicular Stop"],
    })
    path = tmp_path / "stops.csv"
    df.to_csv(path, index=False)
    return path


def test_load_stops_dedupes_and_parses(raw_csv):
    df = su.load_stops(raw_csv)
    assert len(df) == 3                       # duplicate removed, bad date dropped
    assert df["stop_datetime"].iloc[1] == pd.Timestamp("2024-06-15 23:59:00")


def test_load_stops_missing_column(raw_csv):
    with pytest.raises(KeyError, match="Candidates"):
        su.load_stops(raw_csv, time_col="NotAColumn")


def test_add_time_features():
    df = pd.DataFrame({"stop_datetime": pd.to_datetime(["2024-01-22 08:15", "2024-01-28 23:00"])})
    out = su.add_time_features(df)
    assert out["hour"].tolist() == [8, 23]
    assert out["weekday"].tolist() == ["Monday", "Sunday"]
    assert out["weekday"].cat.categories[0] == "Monday"
    assert "hour" not in df.columns           # input not modified


def test_hourly_weekday_rates_divides_by_weekday_count():
    # Two Mondays in range, two stops on Mondays at 9am -> rate 1.0
    df = su.add_time_features(pd.DataFrame({"stop_datetime": pd.to_datetime(
        ["2024-01-01 09:00", "2024-01-08 09:30"])}))
    rates = su.hourly_weekday_rates(df, start="2024-01-01", end="2024-01-14")
    assert rates.shape == (7, 24)
    assert rates.loc["Monday", 9] == 1.0
    assert rates.loc["Tuesday", 9] == 0.0


def test_label_academic_period():
    dates = ["2024-01-01", "2024-02-01", "2024-07-04", "2024-12-25", "2027-03-01"]
    labels = su.label_academic_period(dates).tolist()
    assert labels == ["Outside calendar", "Semester", "Summer break",
                      "Winter break", "Outside calendar"]


def test_label_academic_period_boundaries_inclusive():
    labels = su.label_academic_period(["2024-05-10", "2024-05-11"]).tolist()
    assert labels == ["Semester", "Summer break"]


def test_stop_type_table():
    df = pd.DataFrame({
        "period": ["Semester", "Semester", "Summer break", "Summer break"],
        "TypeOfStopDesc": ["Vehicular Stop", "Bicycle Stop", "Pedestrian Stop", "Unknown"],
    })
    table = su.stop_type_table(df)
    assert list(table.columns) == ["Vehicle", "Pedestrian", "Bicycle"]
    assert table.loc["Semester", "Vehicle"] == 1
    assert table.to_numpy().sum() == 3        # "Unknown" dropped


def test_chi_square_independence():
    same = pd.DataFrame([[50, 50], [50, 50]])
    res = su.chi_square_independence(same)
    assert res["p_value"] == pytest.approx(1.0)
    assert res["cramers_v"] == pytest.approx(0.0)

    different = pd.DataFrame([[90, 10], [10, 90]])
    res = su.chi_square_independence(different)
    assert res["p_value"] < 0.001
    assert res["cramers_v"] > 0.5


def test_plot_saves_file(tmp_path):
    rates = pd.DataFrame(1.0, index=su.WEEKDAYS, columns=range(24))
    out = tmp_path / "figs" / "heat.png"
    su.plot_weekday_hour_heatmap(rates, path=out)
    assert out.exists()
