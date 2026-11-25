from pathlib import Path

from PySide6.QtCore import QRect, QRectF, QSize, Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import (
    QFrame,
    QGraphicsBlurEffect,
    QGraphicsPixmapItem,
    QGraphicsScene,
    QHBoxLayout,
    QPushButton,
    QWidget,
)

from interface.recessed_panel import RecessedPanel

PROJECT_ROOT = Path(__file__).resolve().parent.parent
TRANSPORT_ICONS = PROJECT_ROOT / "resources" / "icons" / "transport"


class TransportControls(QWidget):
    """Vintage audio playback controls."""

    def __init__(self, parent=None):
        super().__init__(parent)

        self.create_interface()

    def create_interface(self):
        """Create the playback controls."""

        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        self.button_frame = RecessedPanel()

        main_layout.addWidget(self.button_frame)

        layout = QHBoxLayout(self.button_frame)
        layout.setContentsMargins(3, 3, 3, 3)
        layout.setSpacing(1)

        # Previous track
        self.previous_button = self.create_button("previous.svg", 60, 28)
        layout.addWidget(self.previous_button)

        # Rewind
        self.rewind_button = self.create_button("rewind.svg", 60, 28)
        layout.addWidget(self.rewind_button)

        # Play
        self.play_button = self.create_button("play.svg", 100, 28)
        layout.addWidget(self.play_button)

        # Pause
        self.pause_button = self.create_button("pause.svg", 60, 28)
        layout.addWidget(self.pause_button)

        # Stop
        self.stop_button = self.create_button("stop.svg", 60, 28)
        layout.addWidget(self.stop_button)

        # Fast forward
        self.fast_forward_button = self.create_button("fast_forward.svg", 60, 28)
        layout.addWidget(self.fast_forward_button)

        # Next track
        self.next_button = self.create_button("next.svg", 60, 28)
        layout.addWidget(self.next_button)

    def create_button(self, icon_name, width, icon_size):
        """Create a styled transport button."""

        button = QPushButton()
        button.setFixedSize(width, 44)
        button.normal_icon = self.create_icon(icon_name, "#D5D9DC")

        button.active_icon = self.create_icon(icon_name, "#FF2020", glow=True)

        button.setIcon(button.normal_icon)
        button.setIconSize(QSize(icon_size, icon_size))

        self.style_button(button)

        button.clicked.connect(
            lambda checked=False, b=button: self.set_active_button(b)
        )

        return button

    def style_button(self, button):
        """Apply a raised graphite finish to the Play button."""

        button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(
                    x1: 0, y1: 0,
                    x2: 0, y2: 1,
                    stop: 0 #45494C,
                    stop: 0.12 #34383B,
                    stop: 0.50 #222629,
                    stop: 0.85 #151719,
                    stop: 1 #0B0C0D
                );

                border-top: 1px solid #62676A;
                border-left: 1px solid #414649;
                border-right: 1px solid #080909;
                border-bottom: 2px solid #070808;

                border-radius: 2px;
                padding: 2px;
            }

            QPushButton:hover {
                background: qlineargradient(
                    x1: 0, y1: 0,
                    x2: 0, y2: 1,
                    stop: 0 #515659,
                    stop: 0.15 #3B4043,
                    stop: 0.55 #252A2D,
                    stop: 1 #101213
                );
            }

            QPushButton:pressed {
                background: #171A1C;
                border-top: 2px solid #080909;
                border-bottom: 1px solid #45494C;
                padding-top: 4px;
            }
        """)

    def create_icon(self, icon_name, color, glow=False):
        """Create a monochromatic SVG icon with optional LED glow."""

        icon_path = TRANSPORT_ICONS / icon_name
        renderer = QSvgRenderer(str(icon_path))

        pixmap = QPixmap(64, 64)
        pixmap.fill(Qt.GlobalColor.transparent)

        painter = QPainter(pixmap)
        renderer.render(painter)
        painter.end()

        colored_pixmap = QPixmap(pixmap.size())
        colored_pixmap.fill(Qt.GlobalColor.transparent)

        painter = QPainter(colored_pixmap)
        painter.drawPixmap(0, 0, pixmap)
        painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceIn)
        painter.fillRect(colored_pixmap.rect(), QColor(color))
        painter.end()

        if glow:
            canvas = QPixmap(96, 96)
            canvas.fill(Qt.GlobalColor.transparent)

            painter = QPainter(canvas)
            painter.drawPixmap(16, 16, colored_pixmap)
            painter.end()

            scene = QGraphicsScene()
            item = QGraphicsPixmapItem(canvas)

            blur = QGraphicsBlurEffect()
            blur.setBlurRadius(16)

            item.setGraphicsEffect(blur)
            scene.addItem(item)
            scene.setSceneRect(0, 0, 96, 96)

            blurred = QPixmap(96, 96)
            blurred.fill(Qt.GlobalColor.transparent)

            painter = QPainter(blurred)
            scene.render(
                painter,
                QRectF(0, 0, 96, 96),
                QRectF(0, 0, 96, 96),
            )
            painter.end()

            result = blurred.copy(QRect(16, 16, 64, 64))

            painter = QPainter(result)
            painter.drawPixmap(0, 0, colored_pixmap)
            painter.end()

            return QIcon(result)

        return QIcon(colored_pixmap)

    def set_active_button(self, button):
        """Highlight the selected transport button."""

        buttons = [
            self.previous_button,
            self.rewind_button,
            self.play_button,
            self.pause_button,
            self.stop_button,
            self.fast_forward_button,
            self.next_button,
        ]

        for item in buttons:
            item.setIcon(item.normal_icon)

        button.setIcon(button.active_icon)
