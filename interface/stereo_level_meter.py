from pathlib import Path

from PySide6.QtCore import QRectF, QSize, Qt
from PySide6.QtGui import QColor, QFont, QFontDatabase, QPainter, QPen
from PySide6.QtWidgets import QWidget

from constants import LED_GAP, LED_HEIGHT, LED_MARGIN, LED_WIDTH


class StereoLevelMeter(QWidget):
    """Vintage stereo LED level meter."""

    def __init__(self, led_count=32, parent=None):
        super().__init__(parent)

        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        self.led_count = led_count
        self.left_level = 0.0
        self.right_level = 0.0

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
            font_families = QFontDatabase.applicationFontFamilies(font_id)
            self.technical_font = font_families[0]
        else:
            self.technical_font = "Sans Serif"

        self.setMinimumHeight(100)
        self.setMinimumWidth(300)

    def sizeHint(self):
        return QSize(600, 100)

    def set_levels(self, left, right):
        """Set stereo levels between 0.0 and 1.0."""
        self.left_level = max(0.0, min(1.0, left))
        self.right_level = max(0.0, min(1.0, right))
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Layout
        label_width = 24
        left_margin = 10
        right_margin = 10

        # Vertical centering
        group_height = 100
        vertical_offset = (self.height() - group_height) / 2

        top_margin = 50 + vertical_offset
        row_spacing = 48

        bar_width = self.width() - label_width - left_margin - right_margin

        # LED dimensions
        led_gap = LED_GAP
        led_height = LED_HEIGHT
        led_width = LED_WIDTH

        # Dynamic LED count
        available_width = bar_width - (LED_MARGIN * 2)

        led_count = int((available_width + led_gap) / (led_width + led_gap))
        green_count = int(led_count * 0.50)
        yellow_count = int(led_count * 0.30)

        # Instrument title
        title_font = QFont(self.technical_font, 10)
        painter.setFont(title_font)
        painter.setPen(QColor("#9BA89E"))

        title_rect = QRectF(
            0,
            vertical_offset,
            self.width(),
            20,
        )

        painter.drawText(
            title_rect,
            Qt.AlignmentFlag.AlignCenter,
            "PEAK METER",
        )

        # Static dB scale
        scale_font = QFont(self.technical_font, 7)
        painter.setFont(scale_font)
        painter.setPen(QColor("#778078"))

        # Static dB scale for both channels
        scale_font = QFont(self.technical_font, 7)
        painter.setFont(scale_font)
        painter.setPen(QColor("#778078"))

        scale_labels = [
            ("-60 dBFS", 0.0),
            ("-48", 0.17),
            ("-36", 0.34),
            ("-24", 0.51),
            ("-18", 0.68),
            ("-12", 0.81),
            ("-6", 0.93),
            ("0", 1.0),
        ]

        scale_positions = [
            top_margin - 9,
            top_margin + row_spacing - 9,
        ]

        for scale_y in scale_positions:
            for text, position in scale_labels:
                x = left_margin + label_width + position * bar_width

                painter.drawText(
                    int(x - 10),
                    int(scale_y),
                    text,
                )

        # Stereo channels
        channels = [
            ("L", self.left_level, top_margin),
            ("R", self.right_level, top_margin + row_spacing),
        ]

        for label, level, y in channels:
            # Channel label
            label_font = QFont(self.technical_font, 8)
            painter.setFont(label_font)
            painter.setPen(QColor("#B5B8B6"))

            label_rect = QRectF(
                5,
                y - 4,
                label_width,
                led_height + 8,
            )

            painter.drawText(
                label_rect,
                Qt.AlignmentFlag.AlignCenter,
                label,
            )

            # Number of illuminated LEDs
            active_count = int(level * led_count)

            for index in range(led_count):
                x = (
                    left_margin
                    + label_width
                    + LED_MARGIN
                    + index * (led_width + led_gap)
                )

                led_rect = QRectF(
                    x,
                    y,
                    led_width,
                    led_height,
                )

                # Color zones
                if index < green_count:
                    active_color = QColor("#42C879")
                    inactive_color = QColor("#193126")

                elif index < green_count + yellow_count:
                    active_color = QColor("#FFD84A")
                    inactive_color = QColor("#39351C")

                else:
                    active_color = QColor("#FF4545")
                    inactive_color = QColor("#3B1D1D")

                if index < active_count:
                    # LED glow
                    for width, alpha in [
                        (8, 18),
                        (5, 30),
                        (3, 45),
                    ]:
                        glow_color = QColor(active_color)
                        glow_color.setAlpha(alpha)

                        pen = QPen(glow_color, width)
                        painter.setPen(pen)
                        painter.setBrush(Qt.BrushStyle.NoBrush)

                        painter.drawRoundedRect(
                            led_rect,
                            2,
                            2,
                        )

                    # Illuminated LED
                    painter.setPen(Qt.PenStyle.NoPen)
                    painter.setBrush(active_color)

                    painter.drawRoundedRect(
                        led_rect,
                        1,
                        1,
                    )

                else:
                    # Visible inactive LED
                    painter.setPen(Qt.PenStyle.NoPen)
                    painter.setBrush(inactive_color)

                    painter.drawRoundedRect(
                        led_rect,
                        1,
                        1,
                    )

        painter.end()
