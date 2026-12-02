# SPDX-FileCopyrightText: Vanessa Aloia
# SPDX-License-Identifier: MIT

"""PyqtGraph custom objects to select the ROI and show plain axis values."""

import numpy as np
import pyqtgraph as pg
from PySide6.QtCore import Qt, Signal

from demo_gui.ui import BACKGROUND_COLOR, ROI_BRUSH, ROI_HOVER_BRUSH, ROI_HOVER_PEN, ROI_PEN

pg.setConfigOption("background", BACKGROUND_COLOR)


class PlainAxisItem(pg.AxisItem):
    """Axis that always shows the real data values (no "(x0.001)" multiplier / SI prefix).

    pyqtgraph's ``enableAutoSIPrefix(False)`` only hides the multiplier in the label: the scale
    computed at that moment stays frozen and is still applied to the tick values.
    Here the scale is forced to 1.
    """

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.enableAutoSIPrefix(False)

    def updateAutoSIPrefix(self) -> None:
        """Force the scale to 1 when the SI prefix is disabled."""
        if self.autoSIPrefix:
            super().updateAutoSIPrefix()
            return
        self.autoSIPrefixScale = 1.0
        self.labelUnitPrefix = ""
        self._updateLabel()


class SelectableViewBox(pg.ViewBox):
    """ViewBox that, when selection mode is on, lets the user drag a time interval (x only).

    The ROI is a vertical band (LinearRegionItem) that always spans the full height of the plot,
    whatever the zoom level. After drawing, its edges can be dragged and the whole band can be
    moved.
    """

    ROISelected = Signal(bool)  # True when a ROI exists / changed, False when it is cleared

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.setDefaultPadding(0.0)
        self.ROI_selection = False
        self.region = None
        self._drawing = False
        self.x_bounds = None  # (x_min, x_max) of the data: the ROI cannot leave it

    def set_roi_selection_mode(self, on: bool) -> None:
        """Enable or disable ROI selection mode (when on, dragging draws the ROI, not panning).

        Parameters
        ----------
        on : bool
            selection mode state
        """
        self.ROI_selection = on

    def set_x_bounds(self, x_min: float | None, x_max: float | None) -> None:
        """Set the x range the ROI is allowed to cover.

        Parameters
        ----------
        x_min : float | None
            lower bound, None to remove the bounds
        x_max : float | None
            upper bound
        """
        self.x_bounds = None if x_min is None else (x_min, x_max)
        if self.region is not None and self.x_bounds is not None:
            self.region.setBounds(self.x_bounds)

    def clear_roi(self) -> None:
        """Remove the ROI from the view."""
        if self.region is not None:
            self.removeItem(self.region)
            self.region = None
        self.ROISelected.emit(False)

    def get_roi_range(self) -> tuple[float, float] | None:
        """Return the x interval of the current ROI.

        Returns
        -------
        tuple[float, float] | None
            (x0, x1) of the ROI in view coordinates, None if there is no ROI
        """
        if self.region is None:
            return None
        x0, x1 = self.region.getRegion()
        return min(x0, x1), max(x0, x1)

    def clamp_x(self, x: float) -> float:
        """Clip x inside the data x bounds."""
        if self.x_bounds is None:
            return x
        return float(np.clip(x, *self.x_bounds))

    def on_region_edited(self) -> None:
        """Handle the end of a move/resize of an existing ROI."""
        if self._drawing or self.region is None:
            return
        x0, x1 = self.region.getRegion()
        if x0 == x1:
            self.clear_roi()
        else:
            self.ROISelected.emit(True)

    def mouseDragEvent(self, ev, axis=None) -> None:
        """Draw the ROI when selection mode is on, otherwise pan as usual.

        Parameters
        ----------
        ev : MouseDragEvent
            pyqtgraph drag event
        axis : int | None, optional
            axis of the drag, by default None
        """
        if not self.ROI_selection:
            super().mouseDragEvent(ev, axis)
            return

        ev.accept()
        if ev.button() != Qt.LeftButton:
            return

        x0 = self.clamp_x(self.mapToView(ev.buttonDownPos()).x())
        x1 = self.clamp_x(self.mapToView(ev.pos()).x())

        if ev.isStart():
            if self.region is not None:
                self.removeItem(self.region)
            self._drawing = True
            self.region = pg.LinearRegionItem(
                values=(x0, x1),
                orientation="vertical",
                brush=ROI_BRUSH,
                hoverBrush=ROI_HOVER_BRUSH,
                pen=ROI_PEN,
                hoverPen=ROI_HOVER_PEN,
                bounds=self.x_bounds,
            )
            self.region.sigRegionChangeFinished.connect(self.on_region_edited)
            self.addItem(self.region, ignoreBounds=True)
        elif self.region is not None:
            self.region.setRegion((min(x0, x1), max(x0, x1)))

        if ev.isFinish() and self.region is not None:
            self._drawing = False
            if x0 == x1:  # a click, not a drag
                self.clear_roi()
                return
            self.ROISelected.emit(True)
