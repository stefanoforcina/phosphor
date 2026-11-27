from pathlib import Path

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import (
    QColor,
    QFont,
    QFontDatabase,
    QPainter,
    QPen,
)
from PySide6.QtWidgets import QWidget

from constants import (
    LED_GAP,
    LED_HEIGHT,
    LED_MARGIN,
    LED_WIDTH,
)

LED_COLOR = "#168BFF"
LED_COLOR_DIM = "#0B2945"


class StereoBalance(QWidget):
    """Stereo balance LED display."""

    def __init__(self, parent=None):
        super().__init__(parent)

        self.led_count = 0
        self.balance = 0.0
        self.active_leds = 0
        self.display_balance = 0
        self.setMinimumHeight(40)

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

    def resizeEvent(self, event):
        """Recalculate the display when the widget is resized."""

        super().resizeEvent(event)

        self.led_count = self.calculate_led_count()

        half_count = self.led_count // 2

        self.active_leds = (
            max(1, int(abs(self.balance) * half_count)) if self.balance != 0 else 0
        )

        self.update()

    def paintEvent(self, event):
        """Draw the stereo balance LED display."""

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Layout
        title_height = 25
        title_spacing = 15

        labels_height = 20
        value_height = 25

        display_height = LED_HEIGHT

        total_height = (
            title_height + title_spacing + display_height + labels_height + value_height
        )

        vertical_offset = (self.height() - total_height) / 2

        title_y = vertical_offset
        led_y = title_y + title_height + title_spacing
        labels_y = led_y + display_height + 5
        value_y = labels_y + labels_height

        # Title
        title_font = QFont(self.technical_font, 10)
        painter.setFont(title_font)
        painter.setPen(QColor("#9BA89E"))

        painter.drawText(
            QRectF(0, title_y, self.width(), title_height),
            Qt.AlignmentFlag.AlignCenter,
            "Stereo Balance",
        )

        # Dynamic LED layout
        led_count = self.led_count
        half_count = led_count // 2

        total_width = led_count * LED_WIDTH + (led_count - 1) * LED_GAP

        start_x = (self.width() - total_width) / 2

        # LEDs
        led_positions = []

        for index in range(led_count):
            x = start_x + index * (LED_WIDTH + LED_GAP)

            led_rect = QRectF(
                x,
                led_y,
                LED_WIDTH,
                LED_HEIGHT,
            )

            led_positions.append(led_rect)

            # Inactive LED
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(LED_COLOR_DIM))

            painter.drawRoundedRect(
                led_rect,
                1,
                1,
            )

        # Active LEDs
        if self.active_leds > 0:
            if self.balance < 0:
                # Left channel
                active_indices = range(
                    half_count - self.active_leds,
                    half_count,
                )
            else:
                # Right channel
                active_indices = range(
                    half_count,
                    half_count + self.active_leds,
                )

            for index in active_indices:
                led_rect = led_positions[index]
                active_color = QColor(LED_COLOR)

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

        # Labels
        label_font = QFont(self.technical_font, 7)
        painter.setFont(label_font)
        painter.setPen(QColor("#B5B8B6"))

        label_width = self.width() / 3

        painter.drawText(
            QRectF(0, labels_y, label_width, labels_height),
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
            "LEFT",
        )

        painter.drawText(
            QRectF(label_width, labels_y, label_width, labels_height),
            Qt.AlignmentFlag.AlignCenter,
            "CENTER",
        )

        painter.drawText(
            QRectF(
                label_width * 2,
                labels_y,
                label_width,
                labels_height,
            ),
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
            "RIGHT",
        )

        # Balance value
        balance_value = self.display_balance

        if balance_value > 0:
            balance_text = f"+{balance_value}"
        elif balance_value < 0:
            balance_text = f"{balance_value}"
        else:
            balance_text = "0"

        painter.drawText(
            QRectF(0, value_y, self.width(), value_height),
            Qt.AlignmentFlag.AlignCenter,
            balance_text,
        )

        painter.end()

    def calculate_led_count(self):
        """Calculate an even number of LEDs that fit in the available width."""

        available_width = self.width() - (LED_MARGIN * 2)

        led_size = LED_WIDTH + LED_GAP

        led_count = int((available_width + LED_GAP) / led_size)

        # Keep the LED count even for a symmetrical display
        led_count -= led_count % 2

        return max(0, led_count)

    def set_balance(self, balance, display_balance=None):
        """Set stereo balance and numeric display value."""

        self.balance = max(-1.0, min(1.0, balance))

        if display_balance is not None:
            self.display_balance = display_balance
        else:
            self.display_balance = round(self.balance * 100)

        half_count = self.led_count // 2

        self.active_leds = (
            max(1, int(abs(self.balance) * half_count)) if self.balance != 0 else 0
        )

        self.update()
