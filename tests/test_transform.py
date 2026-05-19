"""
Unit tests for the Transform module.

Tests cover:
- clean_price: Dollar to Rupiah conversion, edge cases
- clean_rating: Rating extraction from various formats
- clean_colors: Integer extraction
- clean_size / clean_gender: Prefix removal
- transform_data: Full pipeline (Rupiah conversion, drop null/duplicates/invalid)
"""

import math
import pandas as pd
import pytest

from utils.transform import (
    transform_to_dataframe,
    clean_price,
    clean_rating,
    clean_colors,
    clean_size,
    clean_gender,
    transform_data,
    EXCHANGE_RATE_USD_TO_IDR,
)


SAMPLE_RAW_DATA = [
    {
        "Title": "T-shirt 1",
        "Price": "$102.15",
        "Rating": "Rating: ⭐ 3.9 / 5",
        "Colors": "3 Colors",
        "Size": "Size: M",
        "Gender": "Gender: Women",
        "Timestamp": "2026-05-17 18:00:00",
    },
    {
        "Title": "Pants 16",
        "Price": "Price Unavailable",
        "Rating": "Not Rated",
        "Colors": "8 Colors",
        "Size": "Size: S",
        "Gender": "Gender: Men",
        "Timestamp": "2026-05-17 18:00:00",
    },
    {
        "Title": "Unknown Product",
        "Price": "$50.00",
        "Rating": "Rating: ⭐ Invalid Rating / 5",
        "Colors": "5 Colors",
        "Size": "Size: M",
        "Gender": "Gender: Men",
        "Timestamp": "2026-05-17 18:00:00",
    },
    {
        "Title": "Jacket 6",
        "Price": "$75.50",
        "Rating": "Rating: ⭐ 4.2 / 5",
        "Colors": "3 Colors",
        "Size": "Size: L",
        "Gender": "Gender: Unisex",
        "Timestamp": "2026-05-17 18:00:00",
    },
]


# ── Tests for clean_price ───────────────────────────────────

class TestCleanPrice:
    def test_normal_price_converted_to_rupiah(self):
        result = clean_price("$102.15")
        assert result == 102.15 * EXCHANGE_RATE_USD_TO_IDR

    def test_price_without_dollar(self):
        result = clean_price("55.99")
        assert result == 55.99 * EXCHANGE_RATE_USD_TO_IDR

    def test_price_unavailable(self):
        assert math.isnan(clean_price("Price Unavailable"))

    def test_empty_string(self):
        assert math.isnan(clean_price(""))

    def test_none_value(self):
        assert math.isnan(clean_price(None))

    def test_price_with_comma(self):
        result = clean_price("$1,250.00")
        assert result == 1250.00 * EXCHANGE_RATE_USD_TO_IDR

    def test_price_invalid_string(self):
        assert math.isnan(clean_price("abc"))


# ── Tests for clean_rating ──────────────────────────────────

class TestCleanRating:
    def test_normal_rating(self):
        assert clean_rating("Rating: ⭐ 3.9 / 5") == 3.9

    def test_integer_rating(self):
        assert clean_rating("Rating: ⭐ 4 / 5") == 4.0

    def test_invalid_rating(self):
        assert math.isnan(clean_rating("Rating: ⭐ Invalid Rating / 5"))

    def test_not_rated(self):
        assert math.isnan(clean_rating("Not Rated"))

    def test_none_value(self):
        assert math.isnan(clean_rating(None))

    def test_rating_no_match(self):
        assert math.isnan(clean_rating("Rating: something"))


# ── Tests for clean_colors ──────────────────────────────────

class TestCleanColors:
    def test_normal_colors(self):
        assert clean_colors("3 Colors") == 3

    def test_many_colors(self):
        assert clean_colors("8 Colors") == 8

    def test_single_color(self):
        assert clean_colors("1 Colors") == 1

    def test_none_value(self):
        assert math.isnan(clean_colors(None))

    def test_no_digits(self):
        assert math.isnan(clean_colors("No colors available"))


# ── Tests for clean_size ────────────────────────────────────

class TestCleanSize:
    def test_normal_size(self):
        assert clean_size("Size: M") == "M"

    def test_xl_size(self):
        assert clean_size("Size: XL") == "XL"

    def test_none_value(self):
        assert clean_size(None) == "Unknown"


