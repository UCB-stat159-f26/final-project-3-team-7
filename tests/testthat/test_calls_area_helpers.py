import pandas as pd
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "analysis-04" / "scripts"))
from service_func import rename_columns, load_raw_file, parse_times, one_row_per_incidents


def test_rename_column():
    orig_table = pd.DataFrame(columns=["Incident Number", "Call_Type", "CreateDatetime"])
    changed = rename_columns(orig_table)
    assert list(changed.columns) == ["incident_number", "call_type", "create_datetime"]


def test_load_raw_file(tmp_path):
    test_csv = tmp_path / "test.csv"
    test_csv.write_text("Incident Number,ZIP Code,ObjectId\nA1,94704,1\n")
    changed = load_raw_file(test_csv, "old")
    assert changed["zip_code"].iloc[0] == "94704"
    assert "objectid" not in changed.columns
    assert changed["source_file"].iloc[0] == "old"


def test_parse_times():
    test_table = pd.DataFrame({"create_datetime": ["2026/12/05 13:31:03+00", "not a date"]})
    changed = parse_times(test_table)
    assert changed["create_datetime"].dt.hour.iloc[0] == 5
    assert pd.isna(changed["create_datetime"].iloc[1])


def test_one_row_per_incidents():
    test_table = pd.DataFrame({
        "incident_number": ["A", "A", "B", "B"],
        "create_datetime": pd.to_datetime(["2021-01-01", "2021-01-01", None, "2021-02-01"]),
        "source_file": ["old", "new", "new", "old"],
    })
    changed = one_row_per_incidents(test_table)
    assert len(changed) == 2
    assert changed.set_index("incident_number").loc["A", "source_file"] == "new"
    assert changed.set_index("incident_number").loc["B", "source_file"] == "old"