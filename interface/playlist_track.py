from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QHBoxLayout,
    QSizePolicy,
    QWidget,
)

from interface.playback_led import PlaybackLED
from interface.segment_display import SegmentDisplay


class PlaylistTrackWidget(QWidget):
    """Single music track displayed with a segmented LED display."""

    clicked = Signal()

    def __init__(
        self,
        font_family,
        artist,
        title,
        file_path=None,
        parent=None,
    ):
        super().__init__(parent)

        self.artist = artist
        self.title = title
        self.file_path = file_path

        self.selected = False
        self.playing = False

        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        self.create_interface(font_family)

    def create_interface(self, font_family):
        """Build the track display."""

        layout = QHBoxLayout(self)
        layout.setContentsMargins(4, 2, 4, 2)
        layout.setSpacing(8)

        # Selection and playback indicator
        self.playback_led = PlaybackLED()
        layout.addWidget(self.playback_led)

        # Artist and track title
        self.track_display = SegmentDisplay(
            font_family=font_family,
            value=f"{self.artist} - {self.title}",
            font_size=22,
            inactive_color="#315A43",
            active_color="#8AFFB5",
            reference_character="~",
        )

        self.playback_led.setAttribute(
            Qt.WidgetAttribute.WA_TransparentForMouseEvents, True
        )

        self.track_display.setAttribute(
            Qt.WidgetAttribute.WA_TransparentForMouseEvents, True
        )

        self.track_display.setMinimumWidth(0)
        self.track_display.setSizePolicy(
            QSizePolicy.Policy.Ignored,
            QSizePolicy.Policy.Fixed,
        )

        layout.addWidget(self.track_display, 1)

    def update_led(self):
        """Keep the LED active when selected or playing."""

        self.playback_led.set_active(self.selected or self.playing)

    def set_playing(self, playing):
        """Update the playback state."""

        self.playing = playing
        self.update_led()

    def set_track(self, artist, title):
        """Update the displayed track information."""

        self.artist = artist
        self.title = title

        self.track_display.set_value(f"{artist} - {title}")

    def set_selected(self, selected):
        """Update the selection state."""

        self.selected = selected
        self.update_led()

    def mousePressEvent(self, event):
        """Handle track selection."""

        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()

        super().mousePressEvent(event)
