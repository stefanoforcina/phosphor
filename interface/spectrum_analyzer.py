import math
from pathlib import Path

from PySide6.QtCore import QRectF, QSize, Qt
from PySide6.QtGui import QColor, QFont, QFontDatabase, QFontMetrics, QPainter, QPen
from PySide6.QtWidgets import QWidget

from constants import LED_GAP, LED_HEIGHT, LED_MARGIN, LED_WIDTH


class SpectrumAnalyzer(QWidget):
    """LED-style spectrum analyzer display.

    This first version is a visual component only. It accepts normalized values
    (0.0-1.0) through set_spectrum_values(); audio FFT integration will be added
    separately.
    """

    MIN_FREQUENCY = 20.0
    MAX_FREQUENCY = 20000.0
    DEFAULT_BAND_COUNT = 24

    def __init__(self, band_count=DEFAULT_BAND_COUNT, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.band_count = max(1, int(band_count))
        self.values = [0.0] * self.band_count

        font_path = (
            Path(__file__).resolve().parent
            / "resources"
            / "fonts"
            / "technical"
            / "Michroma-Regular.ttf"
        )
        # If this file is copied into the project's interface folder, use the
        # project's resources path (one directory above interface).
        if not font_path.exists():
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

        self.setMinimumSize(320, 180)

    def sizeHint(self):
        return QSize(700, 360)

    def set_spectrum_values(self, values):
        """Set band levels as normalized values between 0.0 and 1.0."""
        values = list(values)
        if not values:
            values = [0.0]
        self.band_count = len(values)
        self.values = [max(0.0, min(1.0, float(v))) for v in values]
        self.update()

    def _frequency_edges(self, count):
        """Return logarithmically spaced band edges from 20 Hz to 20 kHz."""
        ratio = self.MAX_FREQUENCY / self.MIN_FREQUENCY
        return [self.MIN_FREQUENCY * (ratio ** (i / count)) for i in range(count + 1)]

    @staticmethod
    def _format_frequency(frequency):
        if frequency >= 1000:
            value = frequency / 1000
            return f"{value:.2f}".rstrip("0").rstrip(".") + "kHz"

        return f"{frequency:.0f}Hz"

    def _visible_band_count(self, width):
        label_font = QFont(self.technical_font, 6)
        metrics = QFontMetrics(label_font)
        # Keep enough room for the widest frequency label, while allowing
        # columns to spread evenly across the complete widget width.
        minimum_label_width = metrics.horizontalAdvance("20kHz") + 4
        inner_width = max(1, width - 2 * LED_MARGIN)
        return max(1, int(inner_width / max(LED_WIDTH, minimum_label_width)))

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        width = self.width()
        height = self.height()
        title_height = 24
        label_height = 34
        top_padding = 8
        bottom_padding = 4
        available_height = max(
            40, height - title_height - label_height - top_padding - bottom_padding
        )
        bar_top = top_padding + title_height
        bar_bottom = bar_top + available_height

        # Title
        title_font = QFont(self.technical_font, 10)
        painter.setFont(title_font)
        painter.setPen(QColor("#9BA89E"))
        title_rect = QRectF(0, 0, width, title_height)
        painter.drawText(title_rect, Qt.AlignmentFlag.AlignCenter, "SPECTRUM ANALYZER")

        # Number of columns is determined by the available width and label size.
        # Columns are then spread evenly across the full inner width.
        inner_width = max(1, width - 2 * LED_MARGIN)
        count = self._visible_band_count(width)

        # Resample the supplied values to the number of columns that can be
        # displayed at the current widget width.
        if count == 1 or self.band_count == 1:
            display_values = [self.values[0]] * count
        else:
            display_values = []
            for i in range(count):
                source_position = i * (self.band_count - 1) / (count - 1)
                lower = int(source_position)
                upper = min(lower + 1, self.band_count - 1)
                fraction = source_position - lower
                value = (
                    self.values[lower] * (1 - fraction) + self.values[upper] * fraction
                )
                display_values.append(value)

        edges = self._frequency_edges(count)
        column_pitch = inner_width / count

        # LEDs stack vertically. Color zones are 50% green, 30% yellow, 20% red.
        led_count = max(1, int((available_height + LED_GAP) / (LED_HEIGHT + LED_GAP)))
        green_count = int(led_count * 0.50)
        yellow_count = int(led_count * 0.30)

        start_x = LED_MARGIN

        for column, level in enumerate(display_values):
            center_x = start_x + (column + 0.5) * column_pitch
            x = center_x - LED_WIDTH / 2
            active_count = int(level * led_count)
            for led_index in range(led_count):
                # Bottom-up stack: index 0 is the lowest LED.
                y = bar_bottom - LED_HEIGHT - led_index * (LED_HEIGHT + LED_GAP)
                if y < bar_top:
                    break
                rect = QRectF(x, y, LED_WIDTH, LED_HEIGHT)

                if led_index < green_count:
                    active_color = QColor("#42C879")
                    inactive_color = QColor("#193126")
                elif led_index < green_count + yellow_count:
                    active_color = QColor("#FFD84A")
                    inactive_color = QColor("#39351C")
                else:
                    active_color = QColor("#FF4545")
                    inactive_color = QColor("#3B1D1D")

                if led_index < active_count:
                    for glow_width, alpha in ((8, 18), (5, 30), (3, 45)):
                        glow = QColor(active_color)
                        glow.setAlpha(alpha)
                        painter.setPen(QPen(glow, glow_width))
                        painter.setBrush(Qt.BrushStyle.NoBrush)
                        painter.drawRoundedRect(rect, 2, 2)
                    painter.setPen(Qt.PenStyle.NoPen)
                    painter.setBrush(active_color)
                else:
                    painter.setPen(Qt.PenStyle.NoPen)
                    painter.setBrush(inactive_color)
                painter.drawRoundedRect(rect, 1, 1)

        # Frequency labels alternate between two rows to prevent overlap.
        label_font = QFont(self.technical_font, 6)
        painter.setFont(label_font)
        painter.setPen(QColor("#778078"))

        row_height = label_height / 2

        for i in range(count):
            center = math.sqrt(edges[i] * edges[i + 1])
            label = self._format_frequency(center)

            row = i % 2

            # Give each label the width of two column pitches.
            label_center_x = start_x + (i + 0.5) * column_pitch

            label_rect = QRectF(
                label_center_x - column_pitch,
                bar_bottom + 2 + row * row_height,
                column_pitch * 2,
                row_height - 2,
            )

            painter.drawText(
                label_rect,
                Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop,
                label,
            )

        painter.end()
