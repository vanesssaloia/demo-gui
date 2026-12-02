# SPDX-FileCopyrightText: Vanessa Aloia
# SPDX-License-Identifier: MIT

"""UI objects init."""

import pyqtgraph as pg
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor

ROI_HINT = "Enable area selection and drag on the plot to select a time interval"
ROI_PEN = pg.mkPen("#b4ff52", width=3, style=Qt.DashLine)
ROI_HOVER_PEN = pg.mkPen("#83ff52", width=3, style=Qt.DashLine)
ROI_BRUSH = pg.mkBrush(QColor(140, 82, 255, 45))
ROI_HOVER_BRUSH = pg.mkBrush(QColor(140, 82, 255, 70))
BACKGROUND_COLOR = "#23242b"
BETA_LINE_COLOR = "#4fc3f7"
PSD_LINE_COLOR = "#ffb74d"
