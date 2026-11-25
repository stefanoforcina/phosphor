# RetroWave Audio Player

**A retro-inspired Hi-Fi audio player for Linux, built with Python and PySide6.**

RetroWave is a desktop audio player inspired by the Hi-Fi equipment of the 1980s. It combines modern software with a vintage visual aesthetic featuring digital displays, segmented fonts, LED indicators and classic audio controls.

The project aims to recreate the atmosphere of vintage audio equipment while providing a modern, modular and extensible audio playback experience.

> *A little bit of the 80s. A lot of passion for music and code.*

---

## Features

### Audio Playback
- Audio playback using Qt Multimedia
- Play, pause and stop controls
- Previous and next track navigation
- Rewind and fast-forward
- Playback position tracking

### Playlist
- Load audio files into the playlist
- Track selection
- Display artist and track title
- Visual indication of the selected track

### Metadata
- Read audio metadata using Mutagen
- Display track title, artist, album and year
- Retrieve technical audio information:
  - Audio format
  - Bitrate
  - Sample rate
  - Number of channels

### Retro Interface
- Vintage-inspired Hi-Fi design
- Matrix-style display
- Seven-segment digital displays
- LED playback progress bar
- Retro transport controls
- Custom fonts and graphics

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application logic |
| PySide6 | GUI framework |
| Qt Multimedia | Audio playback |
| Mutagen | Audio metadata |
| NumPy | Numerical processing |
| SciPy | Signal processing |
| PyQtGraph | Audio visualizations (planned) |
| C | Future DSP engine |

---

## Interface

*Screenshots will be added as development progresses.*

---

## Installation

### Requirements

- Linux
- Python 3.13+
- Git

### Clone the repository

```bash
git clone https://github.com/stefanoforcina/Retrowave.git
cd Retrowave
```

### Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

```bash
source .venv/bin/activate
```

### Install dependencies

```bash
pip install -r requirements.txt
```

### Run RetroWave

```bash
python main.py
```

---

## 🗺️ Roadmap

RetroWave is currently under active development.

### Completed

- [x] Initial GUI
- [x] Retro-inspired interface
- [x] Custom digital displays
- [x] Transport controls
- [x] Audio playback
- [x] Playlist management
- [x] Track navigation
- [x] Audio metadata reading
- [x] Playback time display
- [x] LED progress bar
- [x] Audio technical information display

### In Progress / Planned

- [ ] PCM audio processing pipeline
- [ ] VU meter
- [ ] Left and right channel oscilloscopes
- [ ] Spectrum analyzer
- [ ] Waterfall visualization
- [ ] Stereo visualization
- [ ] Audio DSP engine written in C
- [ ] Audio library management
- [ ] SQLite-based music library
- [ ] Album artwork support
- [ ] Additional interface refinements

---

## Project Philosophy

RetroWave is being developed with a modular architecture.

The goal is to keep the graphical interface, audio playback, playlist management, audio processing and visualization components as independent as possible.

The planned architecture will combine:

- **Python** for application logic and GUI
- **PySide6** for the graphical interface
- **C** for performance-critical audio processing
- **PyQtGraph** for real-time visualizations

Development is incremental, with each feature designed, tested and integrated into the application.

---

## Project Status

**Early development**

RetroWave currently provides a working audio player with playlist management, metadata reading, playback controls and a retro-inspired interface.

The audio visualization system and DSP architecture are among the next major development milestones.

---

## Author

**Stefano Forcina**

Developed with curiosity, passion for music, programming and the aesthetics of vintage Hi-Fi equipment.

---

## License

License to be determined.

---

*RetroWave — Rediscover the sound of the 80s.*
