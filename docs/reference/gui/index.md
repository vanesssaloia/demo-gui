---
icon: lucide/app-window
tags:
    - GUI
    - pyqtgraph
    - PySide6
---

# GUI { #gui data-toc-label="GUI" }

The GUI is built with PySide6 and pyqtgraph.

```mermaid
graph LR
  A[ToolBar] --> B[MainWindow]
  C[SideCard] --> B
  D[DataPlotWidget] --> B
  E[SelectableViewBox] --> D
  F[PlainAxisItem] --> D
  B --> G[Frequency profile pop-up]
```

- `MainWindow`: connects the toolbar, the side menu and the plot; computes the ROI statistics
  and shows the frequency profile pop-up.
- `DataPlotWidget`: plots the data, constrains pan/zoom to the data rectangle and returns the
  data inside the ROI.
- `SelectableViewBox`: draws the time ROI (a vertical band covering the whole height).
- `PlainAxisItem`: axis that always shows the real values, without SI prefix / multiplier.
