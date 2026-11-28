import math
import subprocess

import numpy as np
from PySide6.QtCore import QObject, QUrl, Signal
from PySide6.QtMultimedia import (
    QAudioBufferOutput,
    QAudioOutput,
    QMediaPlayer,
)


class AudioPlayer(QObject):
    """Audio playback engine for RetroWave Audio Player."""

    FFT_BAND_COUNT = 24
    FFT_MIN_FREQUENCY = 20.0
    FFT_MAX_FREQUENCY = 20000.0
    FFT_SMOOTHING = 0.35

    position_changed = Signal(int)
    duration_changed = Signal(int)
    playback_state_changed = Signal(object)
    media_status_changed = Signal(object)
    error_occurred = Signal(object, str)
    stereo_levels = Signal(float, float)
    stereo_balance_levels = Signal(float, float)
    spectrum_values = Signal(list)
    stereo_waveforms = Signal(list, list)
    stereo_peaks_dbfs = Signal(float, float)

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
        self.spectrum_smoothed = np.zeros(self.FFT_BAND_COUNT, dtype=float)
        self.visualization_enabled = False
        self.player.positionChanged.connect(self.position_changed.emit)
        self.player.durationChanged.connect(self.duration_changed.emit)
        self.player.playbackStateChanged.connect(self.playback_state_changed.emit)
        self.player.mediaStatusChanged.connect(self.media_status_changed.emit)
        self.player.mediaStatusChanged.connect(self.handle_media_status)
        self.player.errorOccurred.connect(self.error_occurred.emit)

    def get_system_volume(self):
        """Return the current system volume as a value between 0.0 and 1.0."""
        try:
            output = subprocess.check_output(
                ["pactl", "get-sink-volume", "@DEFAULT_SINK@"], text=True
            )

            for line in output.splitlines():
                if "front-left:" in line:
                    volume_text = line.split("/")[1].strip().replace("%", "")
                    return float(volume_text) / 100.0

        except (subprocess.CalledProcessError, FileNotFoundError):
            return 1.0

        return 1.0

    def calculate_spectrum(self, samples, sample_rate):
        """Calculate normalized logarithmic FFT bands from audio samples."""

        if len(samples) < 2:
            return [0.0] * self.FFT_BAND_COUNT

        samples = np.asarray(samples, dtype=float)

        # Remove DC offset
        samples -= np.mean(samples)

        # Apply Hann window
        window = np.hanning(len(samples))
        samples *= window

        # FFT
        fft_values = np.fft.rfft(samples)
        magnitudes = np.abs(fft_values)

        frequencies = np.fft.rfftfreq(len(samples), d=1.0 / sample_rate)

        # Logarithmic frequency bands
        band_edges = np.logspace(
            np.log10(self.FFT_MIN_FREQUENCY),
            np.log10(self.FFT_MAX_FREQUENCY),
            self.FFT_BAND_COUNT + 1,
        )

        spectrum = []

        for i in range(self.FFT_BAND_COUNT):
            lower = band_edges[i]
            upper = band_edges[i + 1]

            mask = (frequencies >= lower) & (frequencies < upper)

            if np.any(mask):
                magnitude = np.max(magnitudes[mask])
            else:
                magnitude = 0.0

            spectrum.append(magnitude)

        spectrum = np.asarray(spectrum)

        # Normalize spectrum
        maximum = np.max(spectrum)

        if maximum > 0:
            spectrum /= maximum

        # Temporal smoothing
        self.spectrum_smoothed = (
            self.FFT_SMOOTHING * spectrum
            + (1.0 - self.FFT_SMOOTHING) * self.spectrum_smoothed
        )

        return self.spectrum_smoothed.tolist()

    def analyze_audio_buffer(self, buffer):
        """Analyze decoded audio and emit normalized stereo levels."""

        if not self.visualization_enabled:
            return

        if not buffer.isValid():
            self.stereo_levels.emit(0.0, 0.0)
            self.stereo_balance_levels.emit(0.0, 0.0)
            self.stereo_peaks_dbfs.emit(-60.0, -60.0)
            return

        audio_format = buffer.format()
        channel_count = audio_format.channelCount()
        bytes_per_sample = audio_format.bytesPerSample()
        sample_rate = audio_format.sampleRate()

        if channel_count < 1 or bytes_per_sample < 1:
            return

        buffer_data = buffer.constData()
        buffer_size = len(buffer_data)

        left_peak = 0.0
        right_peak = 0.0

        left_samples = []
        right_samples = []
        fft_samples = []

        frame_size = bytes_per_sample * channel_count

        # Analyze interleaved audio samples
        for offset in range(0, buffer_size, frame_size):
            frame_samples = []

            for channel in range(min(channel_count, 2)):
                sample_offset = offset + bytes_per_sample * channel

                sample = audio_format.normalizedSampleValue(buffer_data[sample_offset:])

                frame_samples.append(sample)
                fft_samples.append(sample)

                peak = abs(sample)

                if channel == 0:
                    left_peak = max(left_peak, peak)
                else:
                    right_peak = max(right_peak, peak)

            # Store waveform samples
            if channel_count >= 2:
                left_samples.append(frame_samples[0])
                right_samples.append(frame_samples[1])
            else:
                left_samples.append(frame_samples[0])
                right_samples.append(frame_samples[0])

        # Create a mono signal for spectrum analysis
        if channel_count >= 2:
            fft_samples = fft_samples[::channel_count]

        # Mono tracks use the same signal for both channels
        if channel_count == 1:
            right_peak = left_peak

        # Helper function to normalize amplitude
        def amplitude_to_level(amplitude):
            """Convert amplitude to a logarithmic normalized level."""
            if amplitude <= 0.0:
                return 0.0

            db = 20.0 * math.log10(amplitude)

            # Map -60 dBFS to 0.0 and 0 dBFS to 1.0
            return max(0.0, min(1.0, (db + 60.0) / 60.0))

        # Calculate stereo balance from raw audio peaks
        balance_left = amplitude_to_level(left_peak)
        balance_right = amplitude_to_level(right_peak)

        self.stereo_balance_levels.emit(balance_left, balance_right)

        # Apply system volume to the analyzed signal
        system_volume = self.get_system_volume()

        left_peak *= system_volume
        right_peak *= system_volume

        # Convert peak amplitude to dBFS
        def peak_to_dbfs(peak):
            """Convert amplitude to dBFS."""
            if peak <= 0.0:
                return -60.0

            return max(-60.0, 20.0 * math.log10(peak))

        left_peak_dbfs = peak_to_dbfs(left_peak)
        right_peak_dbfs = peak_to_dbfs(right_peak)

        # Emit stereo peak values
        self.stereo_peaks_dbfs.emit(left_peak_dbfs, right_peak_dbfs)

        # Levels affected by playback volume (Peak Meter)
        volume = self.audio_output.volume()

        left_level = amplitude_to_level(left_peak * volume)
        right_level = amplitude_to_level(right_peak * volume)

        self.stereo_levels.emit(left_level, right_level)

        # Calculate and emit spectrum values
        spectrum = self.calculate_spectrum(fft_samples, sample_rate)

        self.spectrum_values.emit(spectrum)

        # Emit stereo waveform samples
        self.stereo_waveforms.emit(left_samples, right_samples)

    def handle_media_status(self, status):
        """Handle media status changes."""
        if status == self.player.MediaStatus.EndOfMedia:
            self.stop()

    def load(self, file_path):
        """Load an audio file into the player."""
        self.player.setSource(QUrl.fromLocalFile(file_path))

    def play(self):
        """Start or resume audio playback."""
        self.visualization_enabled = True
        self.player.play()

    def pause(self):
        """Pause audio playback."""
        self.visualization_enabled = False
        self.player.pause()
        self.stereo_levels.emit(0.0, 0.0)
        self.spectrum_smoothed = np.zeros(self.FFT_BAND_COUNT, dtype=float)
        self.spectrum_values.emit([0.0] * self.FFT_BAND_COUNT)

    def stop(self):
        """Stop audio playback."""
        self.visualization_enabled = False
        self.player.stop()
        self.stereo_levels.emit(0.0, 0.0)
        self.spectrum_smoothed = np.zeros(self.FFT_BAND_COUNT, dtype=float)
        self.spectrum_values.emit([0.0] * self.FFT_BAND_COUNT)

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
