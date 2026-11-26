import math

from PySide6.QtCore import QObject, QUrl, Signal
from PySide6.QtMultimedia import (
    QAudioBufferOutput,
    QAudioOutput,
    QMediaPlayer,
)


class AudioPlayer(QObject):
    """Audio playback engine for RetroWave Audio Player."""

    position_changed = Signal(int)
    duration_changed = Signal(int)
    playback_state_changed = Signal(object)
    media_status_changed = Signal(object)
    error_occurred = Signal(object, str)
    stereo_levels = Signal(float, float)

    def __init__(self, parent=None):
        super().__init__(parent)

        self.audio_output = QAudioOutput()
        self.audio_output.setVolume(0.5)

        self.player = QMediaPlayer()
        self.player.setAudioOutput(self.audio_output)

        # Audio buffer output for visualization
        self.audio_buffer_output = QAudioBufferOutput(self)
        self.player.setAudioBufferOutput(self.audio_buffer_output)

        self.audio_buffer_output.audioBufferReceived.connect(self.analyze_audio_buffer)

        self.player.positionChanged.connect(self.position_changed.emit)
        self.player.durationChanged.connect(self.duration_changed.emit)
        self.player.playbackStateChanged.connect(self.playback_state_changed.emit)
        self.player.mediaStatusChanged.connect(self.media_status_changed.emit)
        self.player.errorOccurred.connect(self.error_occurred.emit)

    def analyze_audio_buffer(self, buffer):
        """Analyze decoded audio and emit normalized stereo levels."""

        if not buffer.isValid():
            self.stereo_levels.emit(0.0, 0.0)
            return

        audio_format = buffer.format()
        channel_count = audio_format.channelCount()
        bytes_per_sample = audio_format.bytesPerSample()

        if channel_count < 1 or bytes_per_sample < 1:
            return

        buffer_data = buffer.constData()
        buffer_size = len(buffer_data)

        left_peak = 0.0
        right_peak = 0.0

        frame_size = bytes_per_sample * channel_count

        # Analyze interleaved audio samples
        for offset in range(0, buffer_size, frame_size):
            for channel in range(min(channel_count, 2)):
                sample_offset = offset + bytes_per_sample * channel

                sample = audio_format.normalizedSampleValue(buffer_data[sample_offset:])

                peak = abs(sample)

                if channel == 0:
                    left_peak = max(left_peak, peak)
                else:
                    right_peak = max(right_peak, peak)

        # Mono tracks use the same signal for both channels
        if channel_count == 1:
            right_peak = left_peak

        # Convert amplitude to a -60 dB to 0 dB display range
        def amplitude_to_level(amplitude):
            if amplitude <= 0.0:
                return 0.0

            db = 20.0 * math.log10(amplitude)

            if db <= -60.0:
                return 0.0

            return (db + 60.0) / 60.0

        left_level = amplitude_to_level(left_peak)
        right_level = amplitude_to_level(right_peak)

        self.stereo_levels.emit(left_level, right_level)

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
