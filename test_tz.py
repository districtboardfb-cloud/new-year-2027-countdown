
from tz_manager import (
    get_default_timezone,
    get_countries,
    get_timezones,
    get_current_time,
    get_new_year_target
)

print("Detected timezone:", get_default_timezone())

print("\nBangladesh timezones:")
print(get_timezones("BD"))

print("\nCurrent time in Dhaka:")
print(get_current_time("Asia/Dhaka"))

print("\nNew Year target in Dhaka:")
print(get_new_year_target("Asia/Dhaka"))

print("\nAvailable countries:", len(get_countries()))
