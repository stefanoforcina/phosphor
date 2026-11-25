from pathlib import Path

from PySide6.QtGui import QFontDatabase

PROJECT_ROOT = Path(__file__).resolve().parent.parent
FONT_DIRECTORY = PROJECT_ROOT / "resources" / "fonts"


def load_font(font_path):
    """Load a font from the application resources."""

    font_id = QFontDatabase.addApplicationFont(str(font_path))

    if font_id == -1:
        raise RuntimeError(f"Unable to load font: {font_path}")

    families = QFontDatabase.applicationFontFamilies(font_id)

    return families[0]


def load_application_fonts():
    """Load all fonts used by the application."""

    matrix_directory = FONT_DIRECTORY / "matrix"
    segmented_directory = FONT_DIRECTORY / "segmented"

    fonts = {
        "matrix_1": load_font(matrix_directory / "display-module-1.ttf"),
        "segmented": load_font(segmented_directory / "DSEG7Classic-Regular.ttf"),
        "alphanumeric": load_font(segmented_directory / "DSEG14Classic-Regular.ttf"),
    }

    return fonts
