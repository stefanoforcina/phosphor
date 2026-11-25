from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import (
    QColor,
    QLinearGradient,
    QPainter,
    QPen,
)
from PySide6.QtWidgets import QWidget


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
        margin = 10
        gap = 4
        led_height = 6

        available_width = self.width() - (margin * 2)
        led_width = (available_width - (gap * (self.led_count - 1))) / self.led_count

        led_y = (self.height() - led_height) / 2

        # Number of illuminated LEDs
        active_count = int(self.progress * self.led_count)

        for index in range(self.led_count):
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
                    pen = QPen(
                        QColor(138, 255, 181, alpha),
                        width,
                    )
                    painter.setPen(pen)
                    painter.setBrush(Qt.BrushStyle.NoBrush)
                    painter.drawRoundedRect(rect, 2, 2)

                # Illuminated LED
                gradient = QLinearGradient(
                    rect.topLeft(),
                    rect.bottomLeft(),
                )

                gradient.setColorAt(0.0, QColor("#C0FFD2"))
                gradient.setColorAt(0.4, QColor("#8AFFB5"))
                gradient.setColorAt(1.0, QColor("#42C879"))

                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(gradient)
                painter.drawRoundedRect(rect, 1, 1)

            else:
                # Inactive LED
                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(QColor("#193126"))
                painter.drawRoundedRect(rect, 1, 1)

        painter.end()
