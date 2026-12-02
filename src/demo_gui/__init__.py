# SPDX-FileCopyrightText: Vanessa Aloia
# SPDX-License-Identifier: MIT

"""demo-gui module init."""

__version__ = "1.0.0.dev0"

from importlib import resources

CSS_SHEET = resources.files(__package__).joinpath("app_style.css")
