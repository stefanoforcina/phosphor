from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from interface.font_manager import load_application_fonts
from interface.playlist_track import PlaylistTrackWidget


class PlaylistWidget(QWidget):
    """Vintage segmented music playlist."""

    selection_changed = Signal(object)

    def __init__(self, parent=None, panel_factory=None):
        super().__init__(parent)

        self.panel_factory = panel_factory

        self.fonts = load_application_fonts()
        self.tracks = []
        self.selected_track = None
        self.current_track = None

        self.create_interface()

    def create_interface(self):
        """Build the playlist interface."""

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # Playlist content
        playlist_content = QWidget()
        main_layout.addWidget(self.panel_factory(playlist_content))

        housing_layout = QVBoxLayout(playlist_content)
        housing_layout.setContentsMargins(8, 8, 8, 8)

        # Scrollable track list
        self.scroll_area = QScrollArea()
        self.scroll_area.setStyleSheet("background: transparent; border: none;")

        self.scroll_area.viewport().setStyleSheet(
            "background: transparent; border: none;"
        )
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QScrollArea.Shape.NoFrame)
        self.scroll_area.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        self.track_container = QWidget()
        self.track_container.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.track_layout = QVBoxLayout(self.track_container)
        self.track_layout.setContentsMargins(2, 2, 2, 2)
        self.track_layout.setSpacing(4)
        self.track_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        self.scroll_area.setWidget(self.track_container)
        housing_layout.addWidget(self.scroll_area)

    def add_track(self, artist, title, file_path=None):
        """Add a track to the playlist."""

        track = PlaylistTrackWidget(
            font_family=self.fonts["alphanumeric"],
            artist=artist,
            title=title,
            file_path=file_path,
        )

        track.clicked.connect(lambda t=track: self.select_track(t))

        self.track_layout.addWidget(track)
        self.tracks.append(track)

        return track

    def select_track(self, track):
        """Select a track and clear the previous selection."""

        if track not in self.tracks:
            return

        if self.selected_track is not None:
            self.selected_track.set_selected(False)

        self.selected_track = track
        self.selected_track.set_selected(True)

        self.selection_changed.emit(track)

    def set_current_track(self, track):
        """Set the currently playing track."""

        if track is not None and track not in self.tracks:
            return

        if self.current_track is not None:
            self.current_track.set_playing(False)

        self.current_track = track

        if self.current_track is not None:
            self.current_track.set_playing(True)
