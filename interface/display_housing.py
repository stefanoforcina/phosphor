from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QLinearGradient, QPainter, QPen
from PySide6.QtWidgets import QFrame


class DisplayHousing(QFrame):
    """Draw a recessed display housing with configurable surface."""

    def __init__(self, smoked=True, parent=None):
        super().__init__(parent)

        self.smoked = smoked

        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

    def paintEvent(self, event):
        """Paint the recessed housing and its inner surface."""

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        rect = self.rect().adjusted(1, 1, -1, -1)

        # Outer recessed housing
        painter.setPen(QPen(QColor("#080909"), 2))
        painter.setBrush(QColor("#101214"))
        painter.drawRoundedRect(rect, 4, 4)

        # Inner surface
        surface_rect = rect.adjusted(4, 4, -4, -4)

        gradient = QLinearGradient(surface_rect.topLeft(), surface_rect.bottomLeft())

        if self.smoked:
            gradient.setColorAt(0.0, QColor("#080C0A"))
            gradient.setColorAt(0.35, QColor("#050807"))
            gradient.setColorAt(1.0, QColor("#090D0B"))
        else:
            gradient.setColorAt(0.0, QColor("#0B120E"))
            gradient.setColorAt(0.35, QColor("#080D0A"))
            gradient.setColorAt(1.0, QColor("#0A100C"))

        painter.setPen(QPen(QColor("#090B0A"), 1))
        painter.setBrush(gradient)
        painter.drawRoundedRect(surface_rect, 2, 2)

        # Subtle upper reflection
        painter.setPen(QPen(QColor(180, 200, 190, 12), 1))
        painter.drawLine(
            surface_rect.left() + 6,
            surface_rect.top() + 2,
            surface_rect.right() - 6,
            surface_rect.top() + 2,
        )

        painter.end()
