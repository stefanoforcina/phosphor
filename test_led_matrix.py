import math
import sys

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget

from interface.led_matrix import LEDMatrix

app = QApplication(sys.argv)

window = QMainWindow()
window.setWindowTitle("RetroWave - Animated Oscilloscope")
window.resize(900, 300)

container = QWidget()
layout = QVBoxLayout(container)

matrix_widget = LEDMatrix()
layout.addWidget(matrix_widget)

window.setCentralWidget(container)


# Animation parameters
phase = 0.0


def update_waveform():
    global phase

    waveform = []

    sample_count = 200

    for i in range(sample_count):
        position = i / sample_count

        # Moving waveform
        wave = abs(math.sin(position * math.pi * 5 + phase))

        # Slowly changing amplitude envelope
        envelope = 0.35 + 0.65 * abs(math.sin(phase * 0.35))

        # Add a secondary component for a more organic signal
        secondary = 0.25 * abs(math.sin(position * math.pi * 11 - phase * 1.5))

        value = min(1.0, (wave * envelope) + secondary)

        waveform.append(value)

    matrix_widget.set_waveform(waveform)

    phase += 0.12


# Update approximately 30 times per second
timer = QTimer()

timer.timeout.connect(update_waveform)
timer.start(33)


# Initial waveform
update_waveform()

window.show()

sys.exit(app.exec())
