# SPDX-FileCopyrightText: Vanessa Aloia
# SPDX-License-Identifier: MIT

"""Test data fixtures for the reader and GUI tests."""

from pathlib import Path

import numpy as np
import pandas as pd

from demo_gui.processing import BETA_HEAD, FREQ_ARRAY, TIME_FREQ_HEAD, TIME_HEAD

N_SAMPLES = 120
START_TIME = "2026-01-01 10:00:00"


def get_csv_data() -> dict:
    """Return synthetic data in the .csv layout expected by the reader.

    Beta series: small values (< 1) to check the axis without SI prefix.
    Time-frequency: gaussian peak at 20 Hz, so the frequency profile has a known maximum.

    Returns
    -------
    dict
        data frame to be written and expected arrays
    """
    time = pd.date_range(START_TIME, periods=N_SAMPLES, freq="10min")
    rng = np.random.default_rng(0)
    beta = 0.3 + 0.15 * np.sin(np.arange(N_SAMPLES) / 10) + 0.01 * rng.standard_normal(N_SAMPLES)
    peak = np.exp(-(((FREQ_ARRAY - 20) / 4) ** 2))
    time_freq = 0.05 * np.abs(rng.standard_normal((N_SAMPLES, len(FREQ_ARRAY)))) + peak[None, :]

    df = pd.DataFrame({TIME_HEAD: time.strftime("%Y-%m-%d %H:%M:%S"), BETA_HEAD: beta})
    for ix, head in enumerate(TIME_FREQ_HEAD):
        df[head] = time_freq[:, ix]

    return {
        "data frame": df,
        "time": time.values,
        "beta": beta,
        "time freq": time_freq,
        "freq": FREQ_ARRAY,
        "peak freq": 20,
    }


def write_csv(folder: Path, data: dict, name: str = "data.csv") -> Path:
    """Write the fixture data frame to a .csv file.

    Parameters
    ----------
    folder : Path
        output folder
    data : dict
        fixture data from ``get_csv_data``
    name : str, optional
        file name, by default "data.csv"

    Returns
    -------
    Path
        path of the written file
    """
    file_path = folder / name
    data["data frame"].to_csv(file_path, index=False)
    return file_path
