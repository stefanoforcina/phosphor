from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from constants import (
    ALBUM_COVER_SIZE,
    COLOR_BACKGROUND,
    COLOR_DISPLAY,
    COLOR_PANEL,
    COLOR_PHOSPHOR,
    CONTROL_BUTTON_SIZE,
    MATRIX_COLOR,
)
from interface.display_housing import DisplayHousing
from interface.font_manager import load_application_fonts
from interface.led_progress_bar import LedProgressBar
from interface.segment_display import SegmentDisplay
from interface.transport_controls import TransportControls


class NowPlayingWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.fonts = load_application_fonts()

        self.create_interface()

        # Audio information rotation
        self.audio_info_items = []
        self.audio_info_index = 0

        self.audio_info_timer = QTimer(self)
        self.audio_info_timer.setInterval(3000)
        self.audio_info_timer.timeout.connect(self.rotate_audio_info)

    def create_interface(self):
        """Build the Now Playing widget."""

        main_layout = QVBoxLayout(self)

        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(15)

        # Main display row
        display_layout = QHBoxLayout()

        # Playback controls row
        controls_row = QHBoxLayout()

        # Album cover placeholder
        self.cover_label = QLabel("ALBUM ART")

        self.cover_label.setFixedSize(
            ALBUM_COVER_SIZE,
            ALBUM_COVER_SIZE,
        )

        self.cover_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.cover_label.setStyleSheet(
            f"""
            background-color: {COLOR_DISPLAY};
            color: {COLOR_PHOSPHOR};
            border: 1px solid {COLOR_PHOSPHOR};
            font-weight: bold;
            """
        )

        display_layout.addWidget(self.cover_label)

        # Matrix display
        family = self.fonts["matrix_1"]
        panel = self.create_panel()
        panel_layout = QVBoxLayout(panel)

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

        panel_layout.addWidget(self.title_label)
        panel_layout.addWidget(self.artist_label)
        panel_layout.addWidget(self.album_label)

        display_layout.addWidget(panel, 1)

        # Playback controls
        controls_layout = QVBoxLayout()

        # LED progress display housing
        self.progress_panel = self.create_panel()

        progress_layout = QVBoxLayout(self.progress_panel)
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
        dseg7_panel = self.create_panel()
        dseg7_layout = QVBoxLayout(dseg7_panel)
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
        dseg14_panel = self.create_panel()
        dseg14_layout = QVBoxLayout(dseg14_panel)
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

        # Add both rows to the main layout
        main_layout.addLayout(display_layout, 2)
        main_layout.addLayout(controls_row, 1)

        self.setMinimumHeight(220)
        self.setStyleSheet(f"background-color: {COLOR_PANEL};")

    def create_button(self, text):
        """Create a playback control button."""

        button = QPushButton(text)

        button.setFixedSize(
            CONTROL_BUTTON_SIZE,
            CONTROL_BUTTON_SIZE,
        )

        button.setEnabled(False)

        button.setStyleSheet(
            f"""
            QPushButton {{
                background-color: {COLOR_BACKGROUND};
                color: {COLOR_PHOSPHOR};
                font-size: 16px;
            }}
            """
        )

        return button

    def create_panel(self):
        """Create a reusable recessed display housing."""

        return DisplayHousing()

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
