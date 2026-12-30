
import tkinter as tk
from tkinter import font
from datetime import datetime
from zoneinfo import ZoneInfo
import os
import sys
import pygame

# ==============================
# CONFIGURATION
# ==============================

TIMEZONE = ZoneInfo("Asia/Dhaka")
TARGET = datetime(2027, 1, 1, 0, 0, 0, tzinfo=TIMEZONE)

BACKGROUND = "#080B14"
WHITE = "#F4F6FF"
MUTED = "#929BB2"
ACCENT = "#75A7FF"
BAR_BG = "#20283A"

# Find alarm.mp3 beside the script or executable
if getattr(sys, "frozen", False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

ALARM_FILE = os.path.join(BASE_DIR, "alarm.mp3")

# ==============================
# WINDOW
# ==============================

root = tk.Tk()
root.title("Bangladesh New Year Countdown")
root.configure(bg=BACKGROUND)
root.attributes("-fullscreen", True)
root.config(cursor="none")
root.bind("<Escape>", lambda event: root.destroy())

# ==============================
# FONTS
# ==============================

font_family = "Source Sans 3 ExtraLight"

def make_font(size, weight="normal"):
    return (font_family, size, weight)

# ==============================
# LAYOUT
# ==============================

main = tk.Frame(root, bg=BACKGROUND)
main.place(relx=0.5, rely=0.5, anchor="center")



tk.Label(
    main,
    text="NEW YEAR COUNTDOWN",
    font=make_font(34, "normal"),
    fg=WHITE,
    bg=BACKGROUND
).pack(pady=(0, 12))

tk.Label(
    main,
    text="2027",
    font=make_font(92, "normal"),
    fg=WHITE,
    bg=BACKGROUND
).pack(pady=(0, 18))

countdown_label = tk.Label(
    main,
    text="00 : 00 : 00 : 00",
    font=make_font(48, "normal"),
    fg=WHITE,
    bg=BACKGROUND
)
countdown_label.pack(pady=12)

labels = tk.Frame(main, bg=BACKGROUND)
labels.pack()

for item in ["DAYS", "HOURS", "MINUTES", "SECONDS"]:
    tk.Label(
        labels,
        text=item,
        font=make_font(11),
        fg=MUTED,
        bg=BACKGROUND,
        width=10
    ).pack(side="left")

progress_bg = tk.Frame(
    main,
    bg=BAR_BG,
    width=600,
    height=7
)
progress_bg.pack(pady=(42, 12))
progress_bg.pack_propagate(False)

progress_bar = tk.Frame(
    progress_bg,
    bg=ACCENT,
    width=0,
    height=7
)
progress_bar.place(x=0, y=0)

progress_label = tk.Label(
    main,
    text="",
    font=make_font(11),
    fg=MUTED,
    bg=BACKGROUND
)
progress_label.pack()

timezone_label = tk.Label(
    main,
    text="BANGLADESH STANDARD TIME  •  UTC+6",
    font=make_font(10),
    fg=MUTED,
    bg=BACKGROUND
)
timezone_label.pack(pady=(32, 0))

exit_label = tk.Label(
    main,
    text="PRESS ESC TO EXIT",
    font=make_font(9),
    fg=MUTED,
    bg=BACKGROUND
)
exit_label.pack(pady=(20, 0))

# ==============================
# COUNTDOWN LOGIC
# ==============================

initial_remaining = max(
    0,
    (TARGET - datetime.now(TIMEZONE)).total_seconds()
)

sound_played = False
mixer_ready = False

try:
    pygame.mixer.init()
    mixer_ready = True
except pygame.error:
    pass

def update_countdown():
    global sound_played

    now = datetime.now(TIMEZONE)
    remaining = (TARGET - now).total_seconds()

    if remaining <= 0:
        countdown_label.config(text="00 : 00 : 00 : 00")
        progress_bar.config(width=600)
        progress_label.config(text="100% COMPLETE")

        if not sound_played:
            sound_played = True

            countdown_label.config(text="HAPPY NEW YEAR!")
            if mixer_ready and os.path.exists(ALARM_FILE):
                try:
                    pygame.mixer.music.load(ALARM_FILE)
                    pygame.mixer.music.play()
                except pygame.error:
                    progress_label.config(text="HAPPY NEW YEAR 2027")

        return

    days = int(remaining // 86400)
    hours = int((remaining % 86400) // 3600)
    minutes = int((remaining % 3600) // 60)
    seconds = int(remaining % 60)

    countdown_label.config(
        text=f"{days:02} : {hours:02} : {minutes:02} : {seconds:02}"
    )

    elapsed = initial_remaining - remaining
    progress = elapsed / initial_remaining if initial_remaining else 1
    progress = max(0, min(1, progress))

    progress_bar.config(width=int(600 * progress))
    progress_label.config(text=f"{progress * 100:.5f}% COMPLETED")

    root.after(200, update_countdown)

update_countdown()
root.mainloop()

try:
    pygame.mixer.quit()
except pygame.error:
    pass
