# SPDX-FileCopyrightText: Vanessa Aloia
# SPDX-License-Identifier: MIT

"""PyqtGraph widget to plot the beta series / time-frequency data and select a time ROI on them."""

import numpy as np
import pyqtgraph as pg
import xarray as xr
from PySide6.QtCore import QRectF, Qt, Signal
from PySide6.QtGui import QCursor

from demo_gui.processing import BETA_TITLE, TIME_FREQ_TITLE
from demo_gui.processing.datetime_utils import datetime_arr_to_seconds, float_to_datetime64
from demo_gui.ui import BACKGROUND_COLOR, BETA_LINE_COLOR, PSD_LINE_COLOR
from demo_gui.ui.plots_utils import PlainAxisItem, SelectableViewBox

pg.setConfigOption("background", BACKGROUND_COLOR)


class DataPlotWidget(pg.GraphicsView):
    """Plot the beta series (line) or the time-frequency matrix (image) with time-ROI selection."""

    ROISelect_signal = Signal(bool)

    def __init__(self) -> None:
        super().__init__()
        self.setAttribute(Qt.WA_StyledBackground, True)
        self._cursor = QCursor()

        self.view_box = SelectableViewBox()
        self.time_axis = pg.DateAxisItem(orientation="bottom", utcOffset=0)
        self.value_axis = PlainAxisItem(orientation="left")
        self.plot_item = pg.PlotItem(
            viewBox=self.view_box, axisItems={"bottom": self.time_axis, "left": self.value_axis}
        )
        self.setCentralItem(self.plot_item)
        self.plot_item.showGrid(x=True, y=True, alpha=0.25)

        self.view_box.ROISelected.connect(self.ROISelect_signal.emit)

        self.data_type = None
        self._data = None  # xr.DataArray currently displayed
        self._data_rect = None  # (x_min, x_max, y_min, y_max): scrollable/zoomable area
        self._curve = None
        self._image = None

    # ------------------------------------------------------------------ plotting
    def clear_plot(self) -> None:
        """Remove the current data (and ROI) from the plot."""
        self.view_box.clear_roi()
        self.plot_item.clear()
        self.view_box.setLimits(xMin=None, xMax=None, yMin=None, yMax=None)
        self.view_box.set_x_bounds(None, None)
        self._curve = None
        self._image = None
        self._data = None
        self._data_rect = None
        self.data_type = None

    def plot_beta_series(self, beta: xr.DataArray) -> None:
        """Plot the beta series as a line.

        Parameters
        ----------
        beta : xr.DataArray
            beta series with "time" coordinate
        """
        self.clear_plot()
        t = datetime_arr_to_seconds(beta["time"].values)
        y = np.asarray(beta.values, dtype=float)
        self._curve = self.plot_item.plot(t, y, pen=pg.mkPen(BETA_LINE_COLOR, width=1.5))
        udm = beta.attrs.get("udm", "AU")
        self.plot_item.setLabel("left", f"{BETA_TITLE} [{udm}]")
        self.plot_item.setLabel("bottom", "Time")
        self._data, self.data_type = beta, BETA_TITLE
        self._set_data_limits(np.nanmin(t), np.nanmax(t), np.nanmin(y), np.nanmax(y))
        self.reset_view()

    def plot_time_freq(self, time_freq: xr.DataArray) -> None:
        """Plot the time-frequency matrix as an image (x: time, y: frequency).

        Parameters
        ----------
        time_freq : xr.DataArray
            matrix with ("time", "freq") coordinates
        """
        self.clear_plot()
        t = datetime_arr_to_seconds(time_freq["time"].values)
        f = time_freq["freq"].values.astype(float)
        dt = float(np.median(np.diff(t))) if len(t) > 1 else 1.0
        df = float(np.median(np.diff(f))) if len(f) > 1 else 1.0

        self._image = pg.ImageItem(time_freq.values)
        self._image.setColorMap(pg.colormap.get("viridis"))
        # pixel centres sit on the sample values, so the image extends half a pixel beyond them
        rect = QRectF(t[0] - dt / 2, f[0] - df / 2, t[-1] - t[0] + dt, f[-1] - f[0] + df)
        self._image.setRect(rect)
        self.plot_item.addItem(self._image)
        self.plot_item.setLabel("left", "Frequency [Hz]")
        self.plot_item.setLabel("bottom", "Time")
        self._data, self.data_type = time_freq, TIME_FREQ_TITLE
        # scrollable area = the heatmap rectangle (edge pixels fully visible)
        self._set_data_limits(rect.left(), rect.right(), rect.top(), rect.bottom())
        self.reset_view()

    def _set_data_limits(self, x_min: float, x_max: float, y_min: float, y_max: float) -> None:
        """Constrain panning/zooming (and the ROI) to the data bounding rectangle.

        Parameters
        ----------
        x_min : float
            left side of the rectangle
        x_max : float
            right side of the rectangle
        y_min : float
            bottom side of the rectangle
        y_max : float
            top side of the rectangle
        """
        x_min, x_max, y_min, y_max = map(float, (x_min, x_max, y_min, y_max))
        if not all(np.isfinite((x_min, x_max, y_min, y_max))):
            return
        # Avoid zero-width limits for a single sample/value.
        if x_min == x_max:
            x_min, x_max = x_min - 0.5, x_max + 0.5
        if y_min == y_max:
            y_min, y_max = y_min - 0.5, y_max + 0.5
        self._data_rect = (x_min, x_max, y_min, y_max)
        # xMin/xMax/yMin/yMax also cap the maximum zoom-out at the data size
        self.view_box.setLimits(xMin=x_min, xMax=x_max, yMin=y_min, yMax=y_max)
        self.view_box.set_x_bounds(x_min, x_max)

    def reset_view(self) -> None:
        """Clear the ROI and zoom to the whole data."""
        self.view_box.clear_roi()
        if self._data_rect is None:
            return
        x0, x1, y0, y1 = self._data_rect
        self.view_box.setRange(xRange=(x0, x1), yRange=(y0, y1), padding=0)

    # ------------------------------------------------------------------ selection
    def allow_ROI_selection(self, on: bool) -> None:
        """Enable/disable ROI selection on the plot.

        Parameters
        ----------
        on : bool
            selection mode state, when False the current ROI is removed
        """
        self.view_box.set_roi_selection_mode(on)
        self._cursor.setShape(Qt.CrossCursor if on else Qt.ArrowCursor)
        self.setCursor(self._cursor)
        if not on:
            self.view_box.clear_roi()

    def get_selection(self) -> xr.DataArray | None:
        """Return the part of the displayed data inside the ROI time interval.

        The ROI selects along time only, over the whole y range:

        - beta series: all samples in the time interval
        - time-frequency: the (time, freq) sub-matrix with all frequencies

        Returns
        -------
        xr.DataArray | None
            selected data, None if there is no ROI
        """
        x_range = self.view_box.get_roi_range()
        if x_range is None or self._data is None:
            return None
        t0, t1 = map(float_to_datetime64, x_range)
        return self._data.sel(time=slice(t0, t1))


