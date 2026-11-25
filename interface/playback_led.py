from PySide6.QtCore import QRectF, QSize, Qt
from PySide6.QtGui import QColor, QPainter, QRadialGradient
from PySide6.QtWidgets import QWidget


class PlaybackLED(QWidget):
    """Circular green LED with a soft glow."""

    def __init__(self, parent=None):
        super().__init__(parent)

        self.active = False

        self.led_size = 8

        self.setFixedSize(self.sizeHint())

    def sizeHint(self):
        """Return the recommended LED size."""
        return QSize(28, 28)

    def set_active(self, active):
        """Set the LED state."""
        if self.active != active:
            self.active = active
            self.update()

    def paintEvent(self, event):
        """Draw the circular green LED."""

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        center_x = self.width() / 2
        center_y = self.height() / 2

        led_rect = QRectF(
            center_x - self.led_size / 2,
            center_y - self.led_size / 2,
            self.led_size,
            self.led_size,
        )

        if self.active:
            # Soft green glow
            for radius, alpha in [
                (12, 12),
                (10, 20),
                (8, 35),
                (6, 55),
            ]:
                glow = QRectF(
                    center_x - radius / 2,
                    center_y - radius / 2,
                    radius,
                    radius,
                )

                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(QColor(57, 255, 101, alpha))
                painter.drawEllipse(glow)

            # Illuminated green LED
            gradient = QRadialGradient(center_x, center_y, self.led_size / 2)

            gradient.setColorAt(0.0, QColor("#D8FFE2"))
            gradient.setColorAt(0.35, QColor("#8AFFB5"))
            gradient.setColorAt(0.75, QColor("#39FF65"))
            gradient.setColorAt(1.0, QColor("#19B83F"))

            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(gradient)
            painter.drawEllipse(led_rect)

        else:
            # Dim LED when inactive
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor("#183322"))
            painter.drawEllipse(led_rect)

        painter.end()
