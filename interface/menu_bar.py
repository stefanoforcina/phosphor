from PySide6.QtWidgets import QMenuBar

from constants import (
    ACTION_ABOUT,
    ACTION_ADD_FOLDER,
    ACTION_AUDIO_SETTINGS,
    ACTION_EXIT,
    ACTION_FULLSCREEN,
    ACTION_NEXT,
    ACTION_OPEN_FILES,
    ACTION_OPEN_FOLDER,
    ACTION_PAUSE,
    ACTION_PLAY,
    ACTION_PREFERENCES,
    ACTION_PREVIOUS,
    ACTION_SHOW_PLAYLIST,
    ACTION_SHOW_VISUALIZATIONS,
    ACTION_STOP,
    MENU_FILE,
    MENU_HELP,
    MENU_PLAYBACK,
    MENU_TOOLS,
    MENU_VIEW,
)


class ApplicationMenuBar(QMenuBar):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.create_file_menu()
        self.create_playback_menu()
        self.create_view_menu()
        self.create_tools_menu()
        self.create_help_menu()

    def create_file_menu(self):

        menu = self.addMenu(MENU_FILE)

        self.open_files_action = menu.addAction(ACTION_OPEN_FILES)
        menu.addAction(ACTION_OPEN_FOLDER)
        menu.addAction(ACTION_ADD_FOLDER)

        menu.addSeparator()
        menu.addAction(ACTION_EXIT)

    def create_playback_menu(self):

        menu = self.addMenu(MENU_PLAYBACK)

        menu.addAction(ACTION_PLAY)
        menu.addAction(ACTION_PAUSE)
        menu.addAction(ACTION_STOP)

        menu.addSeparator()
        menu.addAction(ACTION_PREVIOUS)
        menu.addAction(ACTION_NEXT)

    def create_view_menu(self):

        menu = self.addMenu(MENU_VIEW)

        menu.addAction(ACTION_SHOW_PLAYLIST)
        menu.addAction(ACTION_SHOW_VISUALIZATIONS)

        menu.addSeparator()
        menu.addAction(ACTION_FULLSCREEN)

    def create_tools_menu(self):

        menu = self.addMenu(MENU_TOOLS)

        menu.addAction(ACTION_AUDIO_SETTINGS)
        menu.addAction(ACTION_PREFERENCES)

    def create_help_menu(self):

        menu = self.addMenu(MENU_HELP)

        menu.addAction(ACTION_ABOUT)
