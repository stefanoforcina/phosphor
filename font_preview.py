import sys

from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QLabel,
    QVBoxLayout,
    QWidget,
)

from interface.font_manager import load_application_fonts
from interface.segment_display import SegmentDisplay


class FontPreview(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("RetroWave - Font Preview")
        self.resize(900, 750)

        self.fonts = load_application_fonts()

        self.create_interface()

    def create_interface(self):
        """Build the font comparison interface."""

        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(12)

        title = QLabel("RETROWAVE - LCD FONT COMPARISON")
        title.setStyleSheet("color: #8AFFB5; font-size: 20px; font-weight: bold;")

        main_layout.addWidget(title)

        # Matrix font preview
        matrix_samples = [
            ("MATRIX 1", self.fonts["matrix_1"]),
        ]

        for name, family in matrix_samples:
            panel = self.create_panel()

            panel_layout = QVBoxLayout(panel)

            name_label = QLabel(name)
            name_label.setStyleSheet("color: #8AFFB5; font-size: 12px;")

            track_label = QLabel("NOTHING'S GONNA STOP US NOW")
            track_label.setFont(QFont(family, 18))
            track_label.setStyleSheet("color: #B5F5A9; border: none;")

            artist_label = QLabel("STARSHIP - NO PROTECTION")
            artist_label.setFont(QFont(family, 14))
            artist_label.setStyleSheet("color: #91C78A; border: none;")

            panel_layout.addWidget(name_label)
            panel_layout.addWidget(track_label)
            panel_layout.addWidget(artist_label)

            main_layout.addWidget(panel)

        # Seven-segment font preview
        digital_panel = self.create_panel()
        digital_layout = QVBoxLayout(digital_panel)

        digital_title = QLabel("DSEG7 CLASSIC")
        digital_title.setStyleSheet("color: #8AFFB5; font-size: 12px;")

        digital_time = SegmentDisplay(
            font_family=self.fonts["segmented"],
            value="01:24  04:28",
            font_size=36,
            inactive_color="#315A43",
            active_color="#8AFFB5",
            reference_character="8",
        )

        digital_layout.addWidget(digital_title)
        digital_layout.addWidget(digital_time)

        main_layout.addWidget(digital_panel)

        # Fourteen-segment font preview
        alphanumeric_panel = self.create_panel()
        alphanumeric_layout = QVBoxLayout(alphanumeric_panel)

        alphanumeric_title = QLabel("DSEG14 CLASSIC")
        alphanumeric_title.setStyleSheet("color: #8AFFB5; font-size: 12px;")

        alphanumeric_text = SegmentDisplay(
            font_family=self.fonts["alphanumeric"],
            value="RETROWAVE AUDIO",
            font_size=32,
            inactive_color="#315A43",
            active_color="#8AFFB5",
            reference_character="~",
        )

        alphanumeric_layout.addWidget(alphanumeric_title)
        alphanumeric_layout.addWidget(alphanumeric_text)

        main_layout.addWidget(alphanumeric_panel)

    def create_panel(self):
        """Create a reusable LCD preview panel."""

        panel = QFrame()

        panel.setStyleSheet(
            """
            QFrame {
                background-color: #171717;
                border: 1px solid #52665B;
                border-radius: 5px;
            }
            """
        )

        return panel


def main():

    app = QApplication(sys.argv)

    window = FontPreview()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
