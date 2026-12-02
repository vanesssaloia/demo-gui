# SPDX-FileCopyrightText: Vanessa Aloia
# SPDX-License-Identifier: MIT

"""Reader of the .csv data file."""

import numpy as np
import pandas as pd
import xarray as xr

from demo_gui.processing import (
    BETA_HEAD,
    BETA_TITLE,
    COL_NAMES,
    FREQ_ARRAY,
    TIME_FREQ_HEAD,
    TIME_FREQ_TITLE,
    TIME_HEAD,
)


def data_reader(file_path: str) -> tuple[xr.DataArray, xr.DataArray]:
    """Read a .csv file with the beta series and the time-frequency matrix.

    The file shall have the columns ``Time, Beta, 5, 6, ..., 35``: one row per time sample,
    the frequency columns are the values of the time-frequency matrix. The rows are sorted by
    time, so the samples do not need to be in chronological order in the file.

    Parameters
    ----------
    file_path : str
        path of the .csv file (the extension is not case sensitive)

    Returns
    -------
    beta_xarr : xr.DataArray
        beta series with shape (N,) and "time" coordinate
    time_freq_xarr : xr.DataArray
        time-frequency matrix with shape (N, M) and ("time", "freq") coordinates

    Raises
    ------
    ValueError
        if the file is not a .csv, cannot be parsed, has not the expected header, has no
        rows, has invalid date and time values, has non-numeric data or has no valid
        (finite) value in the beta series or in the time-frequency matrix
    """
    if not file_path.lower().endswith(".csv"):
        raise ValueError("File does not have the correct extension.\nPlease select a .csv file.")

    try:
        df = pd.read_csv(file_path, sep=",")
    except (pd.errors.EmptyDataError, pd.errors.ParserError) as exc:
        raise ValueError("File cannot be read as a .csv.\nPlease select a valid file.") from exc

    if list(df.columns) != COL_NAMES:
        raise ValueError("Invalid column header.\nPlease select a valid file.")

    if df.empty:
        raise ValueError("File does not contain any data.\nPlease select a valid file.")

    time_arr = _parse_time(df[TIME_HEAD])

    try:
        values = df[COL_NAMES[1:]].apply(pd.to_numeric)
    except (ValueError, TypeError) as exc:
        raise ValueError("Non-numeric values in the data.\nPlease select a valid file.") from exc
    beta_arr = values[BETA_HEAD].to_numpy(dtype=float)
    time_freq_mat = values[TIME_FREQ_HEAD].to_numpy(dtype=float)

    if not np.isfinite(beta_arr).any() or not np.isfinite(time_freq_mat).any():
        raise ValueError("The data do not contain any valid value.\nPlease select a valid file.")

    # the ROI selection by time label needs a monotonic time axis
    order = np.argsort(time_arr, kind="stable")
    time_arr, beta_arr, time_freq_mat = time_arr[order], beta_arr[order], time_freq_mat[order]

    beta_xarr = xr.DataArray(
        beta_arr, dims="time", coords={"time": time_arr}, name=BETA_TITLE, attrs={"udm": "nV"}
    )
    time_freq_xarr = xr.DataArray(
        time_freq_mat,
        dims=("time", "freq"),
        coords={"time": time_arr, "freq": FREQ_ARRAY},
        name=TIME_FREQ_TITLE,
    )

    return beta_xarr, time_freq_xarr


def _parse_time(column: pd.Series) -> np.ndarray:
    """Convert the time column to a datetime64[ns] array (UTC, no time zone information).

    Parameters
    ----------
    column : pd.Series
        time column of the .csv file

    Returns
    -------
    np.ndarray
        datetime64[ns] array

    Raises
    ------
    ValueError
        if a value is not a valid date and time
    """
    message = "Invalid date and time in the 'Time' column.\nPlease select a valid file."
    if pd.api.types.is_numeric_dtype(column):
        raise ValueError(message)
    try:
        parsed = pd.to_datetime(column, utc=True)
    except (ValueError, TypeError) as exc:
        raise ValueError(message) from exc
    if parsed.isna().any():
        raise ValueError(message)
    return parsed.dt.tz_localize(None).to_numpy(dtype="datetime64[ns]")
