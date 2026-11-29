from pathlib import Path

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor, QFont, QFontDatabase
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)

from interface.led_matrix import LEDMatrix


class Oscilloscope(QWidget):
    """RetroWave LED oscilloscope display."""

    def __init__(self, channel="L", parent=None):
        super().__init__(parent)

        self.channel = channel.upper()

        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        # Load technical font
        font_path = (
            Path(__file__).resolve().parent.parent
            / "resources"
            / "fonts"
            / "technical"
            / "Michroma-Regular.ttf"
        )

        font_id = QFontDatabase.addApplicationFont(str(font_path))

        if font_id != -1:
            families = QFontDatabase.applicationFontFamilies(font_id)
            self.technical_font = families[0] if families else "Sans Serif"
        else:
            self.technical_font = "Sans Serif"

        # Colors
        self.color_label = QColor("#9BA89E")
        self.color_value = QColor("#8AFFB5")

        # Main layout
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(8, 6, 8, 6)
        self.main_layout.setSpacing(4)

        # Header
        self.header_layout = QHBoxLayout()

        self.title_label = QLabel(
            "Oscilloscope Left" if self.channel == "L" else "Oscilloscope Right"
        )

        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title_label.setStyleSheet("color: #9BA89E;")
        self.title_label.setFont(QFont(self.technical_font, 10))

        self.header_layout.addStretch()
        self.header_layout.addWidget(self.title_label)
        self.header_layout.addStretch()

        self.main_layout.addLayout(self.header_layout)

        # Peak information
        self.peak_layout = QHBoxLayout()
        self.peak_layout.setContentsMargins(0, 0, 8, 0)

        self.peak_name_label = QLabel("Peak")

        self.peak_number_label = QLabel("--.-")
        self.peak_unit_label = QLabel("dBFS")

        self.peak_name_label.setFont(QFont(self.technical_font, 8))
        self.peak_number_label.setFont(QFont(self.technical_font, 8))
        self.peak_unit_label.setFont(QFont(self.technical_font, 8))

        self.peak_name_label.setStyleSheet("color: #9BA89E;")
        self.peak_number_label.setStyleSheet("color: #9BA89E;")
        self.peak_unit_label.setStyleSheet("color: #9BA89E;")

        # Fixed number width to prevent movement
        self.peak_number_label.setFixedWidth(52)
        self.peak_number_label.setAlignment(
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
        )

        self.peak_unit_label.setFixedWidth(55)
        self.peak_unit_label.setAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        )

        # Peak readout layout
        self.peak_readout_layout = QHBoxLayout()
        self.peak_readout_layout.setSpacing(4)

        self.peak_readout_layout.addWidget(self.peak_number_label)
        self.peak_readout_layout.addWidget(self.peak_unit_label)

        # Peak hold configuration
        self.peak_display_value = None
        self.peak_hold_ticks = 12  # 600 ms at 50 ms intervals
        self.peak_hold_counter = 0

        self.peak_timer = QTimer(self)
        self.peak_timer.setInterval(50)
        self.peak_timer.timeout.connect(self.update_peak_display)
        self.peak_timer.start()

        self.peak_layout.addWidget(self.peak_name_label)
        self.peak_layout.addLayout(self.peak_readout_layout)
        self.peak_layout.addStretch()

        self.main_layout.addLayout(self.peak_layout)

        # LED matrix
        self.led_matrix = LEDMatrix(self)

        self.main_layout.addWidget(
            self.led_matrix,
            stretch=1,
        )

        # Time base information
        self.time_layout = QHBoxLayout()

        self.time_name_label = QLabel("Time Base")
        self.time_value_label = QLabel("20 ms")

        self.time_name_label.setFont(QFont(self.technical_font, 8))
        self.time_value_label.setFont(QFont(self.technical_font, 9))

        self.time_name_label.setStyleSheet("color: #9BA89E;")

        self.time_value_label.setStyleSheet("color: #9BA89E;")

        self.time_layout.addWidget(self.time_name_label)
        self.time_layout.addWidget(self.time_value_label)
        self.time_layout.addStretch()

        self.main_layout.addLayout(self.time_layout)

    def set_peak(self, value):
        """Update peak hold value in dBFS."""

        if self.peak_display_value is None or value > self.peak_display_value:
            self.peak_display_value = value
            self.peak_hold_counter = self.peak_hold_ticks

            self.peak_number_label.setText(f"{self.peak_display_value:.1f}")

    def update_peak_display(self):
        """Apply peak hold and gradual decay."""

        if self.peak_display_value is None:
            return

        # Keep the peak value visible during the hold period
        if self.peak_hold_counter > 0:
            self.peak_hold_counter -= 1
            return

        # Gradually decrease the displayed peak
        self.peak_display_value -= 0.8

        # Limit the display to -60 dBFS
        if self.peak_display_value < -60.0:
            self.peak_display_value = -60.0

        self.peak_number_label.setText(f"{self.peak_display_value:.1f}")

    def set_time_base(self, value):
        """Update time base value in milliseconds."""
        self.time_value_label.setText(f"{value:g} ms")

    def set_waveform(self, values):
        """Update LED matrix waveform."""
        self.led_matrix.set_waveform(values)

    def reset_display(self):
        """Reset oscilloscope display when playback is inactive."""

        self.peak_display_value = None
        self.peak_hold_counter = 0

        self.peak_number_label.setText("-.--")
        self.time_value_label.setText("20 ms")

        self.peak_timer.stop()
        self.led_matrix.set_waveform([])
