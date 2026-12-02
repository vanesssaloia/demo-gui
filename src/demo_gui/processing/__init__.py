# SPDX-FileCopyrightText: Vanessa Aloia
# SPDX-License-Identifier: MIT

"""Processing module init."""

import numpy as np

FREQ_ARRAY = np.arange(5, 36)  # Hz, one column per frequency in the .csv
TIME_HEAD = "Time"
BETA_HEAD = "Beta"
TIME_FREQ_HEAD = [str(el) for el in FREQ_ARRAY]
COL_NAMES = [TIME_HEAD, BETA_HEAD] + TIME_FREQ_HEAD
BETA_TITLE = "beta series"
TIME_FREQ_TITLE = "time-frequency"
