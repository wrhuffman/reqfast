import pandas as pd
from datetime import datetime
from pytz import timezone


def configure_pandas_display():
    pd.set_option("display.max_rows", 5000)
    pd.set_option("display.max_columns", 1000)
    pd.set_option("display.width", 1000)
    pd.set_option("display.float_format", lambda x: f"{x:.10f}")


def find_row_at_time(
    df: pd.DataFrame, symbol: str, dt: datetime, time_field="datetime_est"
):
    # Ensure the input datetime is timezone-aware, assuming US/Eastern if naive
    if dt.tzinfo is None or dt.tzinfo.utcoffset(dt) is None:
        eastern = timezone("US/Eastern")
        dt = eastern.localize(dt)

    # # Convert the dataframe's datetime column to be timezone-aware in US/Eastern
    # # Make sure the column to convert is specified using the time_field parameter
    # df[time_field] = pd.to_datetime(df[time_field], utc=True).dt.tz_convert(
    #     "US/Eastern"
    # )
    df["datetime_est"] = pd.to_datetime(df["datetime_est"])

    # Filter rows matching the year, month, day, hour, and minute of the input datetime
    matching_rows = df[
        (df[time_field].dt.year == dt.year)
        & (df[time_field].dt.month == dt.month)
        & (df[time_field].dt.day == dt.day)
        & (df[time_field].dt.hour == dt.hour)
        & (df[time_field].dt.minute == dt.minute)
        & (df["symbol"] == symbol)
    ]

    # Attempt to return the first row if there is one, else return None
    try:
        # Keep the original index in a column to return it
        matching_rows = matching_rows.reset_index()
        return matching_rows.iloc[0]["index"], matching_rows.iloc[0]
    except IndexError:
        return None, None


def ffill(df: pd.DataFrame, return_copy=True) -> pd.DataFrame:

    if return_copy:

        df_copy = df.copy()

        # Set the index to start_time for resampling
        df_copy.set_index("start_time", inplace=True)

        # Resample to minute frequency and forward fill missing values
        df_copy = df_copy.resample("1T").ffill()

        df_copy = df_copy.reset_index()

        return df_copy

    else:

        # Set the index to start_time for resampling
        df.set_index("start_time", inplace=True)

        # Resample to minute frequency and forward fill missing values
        df = df.resample("1T").ffill()

        df = df.reset_index()

        return df
