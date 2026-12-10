import pandas as pd

def clean_collision_dates(df):
	"""
	Parses Date column into datetime objects, drops rows with missing dates, 
	and changes certain column types to integers.

	Input:
	df : pd.DataFrame
		Raw collisions DataFrame

	Output:
	pd.DataFrame
		Cleaned copy of the inputted DataFrame with valid datetime 'Date' values
		and integer calendar columns.
	"""
	clean = df.copy()
	clean["Date"] = pd.to_datetime(clean["Date"])
	clean = clean.dropna(subset=["Date"])

	for col in ["Month", "Year", "Day of Week", "Hour"]:
		if col in clean.columns:
		    clean[col] = clean[col].astype("Int64")

	return clean


def flag_ped_bike_collisions(df):
	"""
	Add boolean columns indicating whether each collision involved a pedestrian,
	a bicycle, or either based on 'Involved Objects' and 'Party at Fault'

	Input:
	df : pd.DataFrame
		Collisions DataFrame containing 'Involved Objects' and 'Party at Fault'

	Output:
	pd.DataFrame
		Copy of DataFrame with boolean columns 'has_pedestrian', 'has_bicycle',
		and 'is_ped_or_bike'
	"""
	flagged = df.copy()
	involved = flagged["Involved Objects"].fillna("").str.lower()
	fault = flagged["Party at Fault"].fillna("").str.lower()

	flagged["has_pedestrian"] = involved.str.contains(r"\bpedestrian\b", regex=True) | (fault == "pedestrian")
	flagged["has_bicycle"] = involved.str.contains(r"\bbicycle\b|\bbicyclist\b", regex=True) | (fault == "bicyclist")
	flagged["is_ped_or_bike"] = flagged["has_pedestrian"] | flagged["has_bicycle"]

	return flagged


def add_semester_indicator(df, semester_windows):
	"""
	Add boolean column 'is_semester' indicating whether the collision's 'Date'
	falls within a semester window

	Inputs:
	df : pd.DataFrame
		Collisions DataFrame with a datetime 'Date' column
	semester_windows: list of tuple of (str, str)
		List of (start_date, end_date) strings in 'YYYY-MM-DD' format defining
		inclusive semester periods

	Ouput:
	pd.DataFrame
		Copy of the DataFrame with boolean 'is_semester' column
	"""
	labeled = df.copy()
	dates = pd.to_datetime(labeled["Date"])
	intervals = pd.IntervalIndex.from_tuples(
		[(pd.Timestamp(start), pd.Timestamp(end)) for start, end in semester_windows],
		closed="both",
	)
	labeled["is_semester"] = dates.apply(lambda d: intervals.contains(d).any())
	return labeled