
import requests
import threading
import time
from datetime import datetime, timezone, timedelta
from zoneinfo import ZoneInfo
from urllib.parse import quote


class TimeSync:
    def __init__(self, timezone_name="Asia/Dhaka"):
        self.timezone_name = timezone_name

        self.synced_utc = None
        self.sync_monotonic = None

        self.last_sync_success = False
        self.last_sync_error = None

        self.sync_interval = 3600
        self.api_base = "https://utctime.app/api/now/"

        self.lock = threading.Lock()
        self.syncing = False

    def set_timezone(self, timezone_name):
        with self.lock:
            self.timezone_name = timezone_name

        self.sync()

    def sync(self):
        with self.lock:
            if self.syncing:
                return
            self.syncing = True
            timezone_name = self.timezone_name

        def worker():
            try:
                url = self.api_base + quote(timezone_name, safe="/")

                started = time.monotonic()

                response = requests.get(
                    url,
                    timeout=10,
                    headers={"Accept": "application/json"}
                )

                received = time.monotonic()
                response.raise_for_status()

                data = response.json()

                # Use the UTC timestamp supplied by the server.
                server_utc = datetime.fromisoformat(
                    data["utc_iso"].replace("Z", "+00:00")
                ).astimezone(timezone.utc)

                # Estimate the server time at the midpoint of the request.
                round_trip = received - started
                estimated_utc = server_utc + timedelta(
                    seconds=round_trip / 2
                )

                with self.lock:
                    # Ignore a response for an old timezone.
                    if timezone_name == self.timezone_name:
                        self.synced_utc = estimated_utc
                        self.sync_monotonic = received
                        self.last_sync_success = True
                        self.last_sync_error = None

            except Exception as error:
                with self.lock:
                    self.last_sync_success = False
                    self.last_sync_error = str(error)

            finally:
                with self.lock:
                    self.syncing = False

        threading.Thread(
            target=worker,
            daemon=True
        ).start()

    def get_time(self):
        with self.lock:
            timezone_name = self.timezone_name

            if self.synced_utc and self.sync_monotonic is not None:
                elapsed = time.monotonic() - self.sync_monotonic
                current_utc = (
                    self.synced_utc + timedelta(seconds=elapsed)
                )
            else:
                current_utc = datetime.now(timezone.utc)

        return current_utc.astimezone(ZoneInfo(timezone_name))

    def get_sync_status(self):
        with self.lock:
            return {
                "synced": self.last_sync_success,
                "error": self.last_sync_error,
                "syncing": self.syncing
            }
