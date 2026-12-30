
import tkinter as tk
from settings_window import SettingsWindow

root = tk.Tk()
root.title("Settings Test")
root.geometry("400x200")
root.configure(bg="#050711")

def timezone_changed(timezone):
    print("Selected timezone:", timezone)

settings = SettingsWindow(
    root,
    "Asia/Dhaka",
    timezone_changed
)

tk.Button(
    root,
    text="OPEN SETTINGS",
    command=settings.open
).pack(pady=70)

root.mainloop()
