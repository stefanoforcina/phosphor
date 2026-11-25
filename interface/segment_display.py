from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QLabel, QStackedLayout, QWidget


class SegmentDisplay(QWidget):
    """Display with active and inactive seven-segment characters."""

    def __init__(
        self,
        font_family,
        value,
        font_size=36,
        inactive_color="#315A43",
        active_color="#8AFFB5",
        background_color="#14251D",
        reference_character="8",
        vertical_offset=0,
        parent=None,
    ):

        super().__init__(parent)

        self.reference_character = reference_character
        self.vertical_offset = vertical_offset

        self.display = QLabel()
        self.background = QLabel(self.create_reference_text(value, reference_character))

        # Use the same pixel-based font size for both layers.
        font = QFont(font_family)
        font.setPixelSize(font_size)

        for label in (self.background, self.display):
            label.setFont(font)
            label.setAlignment(Qt.AlignmentFlag.AlignLeft)
            label.setContentsMargins(0, vertical_offset, 0, 0)
            label.setStyleSheet("background: transparent; border: none;")

        self.background.setStyleSheet(
            f"color: {inactive_color}; background: transparent; border: none;"
        )

        self.display.setStyleSheet(
            f"color: {active_color}; background: transparent; border: none;"
        )

        layout = QStackedLayout(self)
        layout.setStackingMode(QStackedLayout.StackingMode.StackAll)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)

        layout.addWidget(self.background)
        layout.addWidget(self.display)
        layout.setCurrentWidget(self.display)

        self.set_value(value)

    def create_reference_text(self, value, reference_character):
        """Create a background string preserving spaces and separators."""

        return "".join(
            reference_character if char.isalnum() else char for char in value
        )

    def set_value(self, value):
        """Update the active and inactive display layers."""

        self.background.setText(
            self.create_reference_text(value, self.reference_character)
        )

        self.display.setText(value)
