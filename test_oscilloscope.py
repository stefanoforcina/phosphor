import math
import sys

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication, QVBoxLayout, QWidget

from interface.oscilloscope import Oscilloscope


class OscilloscopeTest(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("RetroWave - Oscilloscope Test")
        self.resize(900, 350)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        self.oscilloscope = Oscilloscope(channel="L")
        layout.addWidget(self.oscilloscope)

        self.phase = 0.0

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_waveform)
        self.timer.start(33)

    def update_waveform(self):

        values = []

        for i in range(100):
            x = i / 100

            value = 0.55 * math.sin(2 * math.pi * 3 * x + self.phase) + 0.25 * math.sin(
                2 * math.pi * 7 * x + self.phase * 1.5
            )

            value = abs(value)
            values.append(min(1.0, value))

        self.oscilloscope.set_waveform(values)

        self.phase += 0.08


if __name__ == "__main__":
    app = QApplication(sys.argv)

    window = OscilloscopeTest()
    window.show()

    sys.exit(app.exec())
