from PySide6.QtCore import QRectF, QSize, Qt
from PySide6.QtGui import QColor, QLinearGradient, QPainter, QPen
from PySide6.QtWidgets import QWidget


class PlaybackLED(QWidget):
    """Red playback indicator with a soft LED glow."""

    def __init__(self, parent=None):
        super().__init__(parent)

        self.active = False

        self.led_width = 18
        self.led_height = 6

        self.setFixedSize(self.sizeHint())

    def sizeHint(self):
        """Return the recommended LED size."""
        return QSize(self.led_width + 16, 28)

    def set_active(self, active):
        """Set the playback LED state."""
        self.active = active
        self.update()

    def paintEvent(self, event):
        """Draw the red playback LED."""

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        if self.active:
            rect = QRectF(
                8,
                (self.height() - self.led_height) / 2,
                self.led_width,
                self.led_height,
            )

            # Soft red LED glow
            for width, alpha in [
                (8, 18),
                (5, 30),
                (3, 45),
            ]:
                pen = QPen(
                    QColor(255, 48, 48, alpha),
                    width,
                )
                painter.setPen(pen)
                painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.drawRoundedRect(rect, 2, 2)

            # Illuminated red LED
            gradient = QLinearGradient(
                rect.topLeft(),
                rect.bottomLeft(),
            )

            gradient.setColorAt(0.0, QColor("#FFAAAA"))
            gradient.setColorAt(0.4, QColor("#FF3030"))
            gradient.setColorAt(1.0, QColor("#C00000"))

            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(gradient)
            painter.drawRoundedRect(rect, 1, 1)

        painter.end()
