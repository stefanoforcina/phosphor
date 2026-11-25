from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel

from constants import FONT_FAMILY


def create_label(
    text,
    background,
    foreground,
    font_size,
    bold=False,
    min_height=None,
    alignment=Qt.AlignmentFlag.AlignLeft,
):
    """Create a styled QLabel widget."""

    label = QLabel(text)

    label.setAlignment(alignment)

    if min_height is not None:
        label.setMinimumHeight(min_height)

    font_weight = "bold" if bold else "normal"

    label.setStyleSheet(
        f"""
        QLabel {{
            background-color: {background};
            color: {foreground};
            font-family: "{FONT_FAMILY}";
            font-size: {font_size}px;
            font-weight: {font_weight};
            padding: 10px;
        }}
        """
    )

    return label
