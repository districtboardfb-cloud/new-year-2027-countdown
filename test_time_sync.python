
import time
from time_sync import TimeSync

clock = TimeSync("Asia/Dhaka")

print("Synchronizing with online time service...")

clock.sync()

for i in range(10):
    current = clock.get_time()
    status = clock.get_sync_status()

    print(
        current.strftime("%Y-%m-%d %H:%M:%S"),
        "| Synced:", status["synced"],
        "| Syncing:", status["syncing"],
        "| Error:", status["error"]
    )

    time.sleep(1)
