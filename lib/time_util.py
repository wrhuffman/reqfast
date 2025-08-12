import calendar
from datetime import time
from datetime import datetime, timedelta
import pytz
from pytz import timezone
from pprint import pprint


market_open = time(hour=9, minute=30, tzinfo=pytz.timezone("US/Eastern"))
market_close = time(hour=16, minute=0, tzinfo=pytz.timezone("US/Eastern"))


def us_eastern_to_unix_timestamp(dt: datetime) -> int:
    """
    Converts a timezone-aware datetime in US Eastern time to a Unix timestamp as an integer.

    Args:
        dt (datetime): A timezone-aware datetime object in US Eastern time.

    Returns:
        int: Unix timestamp (seconds since epoch).
    """
    if dt.tzinfo is None or dt.tzinfo.utcoffset(dt) is None:
        raise ValueError("Input datetime must be timezone-aware")

    eastern_tz = pytz.timezone("America/New_York")
    if dt.tzinfo != eastern_tz:
        dt = dt.astimezone(eastern_tz)

    utc_dt = dt.astimezone(pytz.UTC)
    return int(utc_dt.timestamp())


def unix_timestamp_to_us_eastern(unix_seconds: int) -> datetime:
    """Converts a unix timestamp in seconds to a timezone aware datetime in us eastern."""
    eastern_tz = pytz.timezone("America/New_York")
    return datetime.fromtimestamp(unix_seconds, tz=pytz.UTC).astimezone(eastern_tz)


def unix_timestamp_ms_to_us_eastern(milliseconds):
    # Convert milliseconds to seconds
    seconds = milliseconds / 1000.0
    # Create a timezone-naive datetime object from the epoch timestamp
    naive_utc_datetime = datetime.utcfromtimestamp(seconds)
    # Define the UTC timezone
    utc_timezone = pytz.utc
    # Define the US Eastern timezone
    eastern_timezone = pytz.timezone("US/Eastern")

    # Localize the naive datetime to UTC
    localized_utc_datetime = utc_timezone.localize(naive_utc_datetime)

    # Convert the localized UTC datetime to US Eastern time
    eastern_datetime = localized_utc_datetime.astimezone(eastern_timezone)

    # # Remove microseconds and tzinfo
    # eastern_datetime = eastern_datetime.replace(microsecond=0, tzinfo=None)

    return eastern_datetime


def current_datetime():
    """
    Current datetime in EST
    """
    eastern_tz = pytz.timezone("US/Eastern")
    current_datetime = datetime.now(eastern_tz)
    return current_datetime


def naive_to_est(naive_datetime):
    eastern = pytz.timezone("US/Eastern")
    localized_datetime = eastern.localize(naive_datetime)
    return localized_datetime


def current_time():
    """Current time in EST."""
    return current_datetime().time()


def is_tz_naive(dt):
    return dt.tzinfo is None or dt.tzinfo.utcoffset(dt) is None


def make_est_datetime(year, month, day, hour, minute, second=0):
    """
    Makes a datetime localized to US/Eastern time matching the input year, month, day, hour, minute, second.
    """
    # Create a naive datetime object from the provided parameters
    naive_datetime = datetime(year, month, day, hour, minute, second)

    # Define the US/Eastern timezone using pytz
    eastern_timezone = pytz.timezone("US/Eastern")

    # Localize the naive datetime object to US/Eastern, taking into account DST
    localized_datetime = eastern_timezone.localize(naive_datetime)

    return localized_datetime


def utc_to_est(datetime_utc: datetime):
    # Convert UTC timestamp to US Eastern Time
    eastern = timezone("US/Eastern")
    datetime_eastern = datetime_utc.astimezone(eastern)
    return datetime_eastern


def get_weekdays_in_month(year, month):
    # Create an empty list to store the dates of weekdays
    weekdays = []

    # Get the total number of days in the month
    _, num_days = calendar.monthrange(year, month)

    # Loop through each day of the month
    for day in range(1, num_days + 1):
        # Create a datetime object for each day
        date = datetime(year, month, day)

        # Check if the day is a weekday (Monday=0, Tuesday=1, ..., Sunday=6)
        if date.weekday() < 5:  # Monday to Friday are considered weekdays
            # Add the date to the list of weekdays
            weekdays.append(date)

    return weekdays


def round_to_nearest_minute(dt):
    # Round to nearest minute by adding 30 seconds and then zeroing the seconds and microseconds
    return (dt + timedelta(seconds=30)).replace(second=0, microsecond=0)


def find_midpoint_time(dtA, dtB):
    # Ensure dtA is the earlier datetime
    if dtA > dtB:
        dtA, dtB = dtB, dtA

    # Calculate the midpoint duration
    midpoint_duration = (dtB - dtA) / 2

    # Calculate the midpoint datetime
    midpoint_datetime = dtA + midpoint_duration

    # Round the midpoint datetime to the nearest minute
    return round_to_nearest_minute(midpoint_datetime)


def interpolate_datetimes(start, end, k):
    """
    Interpolates a fraction k of the way between two datetime objects and rounds down to the nearest minute.

    Parameters:
    - start: The starting datetime object.
    - end: The ending datetime object.
    - k: The fraction of the way to interpolate between the start and end datetimes.

    Returns:
    - A datetime object representing the interpolated time, rounded down to the nearest minute.
    """
    # Calculate the difference between the end and start times
    delta = end - start

    # Calculate the interpolated time difference
    interpolated_delta = delta * k

    # Calculate the interpolated datetime
    interpolated_datetime = start + interpolated_delta

    # Round down to the nearest minute
    rounded_datetime = interpolated_datetime.replace(second=0, microsecond=0)

    return rounded_datetime


def est_datetime_to_string(dt: datetime) -> str:
    """
    transforms datetime which is location aware in EST time to a string of the EST date like:
    Wednesday, June 4th, 2024, 6:30 pm
    """
    # Ensure the datetime is in EST
    est = pytz.timezone("US/Eastern")
    if dt.tzinfo is None or dt.tzinfo.utcoffset(dt) is None:
        dt = est.localize(dt)
    else:
        dt = dt.astimezone(est)

    # Format the date and time
    date_str = dt.strftime("%A, %B ") + str(dt.day)

    # Add the ordinal suffix to the day
    if 4 <= dt.day <= 20 or 24 <= dt.day <= 30:
        date_str += "th"
    else:
        suffixes = {1: "st", 2: "nd", 3: "rd"}
        date_str += suffixes.get(dt.day % 10, "th")

    # Add the year and time
    date_str += dt.strftime(", %Y, %I:%M %p")

    return date_str
