from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import (
    QColor,
    QPainter,
    QPen,
)
from PySide6.QtWidgets import QWidget

from constants import LED_GAP, LED_HEIGHT, LED_MARGIN, LED_WIDTH


class LedProgressBar(QWidget):
    """Vintage LED progress indicator."""

    def __init__(
        self,
        led_count=32,
        parent=None,
    ):
        super().__init__(parent)

        self.led_count = led_count
        self.progress = 0.0

        self.setMinimumHeight(28)
        self.setMinimumWidth(200)

    def sizeHint(self):
        """Return the recommended widget size."""
        return QSize(600, 28)

    def set_progress(self, progress):
        """Update playback progress between 0.0 and 1.0."""
        self.progress = max(0.0, min(1.0, progress))
        self.update()

    def paintEvent(self, event):
        """Draw the LED progress indicator."""

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Recessed black background
        background = self.rect().adjusted(1, 1, -1, -1)

        painter.setPen(QPen(QColor("#080B09"), 1))
        painter.setBrush(QColor("#050807"))
        painter.drawRoundedRect(background, 3, 3)

        # LED dimensions
        margin = LED_MARGIN
        gap = LED_GAP
        led_width = LED_WIDTH
        led_height = LED_HEIGHT

        available_width = self.width() - (margin * 2)

        led_count = int((available_width + gap) / (led_width + gap))

        led_y = (self.height() - led_height) / 2

        # Number of illuminated LEDs
        active_count = int(self.progress * led_count)

        for index in range(led_count):
            x = margin + index * (led_width + gap)

            led_rect = (
                x,
                led_y,
                led_width,
                led_height,
            )

            from PySide6.QtCore import QRectF

            rect = QRectF(*led_rect)

            if index < active_count:
                # Soft green LED glow
                for width, alpha in [
                    (8, 18),
                    (5, 30),
                    (3, 45),
                ]:
                    glow_color = QColor("#42C879")
                    glow_color.setAlpha(alpha)
                    pen = QPen(glow_color, width)
                    painter.setPen(pen)
                    painter.setBrush(Qt.BrushStyle.NoBrush)
                    painter.drawRoundedRect(rect, 2, 2)

                # Illuminated LED
                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(QColor("#42C879"))
                painter.drawRoundedRect(rect, 1, 1)

            else:
                # Inactive LED
                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(QColor("#193126"))
                painter.drawRoundedRect(rect, 1, 1)

        painter.end()