class PSDWidget(pg.PlotWidget):
    """Create the plot widget hosting the frequency profile plot."""

    def __init__(self) -> None:
        super().__init__()
        self.getViewBox().setDefaultPadding(0.0)
        self.showGrid(x=True, y=True, alpha=0.25)
        self.setLabel("bottom", "Frequency [Hz]")
        self.setLabel("left", "Mean PSD profile")
        self.profile_curve = self.plot(
            pen=pg.mkPen(PSD_LINE_COLOR, width=2),
            symbol="o",
            symbolSize=5,
            symbolBrush=PSD_LINE_COLOR,
        )

    def plot_data(self, selected: xr.DataArray) -> None:
        """Show the psd values averaged over the selected time interval.

        Parameters
        ----------
        selected : xr.DataArray
            (time, freq) sub-matrix inside the ROI
        """
        profile = selected.mean(dim="time")
        frequencies = np.asarray(profile["freq"].values, dtype=float)
        values = np.asarray(profile.values, dtype=float)
        self.profile_curve.setData(frequencies, values)

        # scrollable area = data rectangle, as in the main plot
        view_box = self.getViewBox()
        f0, f1 = float(frequencies.min()), float(frequencies.max())
        v0, v1 = float(np.nanmin(values)), float(np.nanmax(values))
        if v0 == v1:
            v0, v1 = v0 - 0.5, v1 + 0.5
        view_box.setLimits(xMin=f0, xMax=f1, yMin=v0, yMax=v1)
        view_box.setRange(xRange=(f0, f1), yRange=(v0, v1), padding=0)
