# SPDX-FileCopyrightText: Vanessa Aloia
# SPDX-License-Identifier: MIT

"""Shared pytest fixtures for demo-gui tests."""

import os

import pytest

# NOTE: no display needed, Qt widgets are rendered offscreen
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


from tests.fixtures.csv_data import get_csv_data, write_csv  # noqa: E402


@pytest.fixture
def csv_test_data() -> dict:
    """Return synthetic data in the .csv layout."""
    return get_csv_data()


@pytest.fixture
def csv_file(tmp_path, csv_test_data: dict):
    """Return the path of a valid .csv file written in a temporary folder."""
    return write_csv(tmp_path, csv_test_data)