# ── Tests for clean_gender ──────────────────────────────────

class TestCleanGender:
    def test_men(self):
        assert clean_gender("Gender: Men") == "Men"

    def test_women(self):
        assert clean_gender("Gender: Women") == "Women"

    def test_unisex(self):
        assert clean_gender("Gender: Unisex") == "Unisex"

    def test_none_value(self):
        assert clean_gender(None) == "Unknown"


# ── Tests for transform_to_dataframe ────────────────────────

class TestTransformToDataframe:
    def test_returns_dataframe(self):
        result = transform_to_dataframe(SAMPLE_RAW_DATA)
        assert isinstance(result, pd.DataFrame)

    def test_correct_shape(self):
        result = transform_to_dataframe(SAMPLE_RAW_DATA)
        assert result.shape == (4, 7)  # 7 columns including Timestamp

    def test_empty_list(self):
        result = transform_to_dataframe([])
        assert result.empty


# ── Tests for transform_data (full pipeline) ────────────────

class TestTransformData:
    def test_returns_dataframe(self):
        result = transform_data(SAMPLE_RAW_DATA)
        assert isinstance(result, pd.DataFrame)

    def test_unknown_products_removed(self):
        result = transform_data(SAMPLE_RAW_DATA)
        assert "Unknown Product" not in result["Title"].values

    def test_no_null_values(self):
        """Rubric: data must have no null values."""
        result = transform_data(SAMPLE_RAW_DATA)
        assert result.isnull().sum().sum() == 0

    def test_no_duplicate_rows(self):
        """Rubric: data must have no duplicate rows."""
        data_with_dup = SAMPLE_RAW_DATA + [SAMPLE_RAW_DATA[0]]  # add duplicate
        result = transform_data(data_with_dup)
        assert result.duplicated().sum() == 0

    def test_price_in_rupiah(self):
        """Rubric: Price must be converted to Rupiah (×17.695)."""
        result = transform_data(SAMPLE_RAW_DATA)
        # T-shirt 1: $102.15 * 17.695 = 1,809.34
        tshirt = result[result["Title"] == "T-shirt 1"]
        if not tshirt.empty:
            assert tshirt["Price"].values[0] == 102.15 * EXCHANGE_RATE_USD_TO_IDR

    def test_price_is_float(self):
        result = transform_data(SAMPLE_RAW_DATA)
        assert result["Price"].dtype == "float64"

    def test_rating_is_float(self):
        result = transform_data(SAMPLE_RAW_DATA)
        assert result["Rating"].dtype == "float64"

    def test_colors_is_int(self):
        result = transform_data(SAMPLE_RAW_DATA)
        assert result["Colors"].dtype == "int64"

    def test_size_is_object(self):
        result = transform_data(SAMPLE_RAW_DATA)
        assert result["Size"].dtype in ["object", "string"]

    def test_gender_is_object(self):
        result = transform_data(SAMPLE_RAW_DATA)
        assert result["Gender"].dtype in ["object", "string"]

    def test_timestamp_present(self):
        """Rubric (Skilled): Timestamp column must exist."""
        result = transform_data(SAMPLE_RAW_DATA)
        assert "Timestamp" in result.columns

    def test_size_cleaned(self):
        result = transform_data(SAMPLE_RAW_DATA)
        for val in result["Size"]:
            assert "Size:" not in val

    def test_gender_cleaned(self):
        result = transform_data(SAMPLE_RAW_DATA)
        for val in result["Gender"]:
            assert "Gender:" not in val

    def test_empty_data(self):
        result = transform_data([])
        assert result.empty

    def test_correct_row_count(self):
        """4 raw - 1 Unknown Product - 1 null Price/Rating = 2 clean rows."""
        result = transform_data(SAMPLE_RAW_DATA)
        # T-shirt 1 (valid) + Jacket 6 (valid) = 2
        # Pants 16 dropped (Price Unavailable → NaN)
        # Unknown Product dropped (invalid title)
        assert len(result) == 2

    def test_error_handling(self):
        """Test that transform_data handles invalid input gracefully."""
        result = transform_data("not a list")
        assert isinstance(result, pd.DataFrame)
