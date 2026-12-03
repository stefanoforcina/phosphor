import math
from pathlib import Path

from mutagen.id3 import APIC, ID3
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QBrush, QFont, QPalette, QPixmap
from PySide6.QtMultimedia import QMediaPlayer
from PySide6.QtWidgets import (
    QFileDialog,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QVBoxLayout,
    QWidget,
)

from constants import (
    ALBUM_COVER_SIZE,
    APP_NAME,
    COLOR_DISPLAY,
    COLOR_PHOSPHOR,
    MATRIX_COLOR,
    PLAYLIST_MIN_HEIGHT,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
)
from interface.audio_player import AudioPlayer
from interface.display_housing import DisplayHousing
from interface.font_manager import load_application_fonts
from interface.led_progress_bar import LedProgressBar
from interface.menu_bar import ApplicationMenuBar
from interface.metadata_reader import read_metadata
from interface.oscilloscope import Oscilloscope
from interface.playlist import PlaylistWidget
from interface.segment_display import SegmentDisplay
from interface.spectrum_analyzer import SpectrumAnalyzer
from interface.stereo_balance import StereoBalance
from interface.stereo_level_meter import StereoLevelMeter
from interface.transport_controls import TransportControls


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

    def create_display_panel(self, widget):
        panel = DisplayHousing(smoked=True)
        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(8, 6, 8, 6)
        panel_layout.setSpacing(0)
        panel_layout.addWidget(widget)
        return panel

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

        # Now Playing components (managed directly by MainWindow)
        self.fonts = load_application_fonts()
        self.audio_info_items = []
        self.audio_info_index = 0

        self.audio_info_timer = QTimer(self)
        self.audio_info_timer.setInterval(3000)
        self.audio_info_timer.timeout.connect(self.rotate_audio_info)

        # Main display row
        display_layout = QHBoxLayout()

        # Album cover placeholder
        self.cover_label = QLabel()
        self.cover_label.setFixedSize(ALBUM_COVER_SIZE, ALBUM_COVER_SIZE)
        self.cover_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Load default application logo
        logo_path = "resources/images/logo.png"
        pixmap = QPixmap(logo_path)

        if not pixmap.isNull():
            pixmap = pixmap.scaled(
                ALBUM_COVER_SIZE - 10,
                ALBUM_COVER_SIZE - 10,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            self.cover_label.setPixmap(pixmap)
        else:
            self.cover_label.setText("PHOSPHOR")

        self.cover_label.setStyleSheet(
            """
            background-color: transparent;
            border: none;
            """
        )

        display_layout.addWidget(self.cover_label)
        self.show_default_cover()

        # Matrix display
        family = self.fonts["matrix_1"]
        matrix_display = QWidget()
        matrix_panel = self.create_display_panel(matrix_display)
        matrix_layout = QVBoxLayout(matrix_display)

        self.title_label = QLabel()
        self.title_label.setFont(QFont(family, 18))
        self.title_label.setStyleSheet(
            f"color: {MATRIX_COLOR}; background: transparent; border: none;"
        )

        self.artist_label = QLabel()
        self.artist_label.setFont(QFont(family, 14))
        self.artist_label.setStyleSheet(
            f"color: {MATRIX_COLOR}; background: transparent; border: none;"
        )

        self.album_label = QLabel()
        self.album_label.setFont(QFont(family, 12))
        self.album_label.setStyleSheet(
            f"color: {MATRIX_COLOR}; background: transparent; border: none;"
        )

        matrix_layout.addWidget(self.title_label)
        matrix_layout.addWidget(self.artist_label)
        matrix_layout.addWidget(self.album_label)
        display_layout.addWidget(matrix_panel, 1)

        # Playback controls row
        controls_row = QHBoxLayout()
        controls_layout = QVBoxLayout()

        # LED progress display housing
        progress_display = QWidget()
        self.progress_panel = self.create_display_panel(progress_display)
        progress_layout = QVBoxLayout(progress_display)
        progress_layout.setContentsMargins(10, 5, 10, 5)
        self.progress_bar = LedProgressBar(led_count=32)
        progress_layout.addWidget(self.progress_bar)

        # Playback buttons
        buttons_layout = QHBoxLayout()
        buttons_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.transport_controls = TransportControls()
        buttons_layout.addWidget(self.transport_controls)
        controls_layout.addWidget(self.progress_panel)
        controls_layout.addStretch()
        controls_layout.addLayout(buttons_layout)

        # Segment displays
        segment_layout = QHBoxLayout()
        segment_layout.setSpacing(10)

        # DSEG7 - Playback time
        dseg7_display = QWidget()
        dseg7_panel = self.create_display_panel(dseg7_display)
        dseg7_layout = QVBoxLayout(dseg7_display)
        dseg7_layout.setContentsMargins(10, 5, 10, 5)
        dseg7_layout.addStretch()
        self.time_display = SegmentDisplay(
            font_family=self.fonts["segmented"],
            value="00:00  00:00",
            font_size=28,
            inactive_color="#315A43",
            active_color="#8AFFB5",
            reference_character="8",
        )
        dseg7_layout.addWidget(self.time_display, alignment=Qt.AlignmentFlag.AlignLeft)
        dseg7_layout.addStretch()

        # DSEG14 - Audio information
        dseg14_display = QWidget()
        dseg14_panel = self.create_display_panel(dseg14_display)
        dseg14_layout = QVBoxLayout(dseg14_display)
        dseg14_layout.setContentsMargins(10, 5, 10, 5)
        dseg14_layout.addStretch()
        self.audio_display = SegmentDisplay(
            font_family=self.fonts["alphanumeric"],
            value="",
            font_size=28,
            inactive_color="#315A43",
            active_color="#8AFFB5",
            reference_character="~",
        )
        dseg14_layout.addWidget(
            self.audio_display, alignment=Qt.AlignmentFlag.AlignLeft
        )
        dseg14_layout.addStretch()

        segment_layout.addWidget(dseg7_panel, 0, Qt.AlignmentFlag.AlignLeft)
        segment_layout.addWidget(dseg14_panel, 2)
        controls_row.addLayout(controls_layout, 2)
        controls_row.addLayout(segment_layout, 3)

        # Add the Now Playing rows directly to the main layout
        main_layout.addLayout(display_layout)
        main_layout.addLayout(controls_row)

        # Connect transport controls
        self.transport_controls.play_button.clicked.connect(self.audio_player.play)
        self.transport_controls.pause_button.clicked.connect(self.audio_player.pause)
        self.transport_controls.stop_button.clicked.connect(self.audio_player.stop)
        self.transport_controls.rewind_button.clicked.connect(self.audio_player.rewind)
        self.transport_controls.fast_forward_button.clicked.connect(
            self.audio_player.fast_forward
        )
        self.transport_controls.previous_button.clicked.connect(self.previous_track)
        self.transport_controls.next_button.clicked.connect(self.next_track)

        self.playlist = PlaylistWidget(panel_factory=self.create_display_panel)
        self.playlist.setMinimumHeight(PLAYLIST_MIN_HEIGHT)

        main_layout.addWidget(self.playlist)

        self.playlist.selection_changed.connect(self.load_selected_track)

        # Visualization grid
        visualization_layout = QGridLayout()
        visualization_layout.setSpacing(8)

        # Left and Right Oscilloscopes
        self.oscilloscope_left = Oscilloscope(channel="L")
        panel = self.create_display_panel(self.oscilloscope_left)
        visualization_layout.addWidget(panel, 0, 0)
        self.oscilloscope_right = Oscilloscope(channel="R")
        panel = self.create_display_panel(self.oscilloscope_right)
        visualization_layout.addWidget(panel, 0, 1)

        # Stereo Balance and Spectrum Analyzer
        self.stereo_balance = StereoBalance()
        panel = self.create_display_panel(self.stereo_balance)
        visualization_layout.addWidget(panel, 1, 0)
        self.spectrum_analyzer = SpectrumAnalyzer()
        panel = self.create_display_panel(self.spectrum_analyzer)

        # Spectrum Analyzer occupies two rows
        visualization_layout.addWidget(panel, 1, 1, 2, 1)

        # Peak Meter
        self.vu_meter = StereoLevelMeter(led_count=32)
        panel = self.create_display_panel(self.vu_meter)
        visualization_layout.addWidget(panel, 2, 0)

        # Add visualization grid to main layout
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

        self.load_album_cover(track.file_path)

        self.current_position = 0
        self.track_duration = 0

        self.time_display.set_value("00:00  00:00")
        self.progress_bar.set_progress(0.0)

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

        self.set_audio_info(audio_info)

        # Load the audio file
        self.audio_player.load(track.file_path)

        # Update Now Playing information
        self.title_label.setText(metadata["title"])
        self.artist_label.setText(metadata["artist"])

        album_info = metadata["album"]

        if metadata["year"]:
            album_info += f" · {metadata['year']}"

        self.album_label.setText(album_info)

    def set_audio_info(self, items):
        """Set audio information and start rotation."""

        self.audio_info_items = items
        self.audio_info_index = 0

        if not self.audio_info_items:
            self.audio_display.set_value("")
            self.audio_info_timer.stop()
            return

        self.audio_display.set_value(self.audio_info_items[0])

        if len(self.audio_info_items) > 1:
            self.audio_info_timer.start()
        else:
            self.audio_info_timer.stop()

    def rotate_audio_info(self):
        """Rotate through audio information items."""

        if not self.audio_info_items:
            return

        self.audio_info_index = (self.audio_info_index + 1) % len(self.audio_info_items)

        self.audio_display.set_value(self.audio_info_items[self.audio_info_index])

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

        self.time_display.set_value(f"{current_time}  {total_time}")

        if self.track_duration > 0:
            progress = self.current_position / self.track_duration
            self.progress_bar.set_progress(progress)

    def update_track_duration(self, duration):
        """Update the total track duration."""

        self.track_duration = duration

        current_time = self.format_time(self.current_position)
        total_time = self.format_time(self.track_duration)

        self.time_display.set_value(f"{current_time}  {total_time}")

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

    def load_album_cover(self, file_path):
        """Load embedded album artwork from an audio file."""

        self.show_default_cover()

        try:
            tags = ID3(file_path)

            for tag in tags.values():
                if isinstance(tag, APIC):
                    image_data = tag.data

                    pixmap = QPixmap()
                    pixmap.loadFromData(image_data)

                    if not pixmap.isNull():
                        scaled_pixmap = pixmap.scaled(
                            self.cover_label.size(),
                            Qt.AspectRatioMode.KeepAspectRatio,
                            Qt.TransformationMode.SmoothTransformation,
                        )

                        self.cover_label.setPixmap(scaled_pixmap)
                        self.cover_label.setText("")
                        return

        except (OSError, ValueError, KeyError) as error:
            print(f"Unable to load album artwork: {error}")

    def show_default_cover(self):
        logo_path = "resources/images/logo.png"

        pixmap = QPixmap(logo_path)

        if not pixmap.isNull():
            pixmap = pixmap.scaled(
                ALBUM_COVER_SIZE,
                ALBUM_COVER_SIZE,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )

            self.cover_label.setPixmap(pixmap)
