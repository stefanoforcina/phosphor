import math
import sys

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import (
    QApplication,
    QVBoxLayout,
    QWidget,
)

from interface.display_housing import DisplayHousing
from interface.stereo_level_meter import StereoLevelMeter


class StereoLevelMeterTest(QWidget):
    """Temporary test window for the stereo level meter."""

    def __init__(self):
        super().__init__()

        self.setWindowTitle("RetroWave - Stereo Level Meter Test")
        self.resize(700, 180)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)

        # Display housing
        self.housing = DisplayHousing()

        housing_layout = QVBoxLayout(self.housing)
        housing_layout.setContentsMargins(12, 10, 12, 10)

        # Stereo level meter
        self.meter = StereoLevelMeter(led_count=32)
        housing_layout.addWidget(self.meter)

        main_layout.addWidget(self.housing)

        # Simulated audio levels
        self.phase = 0.0

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_levels)
        self.timer.start(30)

    def update_levels(self):
        """Simulate stereo audio levels."""

        self.phase += 0.08

        left = abs(math.sin(self.phase))
        right = abs(math.sin(self.phase + 0.7))

        # Keep the levels within a realistic range
        left *= 0.85
        right *= 0.85

        self.meter.set_levels(left, right)


if __name__ == "__main__":
    app = QApplication(sys.argv)

    window = StereoLevelMeterTest()
    window.show()

    sys.exit(app.exec())
