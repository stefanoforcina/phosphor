from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QWidget

from constants import (
    LED_GAP,
    LED_HEIGHT,
    LED_MARGIN,
    LED_WIDTH,
    MAX_COLUMNS,
    MAX_ROWS,
)

# Oscilloscope LED colors
LED_ACTIVE_50 = QColor("#FFB347")
LED_ACTIVE_30 = QColor("#E58A2B")
LED_ACTIVE_20 = QColor("#99551F")

LED_INACTIVE_50 = QColor("#75552F")
LED_INACTIVE_30 = QColor("#62452A")
LED_INACTIVE_20 = QColor("#493522")


# Pre-created glow pens to avoid creating them during every frame
def create_glow_pens(color):
    pens = []

    for glow_width, alpha in (
        (8, 18),
        (5, 30),
        (3, 45),
    ):
        glow_color = QColor(color)
        glow_color.setAlpha(alpha)

        pens.append(
            QPen(
                glow_color,
                glow_width,
                Qt.PenStyle.SolidLine,
            )
        )

    return pens


GLOW_PENS_50 = create_glow_pens(LED_ACTIVE_50)
GLOW_PENS_30 = create_glow_pens(LED_ACTIVE_30)
GLOW_PENS_20 = create_glow_pens(LED_ACTIVE_20)


class LEDMatrix(QWidget):
    """
    Reusable LED matrix display.

    Supports:
    - Generic LED matrices
    - Mirrored oscilloscope waveforms
    - Three fixed violet color levels
    - Spectrum Analyzer-style glow
    """

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        self.matrix = []
        self.waveform = None

        self.setMinimumSize(100, 50)

    def set_matrix(self, matrix):
        """Set a generic LED matrix."""
        self.matrix = matrix
        self.waveform = None
        self.update()

    def set_waveform(self, values):
        """Set waveform values using absolute amplitude with sensitivity boost."""

        values = list(values)

        if not values:
            values = [0.0]

        # Increase waveform sensitivity
        sensitivity = 2.5

        self.waveform = [min(1.0, abs(float(value)) * sensitivity) for value in values]

        self.matrix = []
        self.update()

    def _get_waveform_values(self, columns):
        """Resample waveform values to match the LED columns."""

        if not self.waveform:
            return [0.0] * columns

        if len(self.waveform) == 1:
            return [self.waveform[0]] * columns

        values = []

        for column in range(columns):
            position = column * (len(self.waveform) - 1) / max(1, columns - 1)

            lower = int(position)
            upper = min(lower + 1, len(self.waveform) - 1)

            fraction = position - lower

            value = (
                self.waveform[lower] * (1 - fraction) + self.waveform[upper] * fraction
            )

            values.append(value)

        return values

    def paintEvent(self, event):

        painter = QPainter(self)

        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        available_width = self.width() - (LED_MARGIN * 2)
        available_height = self.height() - (LED_MARGIN * 2)

        pitch_x = LED_WIDTH + LED_GAP
        pitch_y = LED_HEIGHT + LED_GAP

        columns = min(MAX_COLUMNS, max(1, available_width // pitch_x))
        rows = min(MAX_ROWS, max(1, available_height // pitch_y))

        matrix_width = columns * pitch_x - LED_GAP
        matrix_height = rows * pitch_y - LED_GAP

        start_x = (self.width() - matrix_width) / 2
        start_y = (self.height() - matrix_height) / 2

        waveform_values = None

        if self.waveform is not None:
            waveform_values = self._get_waveform_values(columns)

        center_y = (rows - 1) / 2
        max_distance = max(0.5, center_y)

        for row in range(rows):
            for column in range(columns):
                x = start_x + column * pitch_x
                y = start_y + row * pitch_y

                rect = QRectF(
                    x,
                    y,
                    LED_WIDTH,
                    LED_HEIGHT,
                )

                active_color = None
                glow_pens = None

                distance = abs(row - center_y)
                normalized_distance = distance / max_distance

                # Waveform mode
                if waveform_values is not None:
                    amplitude = waveform_values[column]

                    # Active LED
                    if normalized_distance <= amplitude:
                        relative_distance = distance / max(
                            0.001,
                            amplitude * max_distance,
                        )

                        if relative_distance <= 0.50:
                            active_color = LED_ACTIVE_50
                            glow_pens = GLOW_PENS_50

                        elif relative_distance <= 0.80:
                            active_color = LED_ACTIVE_30
                            glow_pens = GLOW_PENS_30

                        else:
                            active_color = LED_ACTIVE_20
                            glow_pens = GLOW_PENS_20

                # Generic matrix mode
                elif (
                    row < len(self.matrix)
                    and column < len(self.matrix[row])
                    and self.matrix[row][column]
                ):
                    active_color = LED_ACTIVE_50
                    glow_pens = GLOW_PENS_50

                # Draw LED
                if active_color is not None:
                    # Glow effect using cached pens
                    for glow_pen in glow_pens:
                        painter.setPen(glow_pen)
                        painter.setBrush(Qt.BrushStyle.NoBrush)

                        painter.drawRoundedRect(
                            rect,
                            2,
                            2,
                        )

                    # Draw the actual LED
                    painter.setPen(Qt.PenStyle.NoPen)
                    painter.setBrush(active_color)

                else:
                    # Inactive LED
                    painter.setPen(Qt.PenStyle.NoPen)

                    if normalized_distance <= 0.50:
                        inactive_color = LED_INACTIVE_50

                    elif normalized_distance <= 0.80:
                        inactive_color = LED_INACTIVE_30

                    else:
                        inactive_color = LED_INACTIVE_20

                    painter.setBrush(inactive_color)

                painter.drawRoundedRect(
                    rect,
                    1,
                    1,
                )
        painter.end()
