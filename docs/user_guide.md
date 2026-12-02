---
icon: lucide/book-open
title: "User guide"
tags:
    - usage
    - ROI
---

# User guide

## Input file

The app reads `.csv` files with one row per time sample and the following columns:

| Column           | Content                                         |
|------------------|-------------------------------------------------|
| `Time`           | date and time of the sample                     |
| `Beta`           | value of the beta series [nV]                   |
| `5`, `6`, …, `35` | time-frequency values, one column per frequency [Hz] |

```text title="example.csv"
Time,Beta,5,6,7,...,35
2026-01-01 10:00:00,0.3025,0.1157,0.1365,0.0231,...,0.0412
2026-01-01 10:00:01,0.3101,0.0982,0.1410,0.0307,...,0.0388
```

The `.csv` extension is not case sensitive and the rows can be in any order: they are sorted by
time when the file is read.

An error pop-up is shown if the file cannot be read as a `.csv`, the header is not the expected
one, there are no rows, a `Time` value is not a valid date and time, a data value is not a number,
or the `Beta` column or the time-frequency columns have no valid value at all.

## Toolbar

| Button | Action |
|--------|--------|
| :material-folder: Open | open a `.csv` file |
| :material-selection-drag: Select area | enable/disable the ROI selection |
| :material-refresh: Reset view | remove the ROI and zoom to the whole data |

## Plot

Use the **Data type** combobox in the side menu to switch between the *beta series* and the
*time-frequency* plot.

- **Pan**: drag with the left mouse button (when the ROI selection is off).
- **Zoom**: mouse wheel, or drag with the right mouse button.

Panning and zooming are constrained to the rectangle of the data (min/max time and min/max
value or frequency), so the data cannot be moved out of the view.

## ROI selection

1. Click **Select area** in the toolbar.
2. Drag on the plot to select a time interval: the ROI always covers the whole height of the
   plot, only the time is selected.
3. Drag the edges of the ROI to resize it, or drag its inside to move it.
4. A click without dragging removes the ROI.

The **ROI stats** card shows the interval and the mean, std, min and max of the selected data
(for the time-frequency data, over all the frequencies). The beta series values are shown in nV;
the time-frequency values have no unit.

!!! tip "Frequency profile"

    On the time-frequency plot, selecting a ROI opens a pop-up with the heatmap values averaged
    over the selected time interval: frequency on the x axis, mean value on the y axis.
    The pop-up is updated when the ROI changes and closed when the ROI is removed.

![Frequency profile pop-up](assets/frequency_profile.png)
