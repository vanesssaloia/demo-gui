# SPDX-FileCopyrightText: Vanessa Aloia
# SPDX-License-Identifier: MIT

"""Datetime converter utils file."""

import numpy as np
import pandas as pd


def format_datetime(value) -> str:
    """Format a datetime (np.datetime64, pandas Timestamp, ...) as 'YYYY-MM-DD HH:MM:SS'.

    Parameters
    ----------
    value : np.datetime64 | pd.Timestamp | datetime | str
        datetime-like value

    Returns
    -------
    str
        formatted date and time (no 'T' separator)
    """
    return pd.Timestamp(value).strftime("%Y-%m-%d %H:%M:%S")


def datetime_arr_to_seconds(time_arr: np.ndarray) -> np.ndarray:
    """Convert a datetime64 array to float seconds.

    Parameters
    ----------
    time_arr : np.ndarray
        datetime64 array

    Returns
    -------
    np.ndarray
        seconds since epoch
    """
    return time_arr.astype("datetime64[ns]").astype("int64") / 1e9


def float_to_datetime64(seconds: float) -> np.datetime64:
    """Convert float seconds since epoch back to datetime64[ns].

    Parameters
    ----------
    seconds : float
        seconds since epoch

    Returns
    -------
    np.datetime64
        corresponding datetime
    """
    return np.datetime64(int(round(seconds * 1e9)), "ns")
