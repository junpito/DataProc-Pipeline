"""
Transform module: Data cleaning and transformation functions.

This module handles cleaning raw scraped data, converting types,
removing invalid/duplicate/null rows, and preparing data for storage.
"""

import re
import pandas as pd


# Exchange rate: 1 USD = Rp17.695 wallahi we're finished
EXCHANGE_RATE_USD_TO_IDR = 17695


def transform_to_dataframe(data):
    """Convert a list of dictionaries into a pandas DataFrame.

    Args:
        data (list[dict]): Raw product data from scraping.

    Returns:
        pd.DataFrame: DataFrame with raw product data.
    """
    try:
        return pd.DataFrame(data)
    except Exception as e:
        print(f"Error converting data to DataFrame: {e}")
        return pd.DataFrame()


def clean_price(price_str):
    """Clean price string: remove '$', convert to float in Rupiah.

    Converts dollar price to Rupiah using exchange rate Rp17.695.
    Returns NaN for invalid/unavailable prices.

    Args:
        price_str (str): Raw price string (e.g., "$102.15" or "Price Unavailable").

    Returns:
        float or NaN: Price in Rupiah, or NaN if invalid.
    """
    if not isinstance(price_str, str):
        return float("nan")

    price_str = price_str.strip()

    if "Unavailable" in price_str or price_str == "":
        return float("nan")

    cleaned = price_str.replace("$", "").replace(",", "").strip()

    try:
        price_usd = float(cleaned)
        return price_usd * EXCHANGE_RATE_USD_TO_IDR
    except ValueError:
        return float("nan")


def clean_rating(rating_str):
    """Clean rating string to numeric float value.

    Extracts the numeric rating from strings like "Rating: ⭐ 3.9 / 5".
    Returns NaN for invalid/unrated products.

    Args:
        rating_str (str): Raw rating string.

    Returns:
        float or NaN: Cleaned rating value (e.g., 3.9).
    """
    if not isinstance(rating_str, str):
        return float("nan")

    if "Invalid" in rating_str or "Not Rated" in rating_str:
        return float("nan")

    match = re.search(r"(\d+\.?\d*)\s*/\s*5", rating_str)
    if match:
        return float(match.group(1))

    return float("nan")


def clean_colors(colors_str):
    """Extract the number of colors as integer from string.

    Args:
        colors_str (str): Raw colors string (e.g., "5 Colors").

    Returns:
        int or NaN: Number of colors.
    """
    if not isinstance(colors_str, str):
        return float("nan")

    match = re.search(r"(\d+)", colors_str)
    if match:
        return int(match.group(1))

    return float("nan")


def clean_size(size_str):
    """Clean size string by removing 'Size: ' prefix.

    Args:
        size_str (str): Raw size string (e.g., "Size: M").

    Returns:
        str: Cleaned size value (e.g., "M").
    """
    if not isinstance(size_str, str):
        return "Unknown"

    return size_str.replace("Size:", "").strip()


def clean_gender(gender_str):
    """Clean gender string by removing 'Gender: ' prefix.

    Args:
        gender_str (str): Raw gender string (e.g., "Gender: Men").

    Returns:
        str: Cleaned gender value (e.g., "Men").
    """
    if not isinstance(gender_str, str):
        return "Unknown"

    return gender_str.replace("Gender:", "").strip()


def transform_data(data):
    """Apply all transformations to raw scraped data.

    Pipeline:
    1. Convert to DataFrame.
    2. Clean Price: remove '$', convert USD to Rupiah (×Rp17.695).
    3. Clean Rating: extract numeric float value.
    4. Clean Colors: extract integer.
    5. Clean Size: remove 'Size: ' prefix.
    6. Clean Gender: remove 'Gender: ' prefix.
    7. Drop rows with invalid title ("Unknown Product").
    8. Drop rows with any null/NaN values.
    9. Drop duplicate rows.
    10. Enforce correct data types.

    Args:
        data (list[dict]): Raw product data from scraping.

    Returns:
        pd.DataFrame: Cleaned and transformed DataFrame.
    """
    try:
        df = transform_to_dataframe(data)

        if df.empty:
            return df

        # Apply cleaning functions
        df["Price"] = df["Price"].apply(clean_price)
        df["Rating"] = df["Rating"].apply(clean_rating)
        df["Colors"] = df["Colors"].apply(clean_colors)
        df["Size"] = df["Size"].apply(clean_size)
        df["Gender"] = df["Gender"].apply(clean_gender)

        # Drop rows with invalid title ("Unknown Product")
        df = df[df["Title"] != "Unknown Product"]

        # Drop rows with any null/NaN values
        df = df.dropna()

        # Drop duplicate rows
        df = df.drop_duplicates()

        # Reset index after dropping rows
        df = df.reset_index(drop=True)

        # Enforce correct data types
        df["Title"] = df["Title"].astype("object")
        df["Price"] = df["Price"].astype("float64")
        df["Rating"] = df["Rating"].astype("float64")
        df["Colors"] = df["Colors"].astype("int64")
        df["Size"] = df["Size"].astype("object")
        df["Gender"] = df["Gender"].astype("object")

        # Keep Timestamp column if present (from extract phase)
        if "Timestamp" in df.columns:
            df["Timestamp"] = pd.to_datetime(df["Timestamp"])

        return df

    except Exception as e:
        print(f"Error during data transformation: {e}")
        return pd.DataFrame()
