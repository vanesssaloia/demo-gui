# SPDX-FileCopyrightText: Vanessa Aloia
# SPDX-License-Identifier: MIT

"""Custom widgets and utilities."""

from collections.abc import Callable

from PySide6.QtCore import QObject, QSize, Qt
from PySide6.QtGui import QAction, QIcon
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QLabel,
    QSizePolicy,
    QToolBar,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from demo_gui.assets import ICONS


def add_blank_space(obj: QObject, orientation: Qt.Orientation = Qt.Horizontal) -> None:
    """Add a blank space that expands along the given direction inside a layout/toolbar.

    Parameters
    ----------
    obj : QObject
        layout or toolbar in which the space has to be added
    orientation : Qt.Orientation, optional
        direction along which the space expands, by default Qt.Horizontal (toolbar or
        horizontal layout); Qt.Vertical for a vertical layout
    """
    spacer = QWidget()
    if orientation == Qt.Vertical:
        spacer.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Expanding)
    else:
        spacer.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
    obj.addWidget(spacer)


class ToolBar(QToolBar):
    """Toolbar containing the toolbuttons to open a file, select the ROI and reset the view."""

    def __init__(self) -> None:
        super().__init__()

        self.setIconSize(QSize(22, 22))
        self.setMovable(False)
        self.browse_file_btn = self.addButton(ICONS["browse_file_icon"], "Open .csv file")
        self.area_selection_btn = self.addButton(
            ICONS["roi_selection_icon"], "Select area", checkable=True
        )
        self.reset_btn = self.addButton(ICONS["clear_icon"], "Reset view")
        self.addSeparator()
        add_blank_space(self)
        self.console_log = QLabel("")
        self.console_log_update("Ready")
        self.addWidget(self.console_log)

    def addButton(
        self,
        icon_img: str,
        button_hover_text: str,
        checkable: bool = False,
        enabled: bool = True,
    ) -> QToolButton:
        """Add toolbuttons to the toolbar and set the initial state.

        Parameters
        ----------
        icon_img : str
            absolute path to toolbutton icon
        button_hover_text : str
            text to show when mouse hovers the button
        checkable : bool, optional
            whether the button has check/uncheck state, by default False
        enabled : bool, optional
            initial enable state of the button, by default True

        Returns
        -------
        QToolButton
            toolbutton
        """
        btn_widget = QToolButton(self)
        action = QAction(QIcon(icon_img), button_hover_text, self)
        btn_widget.setDefaultAction(action)
        if checkable:
            action.setCheckable(True)
            action.setChecked(False)
        action.setEnabled(enabled)
        btn_widget.setToolTip(button_hover_text)

        self.addWidget(btn_widget)

        return btn_widget

    def modify_hover_text(self, button_item: QToolButton, hover_text: str) -> None:
        """Modify the text shown when mouse hover the toolbutton.

        Parameters
        ----------
        button_item : QToolButton
            toolbutton
        hover_text : str
            new text to show
        """
        button_item.setToolTip(hover_text)

    def connect_action(self, button_item: QToolButton, button_action_func: Callable) -> None:
        """Connect the toolbutton to the function to be called when button state changes.

        Parameters
        ----------
        button_item : QToolButton
            toolbutton
        button_action_func : Callable
            function to be called
        """
        if button_item.isCheckable():
            button_item.toggled.connect(button_action_func)
        else:
            button_item.triggered.connect(button_action_func)

    def reset_buttons(self) -> None:
        """Un-check the checkable buttons in the toolbar (the console log is not changed)."""
        for button_item in self.findChildren(QToolButton):
            action = button_item.defaultAction()
            if action and action.isCheckable() and action.isChecked():
                action.setChecked(False)

    def console_log_update(self, text: str) -> None:
        """Modify the text on the console log.

        Parameters
        ----------
        text : str
            text to be displayed
        """
        self.console_log.setText(f"<i>{text}</i>")


class SideCard(QFrame):
    """Card of the side menu: a title followed by aligned 'name  value' rows or a placeholder.

    Parameters
    ----------
    title : str
        title of the card (shown upper case)
    field_names : list[str] | None, optional
        names of the rows, by default None (no rows)
    placeholder : str, optional
        text shown when there are no values to display, by default ""
    """

    def __init__(
        self, title: str, field_names: list[str] | None = None, placeholder: str = ""
    ) -> None:
        super().__init__()
        self.setObjectName("menu-card")
        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(14, 12, 14, 14)
        self._layout.setSpacing(8)

        title_label = QLabel(title.upper())
        title_label.setObjectName("card-title")
        self._layout.addWidget(title_label)

        self._placeholder = QLabel(placeholder)
        self._placeholder.setObjectName("card-placeholder")
        self._placeholder.setWordWrap(True)
        self._layout.addWidget(self._placeholder)

        self._fields = QWidget()
        self._fields.setObjectName("card-fields")
        grid = QGridLayout(self._fields)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setHorizontalSpacing(16)
        grid.setVerticalSpacing(6)
        grid.setColumnStretch(1, 1)
        self._values = {}
        for row, name in enumerate(field_names or []):
            name_label = QLabel(name)
            name_label.setObjectName("field-name")
            value_label = QLabel("-")
            value_label.setObjectName("field-value")
            value_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
            value_label.setWordWrap(True)  # long file names do not stretch the side menu
            value_label.setTextInteractionFlags(Qt.TextSelectableByMouse)  # values can be copied
            grid.addWidget(name_label, row, 0)
            grid.addWidget(value_label, row, 1)
            self._values[name] = value_label
        self._layout.addWidget(self._fields)
        self.show_placeholder(placeholder)

    def add_widget(self, widget: QWidget) -> None:
        """Add a custom widget (e.g. a combobox) at the bottom of the card.

        Parameters
        ----------
        widget : QWidget
            widget to be added
        """
        self._layout.addWidget(widget)

    def show_placeholder(self, text: str | None = None) -> None:
        """Hide the rows and show the placeholder text (if any).

        Parameters
        ----------
        text : str | None, optional
            new placeholder text, by default None (keep the current one)
        """
        if text is not None:
            self._placeholder.setText(text)
        self._placeholder.setVisible(bool(self._placeholder.text()))
        self._fields.setVisible(False)

    def set_values(self, values: dict[str, str], tooltips: dict[str, str] | None = None) -> None:
        """Fill the rows and show them instead of the placeholder.

        Parameters
        ----------
        values : dict[str, str]
            row name -> value to display, missing rows are shown as "-"
        tooltips : dict[str, str] | None, optional
            row name -> text shown when the mouse hovers the value, by default None
        """
        for name, value_label in self._values.items():
            value_label.setText(values.get(name, "-"))
            value_label.setToolTip((tooltips or {}).get(name, ""))
        self._placeholder.setVisible(False)
        self._fields.setVisible(True)
