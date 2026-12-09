import sys
import pandas as pd

sys.path.append("src")
from collisions_helpers import (
	clean_collision_dates,
	flag_ped_bike_collisions,
	add_semester_indicator,
)


def test_clean_collision_dates():
	df = pd.DataFrame({
		"Date": ["2022-01-01", None],
		"Month": [1.0, None],
	    "Year": [2022.0, None],
        "Day of Week": [6.0, None],
        "Hour": [19.0, None],
    })
	out = clean_collision_dates(df)
	assert len(out) == 1
	assert pd.api.types.is_datetime64_any_dtype(out["Date"])
	assert out["Hour"].iloc[0] == 19


def test_flag_ped_bike_collisions():
    df = pd.DataFrame({
        "Involved Objects": ["1 Car, 1 Pedestrian", "1 Bicycle, 1 Car", "2 Car"],
        "Party at Fault": ["Driver", "Driver", "Driver"],
    })
    out = flag_ped_bike_collisions(df)
    assert list(out["has_pedestrian"]) == [True, False, False]
    assert list(out["has_bicycle"]) == [False, True, False]
    assert list(out["is_ped_or_bike"]) == [True, True, False]


def test_add_semester_indicator():
    df = pd.DataFrame({"Date": pd.to_datetime(["2022-09-15", "2022-07-04"])})
    windows = [("2022-08-24", "2022-12-16")]
    out = add_semester_indicator(df, windows)
    assert list(out["is_semester"]) == [True, False]