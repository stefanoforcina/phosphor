import math
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QBrush, QPalette, QPixmap
from PySide6.QtMultimedia import QMediaPlayer
from PySide6.QtWidgets import (
    QFileDialog,
    QGridLayout,
    QMainWindow,
    QVBoxLayout,
    QWidget,
)

from constants import (
    APP_NAME,
    COLOR_DISPLAY,
    COLOR_PHOSPHOR,
    FONT_SIZE_PANEL,
    PLAYLIST_MIN_HEIGHT,
    VISUALIZATION_COLUMNS,
    VISUALIZATION_NAMES,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
)
from interface.audio_player import AudioPlayer
from interface.display_housing import DisplayHousing
from interface.menu_bar import ApplicationMenuBar
from interface.metadata_reader import read_metadata
from interface.now_playing import NowPlayingWidget
from interface.oscilloscope import Oscilloscope
from interface.playlist import PlaylistWidget
from interface.spectrum_analyzer import SpectrumAnalyzer
from interface.stereo_balance import StereoBalance
from interface.stereo_level_meter import StereoLevelMeter
from interface.widgets import create_label


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle(APP_NAME)
        self.resize(WINDOW_WIDTH, WINDOW_HEIGHT)

        # Create application menu bar
        self.menu_bar = ApplicationMenuBar(self)
        self.setMenuBar(self.menu_bar)
        self.menu_bar.open_files_action.triggered.connect(self.open_files)

        # Create audio player
        self.audio_player = AudioPlayer(self)

        self.current_position = 0
        self.track_duration = 0

        # Connect audio player signals
        self.audio_player.position_changed.connect(self.update_playback_time)

        self.audio_player.duration_changed.connect(self.update_track_duration)

        # Build the main interface
        self.create_interface()

        # Connect stereo level meter
        self.audio_player.stereo_levels.connect(self.update_vu_meter)

        # Connect stereo balance
        self.audio_player.stereo_balance_levels.connect(self.update_stereo_balance)

        # Connect spectrum analyzer
        self.audio_player.spectrum_values.connect(
            self.spectrum_analyzer.set_spectrum_values
        )
        # Connect oscilloscope waveforms
        self.audio_player.stereo_waveforms.connect(self.update_oscilloscopes)

        # Connect oscilloscope peak values
        self.audio_player.stereo_peaks_dbfs.connect(self.update_oscilloscope_peaks)

        # Connect playback state to oscilloscopes
        self.audio_player.playback_state_changed.connect(self.update_oscilloscope_state)

        self.audio_player.playback_state_changed.connect(
            self.reset_stereo_balance_on_playback_state
        )

    def create_interface(self):
        """Build the main application interface."""

        central_widget = QWidget()
        central_widget.setObjectName("centralWidget")
        self.setCentralWidget(central_widget)

        texture_path = (
            Path(__file__).resolve().parent.parent
            / "resources"
            / "textures"
            / "black_plastic.png"
        )

        texture = QPixmap(str(texture_path))

        palette = central_widget.palette()
        palette.setBrush(QPalette.ColorRole.Window, QBrush(texture))

        central_widget.setPalette(palette)
        central_widget.setAutoFillBackground(True)

        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(8, 8, 8, 8)
        main_layout.setSpacing(8)

        # Now Playing
        self.now_playing = NowPlayingWidget()

        # Connect transport controls
        self.now_playing.transport_controls.play_button.clicked.connect(
            self.audio_player.play
        )

        self.now_playing.transport_controls.pause_button.clicked.connect(
            self.audio_player.pause
        )

        self.now_playing.transport_controls.stop_button.clicked.connect(
            self.audio_player.stop
        )

        self.now_playing.transport_controls.rewind_button.clicked.connect(
            self.audio_player.rewind
        )

        self.now_playing.transport_controls.fast_forward_button.clicked.connect(
            self.audio_player.fast_forward
        )

        self.now_playing.transport_controls.previous_button.clicked.connect(
            self.previous_track
        )

        self.now_playing.transport_controls.next_button.clicked.connect(self.next_track)

        main_layout.addWidget(self.now_playing)

        self.playlist = PlaylistWidget()
        self.playlist.setMinimumHeight(PLAYLIST_MIN_HEIGHT)

        main_layout.addWidget(self.playlist)

        self.playlist.selection_changed.connect(self.load_selected_track)

        # Visualization grid
        visualization_layout = QGridLayout()
        visualization_layout.setSpacing(8)

        # Visualization grid
        visualization_layout = QGridLayout()
        visualization_layout.setSpacing(8)

        for index, name in enumerate(VISUALIZATION_NAMES):
            row = index // VISUALIZATION_COLUMNS
            column = index % VISUALIZATION_COLUMNS

            # Spectrum Analyzer occupies the Spectrogram and Stereo Vectorscope spaces.
            if name == "STEREO VECTORSCOPE":
                continue

            elif name == "SPECTROGRAM":
                panel = DisplayHousing(smoked=True)

                panel_layout = QVBoxLayout(panel)
                panel_layout.setContentsMargins(8, 6, 8, 6)
                panel_layout.setSpacing(0)

                self.spectrum_analyzer = SpectrumAnalyzer()

                panel_layout.addWidget(self.spectrum_analyzer)

                # Occupy two rows vertically.
                visualization_layout.addWidget(
                    panel,
                    row,
                    column,
                    2,
                    1,
                )

            elif name == "PEAK METER":
                # Peak Meter display housing
                panel = DisplayHousing(smoked=True)

                panel_layout = QVBoxLayout(panel)
                panel_layout.setContentsMargins(8, 6, 8, 6)
                panel_layout.setSpacing(0)

                self.vu_meter = StereoLevelMeter(led_count=32)

                panel_layout.addWidget(self.vu_meter)

                visualization_layout.addWidget(
                    panel,
                    row,
                    column,
                )

            elif name == "FFT SPECTRUM":
                panel = DisplayHousing(smoked=True)

                panel_layout = QVBoxLayout(panel)
                panel_layout.setContentsMargins(8, 6, 8, 6)
                panel_layout.setSpacing(0)

                self.stereo_balance = StereoBalance()

                panel_layout.addWidget(self.stereo_balance)

                visualization_layout.addWidget(
                    panel,
                    row,
                    column,
                )

            elif name in ("OSCILLOSCOPE LEFT", "OSCILLOSCOPE RIGHT"):
                panel = DisplayHousing(smoked=True)

                panel_layout = QVBoxLayout(panel)
                panel_layout.setContentsMargins(8, 6, 8, 6)
                panel_layout.setSpacing(0)

                channel = "L" if name == "OSCILLOSCOPE LEFT" else "R"

                oscilloscope = Oscilloscope(channel=channel)

                panel_layout.addWidget(oscilloscope)

                if channel == "L":
                    self.oscilloscope_left = oscilloscope
                else:
                    self.oscilloscope_right = oscilloscope

                visualization_layout.addWidget(
                    panel,
                    row,
                    column,
                )

            else:
                # Existing visualization placeholder
                panel = create_label(
                    text=name,
                    background=COLOR_DISPLAY,
                    foreground=COLOR_PHOSPHOR,
                    font_size=FONT_SIZE_PANEL,
                    bold=True,
                    alignment=Qt.AlignmentFlag.AlignCenter,
                )

                visualization_layout.addWidget(
                    panel,
                    row,
                    column,
                )

        main_layout.addLayout(visualization_layout, 1)

    def open_files(self):
        """Open audio files and add them to the playlist."""

        file_paths, _ = QFileDialog.getOpenFileNames(
            self,
            "Select Audio Files",
            "",
            "MP3 Files (*.mp3);;All Files (*)",
        )

        for file_path in file_paths:
            metadata = read_metadata(file_path)

            self.playlist.add_track(
                artist=metadata["artist"],
                title=metadata["title"],
                file_path=metadata["file_path"],
            )

    def load_selected_track(self, track):
        """Load the selected track and update the Now Playing display."""

        self.current_position = 0
        self.track_duration = 0

        self.now_playing.time_display.set_value("00:00  00:00")
        self.now_playing.progress_bar.set_progress(0.0)

        if not track.file_path:
            return

        metadata = read_metadata(track.file_path)

        # Prepare audio information for the DSEG14 display
        bitrate = metadata["bitrate"] // 1000
        sample_rate = metadata["sample_rate"] / 1000

        audio_info = [
            metadata["channels"],
            f"{bitrate} KBPS",
            f"{sample_rate:g} KHZ",
            metadata["format"],
        ]

        self.now_playing.set_audio_info(audio_info)

        # Load the audio file
        self.audio_player.load(track.file_path)

        # Update Now Playing information
        self.now_playing.title_label.setText(metadata["title"])
        self.now_playing.artist_label.setText(metadata["artist"])

        album_info = metadata["album"]

        if metadata["year"]:
            album_info += f" · {metadata['year']}"

        self.now_playing.album_label.setText(album_info)

    def next_track(self):
        """Select and load the next track in the playlist."""

        if not self.playlist.tracks:
            return

        if self.playlist.selected_track is None:
            next_index = 0
        else:
            current_index = self.playlist.tracks.index(self.playlist.selected_track)
            next_index = current_index + 1

        if next_index >= len(self.playlist.tracks):
            return

        next_track = self.playlist.tracks[next_index]
        self.playlist.select_track(next_track)

    def previous_track(self):
        """Select and load the previous track in the playlist."""

        if not self.playlist.tracks:
            return

        if self.playlist.selected_track is None:
            previous_index = 0
        else:
            current_index = self.playlist.tracks.index(self.playlist.selected_track)
            previous_index = current_index - 1

        if previous_index < 0:
            return

        previous_track = self.playlist.tracks[previous_index]
        self.playlist.select_track(previous_track)

    def format_time(self, milliseconds):
        """Convert milliseconds to MM:SS format."""

        total_seconds = milliseconds // 1000
        minutes = total_seconds // 60
        seconds = total_seconds % 60

        return f"{minutes:02d}:{seconds:02d}"

    def update_playback_time(self, position):
        """Update the current playback time."""

        self.current_position = position

        current_time = self.format_time(self.current_position)
        total_time = self.format_time(self.track_duration)

        self.now_playing.time_display.set_value(f"{current_time}  {total_time}")

        if self.track_duration > 0:
            progress = self.current_position / self.track_duration
            self.now_playing.progress_bar.set_progress(progress)

    def update_track_duration(self, duration):
        """Update the total track duration."""

        self.track_duration = duration

        current_time = self.format_time(self.current_position)
        total_time = self.format_time(self.track_duration)

        self.now_playing.time_display.set_value(f"{current_time}  {total_time}")

    def update_vu_meter(self, left, right):
        """Update the stereo level meter."""

        if hasattr(self, "vu_meter"):
            self.vu_meter.set_levels(left, right)

    def reset_stereo_balance_on_playback_state(self, state):
        """Reset stereo balance when playback is paused or stopped."""

        if state == QMediaPlayer.PlaybackState.PlayingState:
            return

        self.smoothed_balance = 0.0
        self.display_balance = 0
        self.display_balance_float = 0.0

        if hasattr(self, "stereo_balance"):
            self.stereo_balance.set_balance(0.0, 0)

    def update_stereo_balance(self, left, right):
        """Update stereo balance with independent LED and numeric smoothing."""

        if not hasattr(self, "stereo_balance"):
            return

        # Reset when playback is paused or stopped
        if (
            self.audio_player.player.playbackState()
            != QMediaPlayer.PlaybackState.PlayingState
        ):
            self.smoothed_balance = 0.0
            self.display_balance = 0
            self.display_balance_float = 0.0

            self.stereo_balance.set_balance(0.0, 0)
            return

        total = left + right

        if total <= 0.000001:
            raw_balance = 0.0
        else:
            raw_balance = (right - left) / total

        # Sensitivity curve
        raw_balance = math.copysign(math.sqrt(abs(raw_balance)), raw_balance)

        # Smooth balance for LEDs
        if not hasattr(self, "smoothed_balance"):
            self.smoothed_balance = 0.0

        self.smoothed_balance += (raw_balance - self.smoothed_balance) * 0.10

        # Independent smoothing for numeric display
        if not hasattr(self, "display_balance_float"):
            self.display_balance_float = 0.0

        self.display_balance_float += (
            self.smoothed_balance - self.display_balance_float
        ) * 0.05

        # Numeric value with hysteresis
        if not hasattr(self, "display_balance"):
            self.display_balance = 0

        display_float = self.display_balance_float * 100

        if display_float > self.display_balance + 0.65:
            self.display_balance += 1

        elif display_float < self.display_balance - 0.65:
            self.display_balance -= 1

        # Update display
        self.stereo_balance.set_balance(self.smoothed_balance, self.display_balance)

    def update_oscilloscopes(self, left_samples, right_samples):
        """Update oscilloscopes only while audio is playing."""

        if (
            self.audio_player.player.playbackState()
            != QMediaPlayer.PlaybackState.PlayingState
        ):
            return

        if hasattr(self, "oscilloscope_left"):
            self.oscilloscope_left.set_waveform(left_samples)

        if hasattr(self, "oscilloscope_right"):
            self.oscilloscope_right.set_waveform(right_samples)

    def update_oscilloscope_peaks(self, left_peak, right_peak):
        """Update oscilloscope peaks only while audio is playing."""

        if (
            self.audio_player.player.playbackState()
            != QMediaPlayer.PlaybackState.PlayingState
        ):
            return

        if hasattr(self, "oscilloscope_left"):
            self.oscilloscope_left.set_peak(left_peak)

        if hasattr(self, "oscilloscope_right"):
            self.oscilloscope_right.set_peak(right_peak)

    def update_oscilloscope_state(self, state):
        """Reset oscilloscopes when playback is paused or stopped."""

        if state == QMediaPlayer.PlaybackState.PlayingState:
            self.oscilloscope_left.peak_timer.start()
            self.oscilloscope_right.peak_timer.start()
            return

        self.oscilloscope_left.reset_display()
        self.oscilloscope_right.reset_display()
