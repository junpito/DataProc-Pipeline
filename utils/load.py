"""
Load module: Functions to save transformed data to various repositories.

Supports three storage backends:
1. CSV file (flat file)
2. Google Sheets (via gspread + service account)
3. PostgreSQL (via SQLAlchemy)
"""

import pandas as pd


def load_to_csv(df, filename="products.csv"):
    """Save DataFrame to a CSV file.

    Args:
        df (pd.DataFrame): Cleaned product data.
        filename (str): Output CSV file path (default: "products.csv").

    Raises:
        Prints error message if saving fails.
    """
    try:
        df.to_csv(filename, index=False)
        print(f"Data successfully saved to {filename} ({len(df)} rows)")
    except Exception as e:
        print(f"Error saving to CSV: {e}")


def load_to_google_sheets(df, spreadsheet_url, credentials_file="google-sheets-api.json"):
    """Save DataFrame to a Google Sheets spreadsheet.

    Requires a service account JSON key file and the spreadsheet
    must be shared with the service account email as Editor.

    Args:
        df (pd.DataFrame): Cleaned product data.
        spreadsheet_url (str): Full URL of the Google Sheets spreadsheet.
        credentials_file (str): Path to service account JSON key file.
    """
    try:
        import gspread
        from oauth2client.service_account import ServiceAccountCredentials
    except ImportError:
        print("Error: gspread and oauth2client are required. Install with:")
        print("  pip install gspread oauth2client")
        return

    try:
        scope = [
            "https://spreadsheets.google.com/feeds",
            "https://www.googleapis.com/auth/drive",
        ]
        credentials = ServiceAccountCredentials.from_json_keyfile_name(
            credentials_file, scope
        )
        client = gspread.authorize(credentials)

        spreadsheet = client.open_by_url(spreadsheet_url)
        worksheet = spreadsheet.sheet1

        # Clear existing data
        worksheet.clear()

        # Prepare data: header + rows
        header = df.columns.tolist()
        
        # Convert any datetime columns to string to avoid JSON serialization errors
        df_for_sheets = df.copy()
        for col in df_for_sheets.select_dtypes(include=['datetime', 'datetimetz']).columns:
            df_for_sheets[col] = df_for_sheets[col].astype(str)
            
        # Convert NaN to empty string for Google Sheets compatibility
        rows = df_for_sheets.fillna("").values.tolist()

        # Update sheet with header and data
        worksheet.update([header] + rows)

        print(f"Data successfully saved to Google Sheets ({len(df)} rows)")
        print(f"URL: {spreadsheet_url}")

    except Exception as e:
        print(f"Error saving to Google Sheets: {e}")


def load_to_postgresql(df, db_url):
    """Save DataFrame to a PostgreSQL database table.

    Creates or replaces the 'products' table in the specified database.

    Args:
        df (pd.DataFrame): Cleaned product data.
        db_url (str): SQLAlchemy database URL.
                      Format: postgresql+psycopg2://user:password@host:port/dbname
    """
    try:
        from sqlalchemy import create_engine
    except ImportError:
        print("Error: sqlalchemy is required. Install with:")
        print("  pip install sqlalchemy psycopg2-binary")
        return

    try:
        engine = create_engine(db_url)
        with engine.connect() as connection:
            df.to_sql("products", con=connection, if_exists="replace", index=False)
            connection.commit()
        print(f"Data successfully saved to PostgreSQL table 'products' ({len(df)} rows)")

    except Exception as e:
        print(f"Error saving to PostgreSQL: {e}")
