
import json
from tkinter import messagebox
import tkinter as tk
from datetime import datetime
from zoneinfo import ZoneInfo
import os
import sys
import math
import threading
import platform

import pygame
import requests
from PIL import Image, ImageTk

from tz_manager import (
    get_default_timezone,
    get_new_year_target
)
from settings_window import SettingsWindow


# ==============================
# CONFIGURATION
# ==============================

APP_VERSION = "1.0.0"
TELEMETRY_URL = "https://new-year-2027-countdown-dg38.onrender.com/telemetry/launch"

TIMEZONE_NAME = get_default_timezone()
TIMEZONE = ZoneInfo(TIMEZONE_NAME)
TARGET = get_new_year_target(TIMEZONE_NAME)

BACKGROUND = "#080B14"
WHITE = "#F4F6FF"
MUTED = "#929BB2"
ACCENT = "#75A7FF"
BAR_BG = "#20283A"

FONT_FAMILY = "Source Sans 3 ExtraLight"

if getattr(sys, "frozen", False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

ALARM_FILE = os.path.join(BASE_DIR, "alarm.mp3")


def make_font(size, weight="normal"):
    return (FONT_FAMILY, size, weight)


# ==============================
# WINDOW
# ==============================

root = tk.Tk()
root.title("New Year Countdown")
root.configure(bg=BACKGROUND)
root.attributes("-fullscreen", True)
root.config(cursor="arrow")


def close_app(event=None):
    root.destroy()


root.bind_all("<Escape>", close_app)


# ==============================
# GRADIENT CANVAS
# ==============================

canvas = tk.Canvas(
    root,
    highlightthickness=0,
    bd=0,
    bg=BACKGROUND
)

canvas.place(
    x=0,
    y=0,
    relwidth=1,
    relheight=1
)

gradient_photo = None
gradient_size = None


def create_gradient(width, height):
    render_width = 960
    render_height = 540

    image = Image.new(
        "RGB",
        (render_width, render_height)
    )

    pixels = image.load()
    base = (7, 9, 19)

    for y in range(render_height):
        ny = y / render_height

        for x in range(render_width):
            nx = x / render_width

            top_glow = math.exp(
                -(
                    ((nx - 0.72) / 0.25) ** 2
                    + ((ny + 0.02) / 0.38) ** 2
                ) * 2
            )

            left_glow = math.exp(
                -(
                    ((nx + 0.08) / 0.32) ** 2
                    + ((ny - 1.0) / 0.42) ** 2
                ) * 2
            )

            right_glow = math.exp(
                -(
                    ((nx - 1.05) / 0.34) ** 2
                    + ((ny - 1.0) / 0.42) ** 2
                ) * 2
            )

            r = (
                base[0]
                + 103 * top_glow
                + 72 * left_glow
                + 12 * right_glow
            )

            g = (
                base[1]
                + 20 * top_glow
                + 24 * left_glow
                + 48 * right_glow
            )

            b = (
                base[2]
                + 123 * top_glow
                + 108 * left_glow
                + 155 * right_glow
            )

            pixels[x, y] = (
                min(255, int(r)),
                min(255, int(g)),
                min(255, int(b))
            )

    return image.resize(
        (width, height),
        Image.Resampling.LANCZOS
    )


gradient_item = canvas.create_image(
    0,
    0,
    anchor="nw"
)


# ==============================
# COUNTDOWN ELEMENTS
# ==============================

title_item = canvas.create_text(
    0, 0,
    text="NEW YEAR COUNTDOWN",
    font=make_font(34),
    fill=WHITE,
    anchor="center"
)

year_item = canvas.create_text(
    0, 0,
    text=str(TARGET.year),
    font=make_font(92),
    fill=WHITE,
    anchor="center"
)

countdown_item = canvas.create_text(
    0, 0,
    text="00 : 00 : 00 : 00",
    font=make_font(48),
    fill=WHITE,
    anchor="center"
)

labels_item = canvas.create_text(
    0, 0,
    text="DAYS             HOURS          MINUTES        SECONDS",
    font=make_font(11),
    fill=MUTED,
    anchor="center"
)

progress_bg_item = canvas.create_rectangle(
    0, 0, 0, 0,
    fill=BAR_BG,
    outline=""
)

progress_item = canvas.create_rectangle(
    0, 0, 0, 0,
    fill=ACCENT,
    outline=""
)

progress_label_item = canvas.create_text(
    0, 0,
    text="",
    font=make_font(11),
    fill=MUTED,
    anchor="center"
)

timezone_item = canvas.create_text(
    0, 0,
    text="",
    font=make_font(10),
    fill=MUTED,
    anchor="center"
)

exit_item = canvas.create_text(
    0, 0,
    text="PRESS ESC TO EXIT",
    font=make_font(9),
    fill=MUTED,
    anchor="center"
)


# ==============================
# RESPONSIVE LAYOUT
# ==============================

progress_width = 600


def draw_gradient(event=None):
    global gradient_photo
    global gradient_size
    global progress_width

    width = canvas.winfo_width()
    height = canvas.winfo_height()

    if width <= 1 or height <= 1:
        return

    if gradient_size != (width, height):
        gradient_size = (width, height)

        background_image = create_gradient(width, height)
        gradient_photo = ImageTk.PhotoImage(background_image)

        canvas.itemconfig(
            gradient_item,
            image=gradient_photo
        )

    center_x = width / 2
    center_y = height / 2

    progress_width = min(600, width * 0.65)

    canvas.coords(
        title_item,
        center_x,
        center_y - 170
    )

    canvas.coords(
        year_item,
        center_x,
        center_y - 65
    )

    canvas.coords(
        countdown_item,
        center_x,
        center_y + 55
    )

    canvas.coords(
        labels_item,
        center_x,
        center_y + 115
    )

    left = center_x - progress_width / 2
    right = center_x + progress_width / 2

    canvas.coords(
        progress_bg_item,
        left,
        center_y + 165,
        right,
        center_y + 172
    )

    canvas.coords(
        progress_label_item,
        center_x,
        center_y + 195
    )

    canvas.coords(
        timezone_item,
        center_x,
        center_y + 255
    )

    canvas.coords(
        exit_item,
        center_x,
        center_y + 290
    )

    canvas.tag_lower(gradient_item)


canvas.bind("<Configure>", draw_gradient)


# ==============================
# AUDIO
# ==============================

sound_played = False
mixer_ready = False

try:
    pygame.mixer.init()
    mixer_ready = True
except pygame.error:
    pass


# ==============================
# TIMEZONE DISPLAY
# ==============================

def update_timezone_label():
    now = datetime.now(TIMEZONE)
    offset = now.strftime("%z")

    formatted_offset = (
        f"UTC{offset[:3]}:{offset[3:]}"
        if offset else "UTC"
    )

    canvas.itemconfig(
        timezone_item,
        text=f"{TIMEZONE_NAME}  •  {formatted_offset}"
    )


# ==============================
# COUNTDOWN INITIALIZATION
# ==============================

initial_remaining = max(
    0,
    (TARGET - datetime.now(TIMEZONE)).total_seconds()
)

countdown_after_id = None


# ==============================
# COUNTDOWN LOGIC
# ==============================

def update_countdown():
    global sound_played
    global countdown_after_id

    countdown_after_id = None

    now = datetime.now(TIMEZONE)
    remaining = (TARGET - now).total_seconds()

    if remaining <= 0:
        canvas.itemconfig(
            countdown_item,
            text="00 : 00 : 00 : 00"
        )

        canvas.coords(
            progress_item,
            canvas.winfo_width() / 2 - progress_width / 2,
            canvas.winfo_height() / 2 + 165,
            canvas.winfo_width() / 2 + progress_width / 2,
            canvas.winfo_height() / 2 + 172
        )

        canvas.itemconfig(
            progress_label_item,
            text="100% COMPLETE"
        )

        if not sound_played:
            sound_played = True

            canvas.itemconfig(
                countdown_item,
                text="HAPPY NEW YEAR!"
            )

            if mixer_ready and os.path.exists(ALARM_FILE):
                try:
                    pygame.mixer.music.load(ALARM_FILE)
                    pygame.mixer.music.play()
                except pygame.error:
                    canvas.itemconfig(
                        progress_label_item,
                        text="HAPPY NEW YEAR!"
                    )

        return

    days = int(remaining // 86400)
    hours = int((remaining % 86400) // 3600)
    minutes = int((remaining % 3600) // 60)
    seconds = int(remaining % 60)

    canvas.itemconfig(
        countdown_item,
        text=f"{days:02} : {hours:02} : {minutes:02} : {seconds:02}"
    )

    elapsed = initial_remaining - remaining

    progress = (
        elapsed / initial_remaining
        if initial_remaining else 1
    )

    progress = max(0, min(1, progress))

    center_x = canvas.winfo_width() / 2
    center_y = canvas.winfo_height() / 2

    left = center_x - progress_width / 2
    right = left + progress_width * progress

    canvas.coords(
        progress_item,
        left,
        center_y + 165,
        right,
        center_y + 172
    )

    canvas.itemconfig(
        progress_label_item,
        text=f"{progress * 100:.5f}% COMPLETED"
    )

    countdown_after_id = root.after(
        200,
        update_countdown
    )


# ==============================
# CHANGE TIMEZONE
# ==============================

def change_timezone(timezone_name):
    global TIMEZONE_NAME
    global TIMEZONE
    global TARGET
    global initial_remaining
    global sound_played
    global countdown_after_id

    if timezone_name == TIMEZONE_NAME:
        return

    TIMEZONE_NAME = timezone_name
    TIMEZONE = ZoneInfo(TIMEZONE_NAME)

    TARGET = get_new_year_target(TIMEZONE_NAME)

    initial_remaining = max(
        0,
        (TARGET - datetime.now(TIMEZONE)).total_seconds()
    )

    sound_played = False

    canvas.itemconfig(
        year_item,
        text=str(TARGET.year)
    )

    update_timezone_label()

    if countdown_after_id is not None:
        root.after_cancel(countdown_after_id)
        countdown_after_id = None

    update_countdown()


# ==============================
# ANONYMOUS TELEMETRY
# ==============================

CONSENT_FILE = os.path.join(
    BASE_DIR,
    "telemetry_consent.json"
)


def get_telemetry_consent():
    try:
        with open(CONSENT_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        return data.get("consent") is True

    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return False


def save_telemetry_consent(consent):
    try:
        with open(CONSENT_FILE, "w", encoding="utf-8") as file:
            json.dump(
                {"consent": consent},
                file,
                indent=4
            )

        return True

    except OSError:
        return False


def send_launch_telemetry():
    if not TELEMETRY_URL:
        return

    event = {
        "app_version": APP_VERSION,
        "timezone": TIMEZONE_NAME,
        "operating_system": platform.system()
    }

    try:
        requests.post(
            TELEMETRY_URL,
            json=event,
            timeout=8
        )

    except requests.RequestException:
        pass


def start_telemetry():
    if not get_telemetry_consent():
        return

    threading.Thread(
        target=send_launch_telemetry,
        daemon=True
    ).start()


def ask_telemetry_consent():

    try:
        with open(CONSENT_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        if data.get("consent") is True:
            start_telemetry()
            return

        if data.get("consent") is False:
            return

    except (FileNotFoundError, json.JSONDecodeError, OSError):
        pass

    consent = messagebox.askyesno(
        "Anonymous Usage Statistics",
        "Help improve New Year Countdown?\n\n"
        "If you choose Yes, the app will send:\n\n"
        "• App version\n"
        "• Selected timezone\n"
        "• Operating system\n\n"
        "No personal name or account information is collected.\n\n"
        "You can choose No and still use the entire app."
    )

    if save_telemetry_consent(consent) and consent:
        start_telemetry()


# ==============================
# SETTINGS
# ==============================

settings = SettingsWindow(
    root,
    TIMEZONE_NAME,
    change_timezone,

    get_telemetry_consent=lambda: get_telemetry_consent(),

    save_telemetry_consent=lambda consent: save_telemetry_consent(consent),

    on_telemetry_enabled=lambda: start_telemetry()
)


def open_settings():
    settings.open()


# Floating settings button

SETTINGS_SIZE = 48

settings_button = tk.Canvas(
    root,
    width=SETTINGS_SIZE,
    height=SETTINGS_SIZE,
    bg=BACKGROUND,
    highlightthickness=0,
    bd=0,
    cursor="hand2"
)

settings_button.place(
    relx=0.97,
    rely=0.045,
    anchor="ne"
)

settings_bg = settings_button.create_oval(
    3, 3, 45, 45,
    fill="#171D30",
    outline="#303B59",
    width=1
)

settings_icon = settings_button.create_text(
    24, 23,
    text="⚙",
    font=("Segoe UI Symbol", 23),
    fill=ACCENT
)


def settings_hover_enter(event):
    settings_button.itemconfig(
        settings_bg,
        fill="#252F49",
        outline=ACCENT
    )

    settings_button.itemconfig(
        settings_icon,
        fill=WHITE
    )


def settings_hover_leave(event):
    settings_button.itemconfig(
        settings_bg,
        fill="#171D30",
        outline="#303B59"
    )

    settings_button.itemconfig(
        settings_icon,
        fill=ACCENT
    )


settings_rotation = 0
settings_animating = False


def rotate_settings():
    global settings_rotation, settings_animating

    if settings_rotation < 360:
        settings_rotation += 30

        settings_button.itemconfig(
            settings_icon,
            angle=settings_rotation
        )

        root.after(15, rotate_settings)

    else:
        settings_button.itemconfig(
            settings_icon,
            angle=0
        )

        settings_rotation = 0
        settings_animating = False

        open_settings()


def settings_click(event):
    global settings_animating

    if not settings_animating:
        settings_animating = True
        settings_rotation = 0
        rotate_settings()


settings_button.bind("<Button-1>", settings_click)
settings_button.bind("<Enter>", settings_hover_enter)
settings_button.bind("<Leave>", settings_hover_leave)

root.bind("<KeyPress-s>", lambda event: open_settings())
root.bind("<KeyPress-S>", lambda event: open_settings())


# ==============================
# START APPLICATION
# ==============================

update_timezone_label()
update_countdown()

ask_telemetry_consent()

root.mainloop()


# ==============================
# CLEANUP
# ==============================

try:
    pygame.mixer.quit()
except pygame.error:
    pass
