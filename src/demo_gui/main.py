# SPDX-FileCopyrightText: Vanessa Aloia
# SPDX-License-Identifier: MIT

"""Main function of the app."""

import sys

from PySide6.QtWidgets import QApplication

from demo_gui import CSS_SHEET
from demo_gui.ui.main_widget import MainWindow


def main() -> None:
    """Run the app: app instance and main window definitions."""
    app = QApplication(sys.argv)

    with open(CSS_SHEET, "r", encoding="utf-8") as css:
        app.setStyleSheet(css.read())

    main_window = MainWindow()
    main_window.setWindowTitle("Data Reader")
    main_window.showMaximized()
    main_window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
