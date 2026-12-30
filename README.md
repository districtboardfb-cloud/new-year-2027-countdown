# New Year Countdown 2027

A Python-based desktop application that counts down to the New Year with timezone support, audio effects, and a customizable fullscreen interface.

**Version:** 1.0.0

## Features

- Live countdown to the New Year.
- Fullscreen countdown interface.
- Support for multiple countries and timezones.
- Customizable application settings.
- Audio effects and New Year alarm.
- Optional anonymous usage statistics.
- Dedicated telemetry backend.
- Lightweight Python application.

## Screenshots

Screenshots will be added soon.

## Requirements

- Python 3.10 or newer.
- Windows, macOS, or Linux.
- Internet connection for optional telemetry.

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/districtboardfb-cloud/new-year-2027-countdown.git
```

### 2. Navigate to the project directory

```bash
cd new-year-2027-countdown
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the application

```bash
python countdown.py
```

## Usage

1. Launch the application.
2. The countdown will automatically start.
3. Open Settings to select your preferred timezone.
4. Configure your application preferences.
5. Press `Esc` to close the application.

## Project Structure

```text
new-year-2027-countdown/
│
├── countdown.py
├── settings_window.py
├── tz_manager.py
├── time_sync.py
│
├── requirements.txt
├── README.md
├── LICENSE
│
├── alarm.mp3
│
├── audio/
│   ├── chimes.mp3
│   └── fanfare.mp3
│
└── telemetry_server/
    ├── main.py
    └── requirements.txt
```

## Dependencies

The desktop application uses:

| Package | Purpose |
|---|---|
| pygame | Audio playback |
| requests | HTTP requests |
| Pillow | Image processing |

The telemetry backend uses:

| Package | Purpose |
|---|---|
| FastAPI | Backend API |
| Uvicorn | ASGI server |
| python-dotenv | Environment variable management |
| psycopg | PostgreSQL database connection |

## Telemetry Backend

The project includes a separate FastAPI telemetry backend.

It receives optional anonymous application launch statistics and stores them in a PostgreSQL database.

The desktop application can run without hosting your own telemetry backend because the project already has a configured telemetry service.

The backend source code is available in the `telemetry_server/` directory.

### Backend endpoints

| Endpoint | Description |
|---|---|
| `/` | Service status |
| `/health` | Database health check |
| `/telemetry/launch` | Receives launch statistics |

### Running the backend locally

Navigate to the backend directory:

```bash
cd telemetry_server
```

Install backend dependencies:

```bash
pip install -r requirements.txt
```

Configure the required `DATABASE_URL` environment variable before starting the server.

Start the backend:

```bash
uvicorn main:app --reload
```

## Privacy

Anonymous usage statistics are completely optional and disabled by default.

If enabled, the application sends:

- Application version
- Selected timezone
- Operating system

The application does not intentionally collect personal names or account information.

Users can enable or disable anonymous statistics through the Settings window.

Choosing not to share statistics does not affect the application's core functionality.

## Contributing

Contributions, suggestions, and bug reports are welcome.

If you would like to contribute:

1. Fork the repository.
2. Create a new branch.
3. Make your changes.
4. Test your changes.
5. Submit a pull request.

## License

This project is licensed under the **MIT License**.

See the [LICENSE](LICENSE) file for the complete license terms.

---

Developed by **JIBRAN HAQUE PROHOR**.