# SPDX-FileCopyrightText: Vanessa Aloia
# SPDX-License-Identifier: MIT

"""Test for the .csv data reader."""

import numpy as np
import pytest

from demo_gui.processing import BETA_TITLE, TIME_FREQ_TITLE
from demo_gui.processing.reader import data_reader
from tests.fixtures.csv_data import write_csv


class TestDataReader:
    """Class to test the data reader."""

    @pytest.fixture(autouse=True)
    def setup_data(self, tmp_path, csv_test_data: dict, csv_file) -> None:
        """Load data from fixture."""
        self.folder = tmp_path
        self.data = csv_test_data
        self.file_path = str(csv_file)
        self.atol = 1e-12

    def test_reader(self) -> None:
        """Test output shapes, coordinates and values with a valid file."""
        beta, time_freq = data_reader(self.file_path)
        n_freq = len(self.data["freq"])
        assert beta.shape == self.data["beta"].shape
        assert time_freq.shape == (len(self.data["time"]), n_freq)
        assert beta.name == BETA_TITLE
        assert time_freq.name == TIME_FREQ_TITLE
        assert time_freq.dims == ("time", "freq")
        np.testing.assert_array_equal(beta["time"].values, self.data["time"])
        np.testing.assert_array_equal(time_freq["freq"].values, self.data["freq"])
        np.testing.assert_allclose(beta.values, self.data["beta"], atol=self.atol, rtol=0)
        np.testing.assert_allclose(
            time_freq.values, self.data["time freq"], atol=self.atol, rtol=0
        )

    def test_reader_wrong_extension(self) -> None:
        """Not a .csv file."""
        with pytest.raises(ValueError, match="extension"):
            data_reader(self.file_path.replace(".csv", ".txt"))

    def test_reader_wrong_header(self) -> None:
        """Missing frequency column."""
        self.data["data frame"] = self.data["data frame"].drop(columns=["35"])
        file_path = write_csv(self.folder, self.data, "wrong_header.csv")
        with pytest.raises(ValueError, match="header"):
            data_reader(str(file_path))

    def test_reader_wrong_column_order(self) -> None:
        """Beta and Time columns swapped."""
        df = self.data["data frame"]
        cols = list(df.columns)
        cols[0], cols[1] = cols[1], cols[0]
        self.data["data frame"] = df[cols]
        file_path = write_csv(self.folder, self.data, "wrong_order.csv")
        with pytest.raises(ValueError, match="header"):
            data_reader(str(file_path))
