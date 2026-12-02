# SPDX-FileCopyrightText: Vanessa Aloia
# SPDX-License-Identifier: MIT

"""Main object GUI definition and handling."""

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QFileDialog,
    QGridLayout,
    QMainWindow,
    QMessageBox,
    QVBoxLayout,
    QWidget,
)

from demo_gui.processing import BETA_TITLE, TIME_FREQ_TITLE
from demo_gui.processing.datetime_utils import format_datetime
from demo_gui.processing.reader import data_reader
from demo_gui.ui import ROI_HINT
from demo_gui.ui.custom_widgets import SideCard, ToolBar, add_blank_space
from demo_gui.ui.plot_widget import DataPlotWidget, PSDWidget


class MainWindow(QMainWindow):
    """Main window of the app: toolbar, side menu and plot area."""

    def __init__(self) -> None:
        super().__init__()
        # ------------------------------- VARIABLES  -------------------------------
        self.beta_data = None
        self.time_freq_data = None

        # ------------------------------- WIDGETS -------------------------------
        self.main_widget = QWidget()
        self.main_widget.setObjectName("main-menu")
        side_menu = QWidget()
        side_menu.setObjectName("side-menu")
        self.toolbar = ToolBar()
        self.plot_widget = DataPlotWidget()
        self.psd_popup = QDialog(self)
        self.psd_popup.setWindowTitle("Mean PSD profile")
        self.psd_popup.resize(650, 420)
        self.psd_plot = PSDWidget()
        self.data_type_selection = QComboBox()
        self.data_type_selection.addItem(BETA_TITLE)
        self.data_type_selection.addItem(TIME_FREQ_TITLE)
        self.info_card = SideCard("File info", ["File", "Start", "End"], "No file loaded")
        self.data_type_card = SideCard("Data type")
        self.stats_card = SideCard(
            "ROI stats",
            ["From", "To", "Mean", "Std", "Min", "Max"],
            ROI_HINT,
        )
        self.msg_popup = QMessageBox()

        # ------------------------------- LAYOUTS -------------------------------
        main_layout = QGridLayout()
        side_menu_layout = QVBoxLayout()
        psd_layout = QVBoxLayout()

        # ------------------------------- WIDGETS POSITIONING -------------------------------
        self.data_type_card.add_widget(self.data_type_selection)
        side_menu_layout.addWidget(self.info_card)
        side_menu_layout.addWidget(self.data_type_card)
        side_menu_layout.addWidget(self.stats_card)
        add_blank_space(side_menu_layout, Qt.Vertical)
        side_menu.setLayout(side_menu_layout)
        self.addToolBar(Qt.ToolBarArea.TopToolBarArea, self.toolbar)
        psd_layout.addWidget(self.psd_plot)
        self.psd_popup.setLayout(psd_layout)
        main_layout.addWidget(side_menu, 0, 0)
        main_layout.addWidget(self.plot_widget, 0, 1)
        self.main_widget.setLayout(main_layout)
        self.setCentralWidget(self.main_widget)

        # ------------------------------- LAYOUTS CUSTOMIZATION -------------------------------
        main_layout.setColumnStretch(0, 3)
        main_layout.setColumnStretch(1, 8)
        side_menu_layout.setContentsMargins(10, 10, 10, 10)
        side_menu_layout.setSpacing(12)

        # ------------------------------- WIDGETS CUSTOMIZATION -------------------------------
        self.data_type_selection.setEnabled(False)
        self.toolbar.area_selection_btn.setEnabled(False)

        # ------------------------------ EVENTS CONNECTION FUNCTION ------------------------------
        self.connect_widgets_to_events()

    def connect_widgets_to_events(self) -> None:
        """Connect the user's actions on the widgets to the functions that need to be called."""
        self.toolbar.connect_action(self.toolbar.browse_file_btn, self.browse_file)
        self.toolbar.connect_action(
            self.toolbar.area_selection_btn, self.plot_widget.allow_ROI_selection
        )
        self.toolbar.connect_action(self.toolbar.reset_btn, self.reset_view)
        self.data_type_selection.currentTextChanged.connect(  # pylint: disable=no-member
            self.plot_data
        )
        self.plot_widget.ROISelect_signal.connect(self.update_roi_stats)

    def browse_file(self) -> None:
        """Display a QFileDialog to select a file and open it."""
        file_path, _ = QFileDialog.getOpenFileName(self, caption="Data file", filter="*.csv")
        if not file_path:  # dialog cancelled
            return
        try:
            self.beta_data, self.time_freq_data = data_reader(file_path)
            self.toolbar.console_log_update("File uploaded")
            self.data_type_selection.setEnabled(True)
            self.toolbar.area_selection_btn.setEnabled(True)
            times = self.beta_data["time"].values
            self.info_card.set_values(
                {
                    "File": Path(file_path).name,
                    "Start": format_datetime(times[0]),
                    "End": format_datetime(times[-1]),
                },
                tooltips={"File": str(Path(file_path))},
            )
            self.plot_data(self.data_type_selection.currentText())
        except (ValueError, OSError) as e:
            self.toolbar.console_log_update("Error in uploading file")
            self.msg_popup.setText(str(e))
            self.msg_popup.exec()

    def plot_data(self, data_type: str) -> None:
        """Plot the data type selected in the combobox.

        Parameters
        ----------
        data_type : str
            BETA_TITLE or TIME_FREQ_TITLE
        """
        if self.beta_data is None:
            return
        self.toolbar.reset_buttons()  # un-check ROI button
        self.plot_widget.allow_ROI_selection(False)
        if data_type == BETA_TITLE:
            self.plot_widget.plot_beta_series(self.beta_data)
        elif data_type == TIME_FREQ_TITLE:
            self.plot_widget.plot_time_freq(self.time_freq_data)

    def reset_view(self) -> None:
        """Remove the ROI and zoom to the whole data."""
        self.plot_widget.reset_view()

    def update_roi_stats(self, roi_exists: bool) -> None:
        """Show the statistics of the data inside the ROI in the side menu.

        The mean, std, min and max are computed on all the selected values (for the
        time-frequency data, over all the frequencies). For the time-frequency data the
        frequency profile averaged over the selected time interval is also shown in a pop-up.

        Parameters
        ----------
        roi_exists : bool
            whether a ROI is currently drawn
        """
        selection = self.plot_widget.get_selection() if roi_exists else None
        if selection is None or selection.size == 0:
            self.stats_card.show_placeholder(
                "No data inside the selected area" if selection is not None else ROI_HINT
            )
            self.psd_popup.hide()
            return
        times = selection["time"].values

        if self.plot_widget.data_type == TIME_FREQ_TITLE:
            self.psd_plot.plot_data(selection)
            self.psd_popup.show()
            self.stats_card.set_values(
                {
                    "From": format_datetime(times[0]),
                    "To": format_datetime(times[-1]),
                }
            )
        else:
            unit = f" {selection.attrs['udm']}" if selection.attrs.get("udm") else ""
            self.stats_card.set_values(
                {
                    "From": format_datetime(times[0]),
                    "To": format_datetime(times[-1]),
                    "Mean": f"{float(selection.mean()):.4g}{unit}",
                    "Std": f"{float(selection.std()):.4g}{unit}",
                    "Min": f"{float(selection.min()):.4g}{unit}",
                    "Max": f"{float(selection.max()):.4g}{unit}",
                }
            )
