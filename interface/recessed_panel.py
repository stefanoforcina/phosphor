from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QFrame


class RecessedPanel(QFrame):
    """Draw a recessed panel with a dark graphite finish."""

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

    def paintEvent(self, event):
        """Draw the recessed panel surface."""

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        rect = self.rect().adjusted(1, 1, -1, -1)

        # Outer dark shadow
        painter.setPen(QPen(QColor("#080909"), 2))
        painter.setBrush(QColor("#111315"))
        painter.drawRoundedRect(rect, 5, 5)

        # Inner recessed surface
        inner_rect = rect.adjusted(3, 3, -3, -3)

        painter.setPen(QPen(QColor("#090A0B"), 2))
        painter.setBrush(QColor("#151719"))
        painter.drawRoundedRect(inner_rect, 3, 3)

        # Subtle upper inner shadow
        painter.setPen(QPen(QColor("#0B0C0D"), 1))
        painter.drawLine(
            inner_rect.left() + 5,
            inner_rect.top() + 2,
            inner_rect.right() - 5,
            inner_rect.top() + 2,
        )

        # Subtle lower graphite reflection
        painter.setPen(QPen(QColor("#292D30"), 1))
        painter.drawLine(
            inner_rect.left() + 5,
            inner_rect.bottom() - 1,
            inner_rect.right() - 5,
            inner_rect.bottom() - 1,
        )

        painter.end()
