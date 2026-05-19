"""
Unit tests for the Load module.

Tests cover:
- load_to_csv: File creation, content, error handling
- load_to_google_sheets: Error handling for missing credentials
- load_to_postgresql: Mocked engine, connection error handling
"""

import os
import pandas as pd
import pytest
from unittest.mock import patch, MagicMock

from utils.load import load_to_csv, load_to_google_sheets, load_to_postgresql

SAMPLE_DF = pd.DataFrame({
    "Title": ["T-shirt 1", "Pants 4", "Jacket 6"],
    "Price": [1634400.0, 1208000.0, 1408000.0],
    "Rating": [3.9, 4.2, 3.3],
    "Colors": [3, 3, 3],
    "Size": ["M", "XL", "S"],
    "Gender": ["Women", "Men", "Unisex"],
    "Timestamp": ["2026-05-17 18:00:00"] * 3,
})


class TestLoadToCsv:
    def test_csv_file_created(self, tmp_path):
        filepath = str(tmp_path / "test.csv")
        load_to_csv(SAMPLE_DF, filename=filepath)
        assert os.path.exists(filepath)

    def test_csv_correct_row_count(self, tmp_path):
        filepath = str(tmp_path / "test.csv")
        load_to_csv(SAMPLE_DF, filename=filepath)
        loaded = pd.read_csv(filepath)
        assert len(loaded) == len(SAMPLE_DF)

    def test_csv_correct_columns(self, tmp_path):
        filepath = str(tmp_path / "test.csv")
        load_to_csv(SAMPLE_DF, filename=filepath)
        loaded = pd.read_csv(filepath)
        assert list(loaded.columns) == list(SAMPLE_DF.columns)

    def test_csv_data_integrity(self, tmp_path):
        filepath = str(tmp_path / "test.csv")
        load_to_csv(SAMPLE_DF, filename=filepath)
        loaded = pd.read_csv(filepath)
        assert loaded["Title"].tolist() == SAMPLE_DF["Title"].tolist()

    def test_csv_empty_dataframe(self, tmp_path):
        filepath = str(tmp_path / "test_empty.csv")
        empty_df = pd.DataFrame(columns=["Title", "Price"])
        load_to_csv(empty_df, filename=filepath)
        assert os.path.exists(filepath)

    def test_csv_error_handling(self, capsys):
        """Test error handling when path is invalid."""
        load_to_csv(SAMPLE_DF, filename="/nonexistent/path/test.csv")
        captured = capsys.readouterr()
        assert "Error" in captured.out


class TestLoadToGoogleSheets:
    def test_gsheets_handles_missing_creds(self, capsys):
        load_to_google_sheets(SAMPLE_DF, "https://test.com", "nonexistent.json")
        captured = capsys.readouterr()
        assert "Error" in captured.out

    def test_gsheets_with_nan(self, capsys):
        df = pd.DataFrame({"Title": ["A", None], "Price": [1.0, float("nan")]})
        load_to_google_sheets(df, "https://test.com", "nonexistent.json")
        captured = capsys.readouterr()
        assert "Error" in captured.out


class TestLoadToPostgresql:
    @patch("sqlalchemy.create_engine")
    def test_postgresql_creates_engine(self, mock_ce):
        mock_engine = MagicMock()
        mock_conn = MagicMock()
        mock_engine.connect.return_value.__enter__ = MagicMock(return_value=mock_conn)
        mock_engine.connect.return_value.__exit__ = MagicMock(return_value=False)
        mock_ce.return_value = mock_engine

        load_to_postgresql(SAMPLE_DF, "postgresql+psycopg2://u:p@localhost/db")

    def test_postgresql_handles_connection_error(self, capsys):
        load_to_postgresql(SAMPLE_DF, "postgresql+psycopg2://x:x@localhost:9999/none")
        captured = capsys.readouterr()
        assert "Error" in captured.out

    def test_postgresql_empty_df(self, capsys):
        empty_df = pd.DataFrame(columns=["Title"])
        load_to_postgresql(empty_df, "postgresql+psycopg2://x:x@localhost:9999/none")
        captured = capsys.readouterr()
        assert "Error" in captured.out
