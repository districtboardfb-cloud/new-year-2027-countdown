
import tkinter as tk
from tkinter import messagebox
from datetime import datetime
from zoneinfo import ZoneInfo
import math

from PIL import Image, ImageTk

from tz_manager import get_countries, get_timezones


# ==============================
# THEME
# ==============================

BG = "#080B14"
PANEL = "#11182B"
CONTROL = "#202B46"
CONTROL_HOVER = "#293653"

WHITE = "#F4F6FF"
MUTED = "#929BB2"

ACCENT = "#A18BFF"
ACCENT_HOVER = "#B8A9FF"
BLUE = "#75A7FF"

FONT = "Source Sans 3 ExtraLight"


class CustomDropdown:

    def __init__(
        self,
        parent,
        values,
        variable,
        command=None
    ):
        self.parent = parent
        self.values = list(values)
        self.variable = variable
        self.command = command

        self.popup = None

        self.frame = tk.Frame(
            parent,
            bg=CONTROL,
            highlightthickness=1,
            highlightbackground="#344263"
        )

        self.frame.pack(
            fill="x",
            padx=22,
            ipady=2
        )

        self.value_label = tk.Label(
            self.frame,
            textvariable=self.variable,
            font=(FONT, 12),
            fg=WHITE,
            bg=CONTROL,
            anchor="w",
            padx=13,
            pady=10,
            cursor="hand2"
        )

        self.value_label.pack(
            side="left",
            fill="x",
            expand=True
        )

        self.arrow = tk.Label(
            self.frame,
            text="⌄",
            font=("Segoe UI Symbol", 17),
            fg=ACCENT,
            bg=CONTROL,
            padx=14,
            cursor="hand2"
        )

        self.arrow.pack(side="right")

        for widget in (
            self.frame,
            self.value_label,
            self.arrow
        ):
            widget.bind(
                "<Button-1>",
                self.toggle
            )

            widget.bind(
                "<Enter>",
                self.on_enter
            )

            widget.bind(
                "<Leave>",
                self.on_leave
            )

    def on_enter(self, event=None):

        if self.popup:
            return

        self.set_color(CONTROL_HOVER)

    def on_leave(self, event=None):

        if self.popup:
            return

        self.set_color(CONTROL)

    def set_color(self, color):

        self.frame.config(bg=color)
        self.value_label.config(bg=color)
        self.arrow.config(bg=color)

    def set_values(self, values):

        self.values = list(values)

    def toggle(self, event=None):

        if self.popup:
            self.close()
        else:
            self.open()

    def open(self):

        if not self.values:
            return

        self.popup = tk.Toplevel(self.parent)
        self.popup.overrideredirect(True)
        self.popup.configure(bg="#303B5A")

        self.popup.attributes("-topmost", True)

        x = self.frame.winfo_rootx()
        y = self.frame.winfo_rooty() + self.frame.winfo_height() + 4

        width = self.frame.winfo_width()

        self.popup.geometry(
            f"{width}x220+{x}+{y}"
        )

        container = tk.Frame(
            self.popup,
            bg=PANEL,
            highlightthickness=1,
            highlightbackground="#39466A"
        )

        container.pack(
            fill="both",
            expand=True,
            padx=1,
            pady=1
        )

        scrollbar = tk.Scrollbar(
            container,
            bg=CONTROL,
            troughcolor=PANEL,
            activebackground=ACCENT,
            relief="flat",
            bd=0
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

        listbox = tk.Listbox(
            container,
            bg=PANEL,
            fg=WHITE,
            selectbackground="#6556B5",
            selectforeground=WHITE,
            font=(FONT, 11),
            relief="flat",
            bd=0,
            highlightthickness=0,
            activestyle="none",
            yscrollcommand=scrollbar.set
        )

        listbox.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar.config(
            command=listbox.yview
        )

        for value in self.values:
            listbox.insert("end", value)

        current = self.variable.get()

        if current in self.values:
            index = self.values.index(current)
            listbox.selection_set(index)
            listbox.see(index)

        listbox.bind(
            "<<ListboxSelect>>",
            self.select
        )

        self.popup.bind(
            "<Escape>",
            lambda event: self.close()
        )

        self.popup.bind(
            "<FocusOut>",
            lambda event: self.parent.after(
                100,
                self.check_focus
            )
        )

        self.popup.focus_force()

        self.set_color(CONTROL_HOVER)

    def check_focus(self):

        if not self.popup:
            return

        try:
            if not self.popup.focus_get():
                self.close()
        except tk.TclError:
            self.close()

    def select(self, event=None):

        if not self.popup:
            return

        widget = event.widget
        selection = widget.curselection()

        if not selection:
            return

        value = self.values[selection[0]]

        self.variable.set(value)

        self.close()

        if self.command:
            self.command()

    def close(self):

        if self.popup:
            try:
                self.popup.destroy()
            except tk.TclError:
                pass

            self.popup = None

        self.set_color(CONTROL)


class SettingsWindow:

    def __init__(
        self,
        parent,
        current_timezone,
        on_timezone_change,
        get_telemetry_consent=None,
        save_telemetry_consent=None,
        on_telemetry_enabled=None
    ):

        self.parent = parent
        self.current_timezone = current_timezone
        self.on_timezone_change = on_timezone_change

        self.get_telemetry_consent = get_telemetry_consent
        self.save_telemetry_consent = save_telemetry_consent
        self.on_telemetry_enabled = on_telemetry_enabled

        self.window = None
        self.clock_after_id = None
        self.gradient_photo = None

        self.countries = get_countries()

        self.country_map = {
            name: code for name, code in self.countries
        }

    # ==============================
    # GRADIENT
    # ==============================

    def create_gradient(self, width, height):

        rw, rh = 600, 620

        image = Image.new("RGB", (rw, rh))
        pixels = image.load()

        for y in range(rh):

            ny = y / rh

            for x in range(rw):

                nx = x / rw

                purple = math.exp(
                    -(
                        ((nx - 0.85) / 0.42) ** 2
                        + ((ny - 0.05) / 0.45) ** 2
                    ) * 2
                )

                violet = math.exp(
                    -(
                        ((nx - 0.05) / 0.45) ** 2
                        + ((ny - 1.0) / 0.42) ** 2
                    ) * 2
                )

                blue = math.exp(
                    -(
                        ((nx - 1.0) / 0.42) ** 2
                        + ((ny - 0.95) / 0.45) ** 2
                    ) * 2
                )

                pixels[x, y] = (
                    min(255, int(6 + 100 * purple + 65 * violet + 10 * blue)),
                    min(255, int(8 + 35 * purple + 15 * violet + 45 * blue)),
                    min(255, int(19 + 135 * purple + 100 * violet + 150 * blue))
                )

        return image.resize(
            (width, height),
            Image.Resampling.LANCZOS
        )

    # ==============================
    # OPEN
    # ==============================

    def open(self):

        if self.window and self.window.winfo_exists():
            self.window.lift()
            return

        self.window = tk.Toplevel(self.parent)

        self.window.title("Countdown Settings")
        self.window.geometry("540x620")
        self.window.resizable(False, False)
        self.window.configure(bg=BG)
        self.window.transient(self.parent)

        self.window.protocol(
            "WM_DELETE_WINDOW",
            self.close
        )

        self.window.update_idletasks()

        x = (
            self.parent.winfo_rootx()
            + (self.parent.winfo_width() - 540) // 2
        )

        y = (
            self.parent.winfo_rooty()
            + (self.parent.winfo_height() - 620) // 2
        )

        self.window.geometry(f"540x620+{x}+{y}")

        # Background

        self.canvas = tk.Canvas(
            self.window,
            highlightthickness=0,
            bd=0,
            bg=BG
        )

        self.canvas.place(
            x=0,
            y=0,
            relwidth=1,
            relheight=1
        )

        background = self.create_gradient(540, 620)

        self.gradient_photo = ImageTk.PhotoImage(background)

        self.canvas.create_image(
            0,
            0,
            image=self.gradient_photo,
            anchor="nw"
        )

        # Header

        self.canvas.create_text(
            38, 38,
            text="PREFERENCES",
            anchor="nw",
            font=(FONT, 10),
            fill=ACCENT
        )

        self.canvas.create_text(
            38, 62,
            text="Countdown Settings",
            anchor="nw",
            font=(FONT, 26),
            fill=WHITE
        )

        self.canvas.create_text(
            38, 103,
            text="Customize your countdown experience.",
            anchor="nw",
            font=(FONT, 11),
            fill=MUTED
        )

        # Panel

        self.panel = tk.Frame(
            self.window,
            bg=PANEL,
            highlightthickness=1,
            highlightbackground="#303957"
        )

        self.canvas.create_window(
            270, 365,
            window=self.panel,
            width=464,
            height=390
        )

        # Country

        tk.Label(
            self.panel,
            text="COUNTRY",
            font=(FONT, 10),
            fg=MUTED,
            bg=PANEL
        ).pack(
            anchor="w",
            padx=22,
            pady=(18, 7)
        )

        self.country_var = tk.StringVar()

        self.country_dropdown = CustomDropdown(
            self.panel,
            [name for name, code in self.countries],
            self.country_var,
            self.update_timezones
        )

        # Timezone

        tk.Label(
            self.panel,
            text="TIMEZONE",
            font=(FONT, 10),
            fg=MUTED,
            bg=PANEL
        ).pack(
            anchor="w",
            padx=22,
            pady=(17, 7)
        )

        self.timezone_var = tk.StringVar()

        self.timezone_dropdown = CustomDropdown(
            self.panel,
            [],
            self.timezone_var,
            self.apply_timezone
        )

        # Local time

        tk.Label(
            self.panel,
            text="LOCAL TIME",
            font=(FONT, 10),
            fg=MUTED,
            bg=PANEL
        ).pack(
            anchor="w",
            padx=22,
            pady=(17, 2)
        )

        self.clock_label = tk.Label(
            self.panel,
            text="--:--:--",
            font=(FONT, 27),
            fg=ACCENT,
            bg=PANEL
        )

        self.clock_label.pack(
            anchor="w",
            padx=22
        )

        self.date_label = tk.Label(
            self.panel,
            text="",
            font=(FONT, 10),
            fg=MUTED,
            bg=PANEL
        )

        self.date_label.pack(
            anchor="w",
            padx=22,
            pady=(0, 12)
        )

        # Telemetry preferences

        tk.Label(
            self.panel,
            text="PRIVACY",
            font=(FONT, 10),
            fg=MUTED,
            bg=PANEL
        ).pack(
            anchor="w",
            padx=22,
            pady=(5, 5)
        )

        self.telemetry_var = tk.BooleanVar(
            value=(
                self.get_telemetry_consent()
                if self.get_telemetry_consent
                else False
            )
        )

        self.telemetry_checkbox = tk.Checkbutton(
            self.panel,
            text="Share anonymous usage statistics",
            variable=self.telemetry_var,
            command=self.toggle_telemetry,
            font=(FONT, 11),
            fg=WHITE,
            bg=PANEL,
            activeforeground=WHITE,
            activebackground=PANEL,
            selectcolor=CONTROL,
            cursor="hand2",
            relief="flat",
            bd=0
        )

        self.telemetry_checkbox.pack(
            anchor="w",
            padx=18,
            pady=(0, 2)
        )

        tk.Label(
            self.panel,
            text="App version, timezone and operating system only.",
            font=(FONT, 9),
            fg=MUTED,
            bg=PANEL
        ).pack(
            anchor="w",
            padx=22
        )

        # Load current timezone

        self.load_current_selection()

        self.update_local_clock()

        # Footer

        self.canvas.create_text(
            38, 592,
            text="NEW YEAR COUNTDOWN 2027",
            anchor="sw",
            font=(FONT, 9),
            fill="#8490AD"
        )

        self.done_button = tk.Button(
            self.window,
            text="DONE  →",
            command=self.close,
            font=(FONT, 11),
            fg=WHITE,
            bg="#6255A9",
            activeforeground=WHITE,
            activebackground="#7969C9",
            relief="flat",
            bd=0,
            cursor="hand2",
            padx=25,
            pady=9
        )

        self.done_button.place(
            relx=0.91,
            rely=0.94,
            anchor="se"
        )

        self.done_button.bind(
            "<Enter>",
            lambda event: self.done_button.config(
                bg="#7969C9"
            )
        )

        self.done_button.bind(
            "<Leave>",
            lambda event: self.done_button.config(
                bg="#6255A9"
            )
        )

    # ==============================
    # LOAD SELECTION
    # ==============================

    def load_current_selection(self):

        for name, code in self.countries:

            zones = get_timezones(code)

            if self.current_timezone in zones:

                self.country_var.set(name)

                self.timezone_dropdown.set_values(zones)

                self.timezone_var.set(
                    self.current_timezone
                )

                return

    # ==============================
    # COUNTRY CHANGE
    # ==============================

    def update_timezones(self):

        country_name = self.country_var.get()

        country_code = self.country_map.get(country_name)

        if not country_code:
            return

        zones = get_timezones(country_code)

        self.timezone_dropdown.set_values(zones)

        if zones:

            self.timezone_var.set(zones[0])

            self.apply_timezone()

        else:

            self.timezone_var.set("")

    # ==============================
    # TIMEZONE CHANGE
    # ==============================

    def apply_timezone(self):

        timezone_name = self.timezone_var.get()

        if not timezone_name:
            return

        self.current_timezone = timezone_name

        self.on_timezone_change(timezone_name)

        self.update_clock_now()

    # ==============================
    # LIVE CLOCK
    # ==============================

    def update_clock_now(self):

        try:

            now = datetime.now(
                ZoneInfo(self.current_timezone)
            )

            self.clock_label.config(
                text=now.strftime("%I:%M:%S %p")
            )

            self.date_label.config(
                text=now.strftime("%A, %d %B %Y")
            )

        except Exception:
            pass

    def update_local_clock(self):

        if not self.window or not self.window.winfo_exists():
            return

        self.update_clock_now()

        self.clock_after_id = self.window.after(
            1000,
            self.update_local_clock
        )

    # ==============================
    # TELEMETRY PREFERENCES
    # ==============================

    def toggle_telemetry(self):

        if not self.save_telemetry_consent:
            return

        consent = self.telemetry_var.get()

        if not self.save_telemetry_consent(consent):

            self.telemetry_var.set(not consent)

            messagebox.showerror(
                "Settings Error",
                "Could not save your telemetry preference."
            )

            return

        if consent and self.on_telemetry_enabled:
            self.on_telemetry_enabled()

    # ==============================
    # CLOSE
    # ==============================

    def close(self):

        if self.clock_after_id is not None:

            try:
                self.window.after_cancel(
                    self.clock_after_id
                )
            except tk.TclError:
                pass

            self.clock_after_id = None

        if self.window and self.window.winfo_exists():

            if hasattr(self, "country_dropdown"):
                self.country_dropdown.close()

            if hasattr(self, "timezone_dropdown"):
                self.timezone_dropdown.close()

            self.window.destroy()

        self.window = None
        self.gradient_photo = None
