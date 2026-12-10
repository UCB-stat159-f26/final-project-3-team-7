import pandas as pd

Local_tzone = "America/Los_Angeles"

#Standardize column names 
def rename_columns(table):
    table = table.copy()
    table.columns = (table.columns.str.replace("\ufeff", "", regex=False)
        .str.strip()
        .str.lower()
        .str.replace(r"[\s_]+", "_", regex=True)
        .str.replace("createdatetime", "create_datetime")
    )
    return table

#load raw data from csv file
def load_raw_file(path, source_label):
    table = pd.read_csv(path, dtype=str, encoding="utf-8-sig")
    table = table.loc[:, ~table.columns.str.startswith("Unnamed")]
    table = rename_columns(table).drop(columns=["objectid"], errors="ignore")
    table["source_file"] = source_label
    return table

#parse the datetime column to a timezone-aware datetime object
def parse_times(table, col="create_datetime", tz=Local_tzone):
    new_table = table.copy()
    new_table[col] = pd.to_datetime(new_table[col], utc=True, errors="coerce",
                                   format="mixed").dt.tz_convert(tz)
    return new_table


#make one row per incident number, preferring rows with timestamps and from the preferred source file
def one_row_per_incidents(table, id_col="incident_number", prefer="new"):
    table = table.copy()
    table = table.dropna(subset=[id_col])
    table["has_timestamp"] = table["new_datetime"].notna()
    table["preferred"] = table["source_file"] == prefer
    table = table.sort_values(["has_timestamp", "preferred"], ascending=False)
    table = table.drop_duplicates(subset=id_col, keep="first")
    table = table.drop(columns=["has_timestamp", "preferred"])
    table = table.reset_index(drop=True)
    return table