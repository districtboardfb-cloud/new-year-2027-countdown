
from datetime import datetime
from zoneinfo import ZoneInfo
from tzlocal import get_localzone_name
import pytz


def get_default_timezone():
    """Detect the computer's local IANA timezone."""
    try:
        return get_localzone_name()
    except Exception:
        return "Asia/Dhaka"


def get_countries():
    """Return available countries."""
    countries = []

    for code, name in pytz.country_names.items():
        if code and code in pytz.country_timezones:
            countries.append((name, code))

    return sorted(countries, key=lambda item: item[0])


def get_timezones(country_code):
    """Return timezone identifiers for a country."""
    return pytz.country_timezones.get(country_code, [])


def get_current_time(timezone_name):
    """Get the current time in a selected timezone."""
    return datetime.now(ZoneInfo(timezone_name))


def get_new_year_target(timezone_name):
    """Get the next New Year target for the selected timezone."""
    now = get_current_time(timezone_name)

    target_year = now.year if (
        now.month == 1 and now.day == 1 and now.hour == 0
    ) else now.year + 1

    target = datetime(
        target_year, 1, 1, 0, 0, 0,
        tzinfo=ZoneInfo(timezone_name)
    )

    if now >= target:
        target = datetime(
            now.year + 1, 1, 1, 0, 0, 0,
            tzinfo=ZoneInfo(timezone_name)
        )

    return target
