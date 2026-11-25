from PySide6.QtCore import QObject, QUrl, Signal
from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer


class AudioPlayer(QObject):
    """Audio playback engine for RetroWave Audio Player."""

    position_changed = Signal(int)
    duration_changed = Signal(int)
    playback_state_changed = Signal(object)
    media_status_changed = Signal(object)
    error_occurred = Signal(object, str)

    def __init__(self, parent=None):
        super().__init__(parent)

        self.audio_output = QAudioOutput()
        self.audio_output.setVolume(0.5)

        self.player = QMediaPlayer()
        self.player.setAudioOutput(self.audio_output)

        self.player.positionChanged.connect(self.position_changed.emit)
        self.player.durationChanged.connect(self.duration_changed.emit)
        self.player.playbackStateChanged.connect(self.playback_state_changed.emit)
        self.player.mediaStatusChanged.connect(self.media_status_changed.emit)
        self.player.errorOccurred.connect(self.error_occurred.emit)

    def load(self, file_path):
        """Load an audio file into the player."""
        self.player.setSource(QUrl.fromLocalFile(file_path))

    def play(self):
        """Start or resume audio playback."""
        self.player.play()

    def pause(self):
        """Pause audio playback."""
        self.player.pause()

    def stop(self):
        """Stop audio playback."""
        self.player.stop()

    def set_position(self, position):
        """Set the playback position in milliseconds."""
        self.player.setPosition(position)

    def rewind(self):
        """Move playback backward by 10 seconds."""
        current_position = self.player.position()
        new_position = max(0, current_position - 10000)
        self.player.setPosition(new_position)

    def fast_forward(self):
        """Move playback forward by 10 seconds."""
        current_position = self.player.position()
        duration = self.player.duration()

        new_position = min(duration, current_position + 10000)
        self.player.setPosition(new_position)

    def set_volume(self, volume):
        """Set audio volume between 0.0 and 1.0."""
        volume = max(0.0, min(1.0, volume))
        self.audio_output.setVolume(volume)
