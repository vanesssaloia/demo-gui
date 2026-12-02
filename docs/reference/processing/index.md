---
icon: lucide/file-spreadsheet
tags:
    - csv
    - reader
    - xarray
---

# Data reader { #data-reader data-toc-label="Data reader" }

The `processing` module reads the `.csv` file and returns two `xarray.DataArray`:

1. the **beta series**, with shape (N,) and the `time` coordinate;
2. the **time-frequency matrix**, with shape (N, M) and the `time`, `freq` coordinates,
   where M is the number of frequency columns (5 to 35 Hz).

The expected header is defined in `demo_gui.processing.COL_NAMES`.

The rows are sorted by time when the file is read. `datetime_utils` has the helpers to
format datetimes and to convert them to and from seconds for the plots.
