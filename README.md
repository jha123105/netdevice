

A real-time network device uptime monitoring tool with an interactive terminal dashboard, alerts, and reporting.

![Python](https://img.shields.io/badge/python-3.7+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Platform](https://img.shields.io/badge/platform-Linux%20%7C%20macOS%20%7C%20Windows-lightgrey.svg)

---

## Features

- 📊 **Real-time Dashboard** - Live monitoring with responsive terminal UI
- 📈 **Sparkline Graphs** - Visual response time trends
- 🔔 **Sound Alerts** - Audio notifications when devices go offline
- 📁 **Device Groups** - Organize devices into custom groups
- 📋 **Multiple Sort Options** - Sort by status, name, response time, uptime
- 📊 **Export Reports** - CSV and JSON export formats
- 💾 **Persistent Storage** - JSON database with auto-save
- 🎨 **Color-coded Status** - Visual indicators for device health
- ⚡ **Configurable Thresholds** - Custom alert levels
- 📝 **Event Logging** - Track all monitoring events
- 🔧 **Device Management** - Add, remove, edit, and group devices

---

## Screenshots

<img width="1280" height="851" alt="image" src="https://github.com/user-attachments/assets/bf4103e0-da2e-46c3-9fd7-1a94bbc741c0" />


## Quick Start

### Prerequisites

- Python 3.7 or higher
- Linux, macOS, or Windows

### Installation

```bash
# Clone the repository
git clone https://github.com/jha123105/netdevice.git
cd netdevice

# Run the installer
chmod +x install.sh
./install.sh

# Or install manually
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

---

## Usage

```bash
# Activate virtual environment
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# Run the monitor
python3 main.py
```

---

## Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `q` | Return to menu |
| `s` | Sort options |
| `g` | Filter by group |
| `p` | Pause/Resume monitoring |
| `r` | Force refresh |
| `e` | Export report |

---

## Configuration

Settings are stored in `settings.json`:

```json
{
  "save_interval": 30,
  "sound_enabled": true,
  "theme": "dark",
  "sort_by": "status",
  "show_sparklines": true,
  "notification_thresholds": {
    "packet_loss_warning": 5.0,
    "packet_loss_critical": 10.0,
    "response_warning": 100.0,
    "response_critical": 200.0
  }
}
```

---

## File Structure

```text
netdevice/
├── main.py              # Entry point
├── config.py            # Configuration & colors
├── database.py          # JSON database handling
├── monitor.py           # Core monitoring engine
├── dashboard.py         # Dashboard display
├── menu.py              # Menu system
├── alerts.py            # Sound & notification alerts
├── export.py            # Report export
├── sparklines.py        # ASCII sparkline graphs
├── utils.py             # Utility functions
├── requirements.txt     # Dependencies
├── install.sh           # Installation script
├── devices.json         # Device database (auto-created)
├── settings.json        # User settings (auto-created)
└── uptime.log           # Event log (auto-created)
```

---

## License

MIT License — See the `LICENSE` file for details.

---

## Contributing

Contributions are welcome! Feel free to submit a Pull Request.

---

## Author

Your Name — GitHub

---

## Acknowledgments

- Built with Python standard library (minimal dependencies)
- Inspired by various network monitoring tools
