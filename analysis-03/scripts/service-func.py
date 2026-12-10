import pandas as pd

Local_tzone = "America/Los_Angeles"

#Standardize column names 
def rename_columns(table):
    """Make the column names match between the old and new files.

    Since the old file uses spaces between words and the new file
    uses underscores between words, this function changes every name to lowercase with underscore between words
    Parameters
    ----------
    table : pd.DataFrame
        The data with its original column names.
    Returns
    -------
    pd.DataFrame
        The data with unified column names.
    """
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
    """Read one calls-for-service CSV file and return a cleaned DataFrame.
    Reads every column as text, removes extra columns with no real data,
    unifies column names, and adds a source label column.

    Parameters
    ----------
    path : str
        Path of CSV file .
    source_label : str
        A label for this file ("old" or "new")

    Returns
    -------
    pd.DataFrame
        The data from that file, cleaned and ready to combine with the other one.
    """
    table = pd.read_csv(path, dtype=str, encoding="utf-8-sig")
    table = table.loc[:, ~table.columns.str.startswith("Unnamed")]
    table = rename_columns(table).drop(columns=["objectid"], errors="ignore")
    table["source_file"] = source_label
    return table

#parse the datetime column to a timezone-aware datetime object
def parse_times(table, col="create_datetime", tz=Local_tzone):
    """Turn the time column into times in Berkeley's time zone.
    Since the old file stores times in Pacific time and the new file stores in UTC,
    this function converts both to Pacific time so the hours can be compared. 
    If times that can't be read, they become empty (NaT).

    Parameters
    ----------
    table : pd.DataFrame
        The data with a time column stored as text.
    col : str
        The name of the time column.
    tz : str
        The time zone to convert to. (Pacific)

    Returns
    -------
    pd.DataFrame
        The data with the time column converted.
    """
    new_table = table.copy()
    new_table[col] = pd.to_datetime(new_table[col], utc=True, errors="coerce",
                                   format="mixed").dt.tz_convert(tz)
    return new_table


#make one row per incident number, preferring rows with timestamps and from the preferred source file
def one_row_per_incidents(table, id_col="incident_number", prefer="new"):
    """Remove repeated incidents so each one appears once.
    There are 2021 calls in both old and new fils. 
    The logic here is to keep the copy that has a time. 
    If both the old and new files have a time, then keep the newer file.

    Parameters
    ----------
    table : pd.DataFrame
        The combined data from both files.
    id_col : str
        The column with the incident number.
    prefer : str
        Which file to keep when there's a tie ("new" or "old").

    Returns
    -------
    pd.DataFrame
        The data with no repeated incidents.
    """
    table = table.copy()
    table = table.dropna(subset=[id_col])
    table["has_timestamp"] = table["create_datetime"].notna()
    table["preferred"] = table["source_file"] == prefer
    table = table.sort_values(["has_timestamp", "preferred"], ascending=False)
    table = table.drop_duplicates(subset=id_col, keep="first")
    table = table.drop(columns=["has_timestamp", "preferred"])
    table = table.reset_index(drop=True)
    return table