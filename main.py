"""
Main ETL Pipeline Orchestrator.

This script runs the complete ETL pipeline:
1. EXTRACT  - Scrape product data from Fashion Studio website.
2. TRANSFORM - Clean and transform the raw data.
3. LOAD     - Save to CSV, Google Sheets, and PostgreSQL.
"""

from utils.extract import scrape_all_pages, BASE_URL
from utils.transform import transform_data
from utils.load import load_to_csv, load_to_google_sheets, load_to_postgresql


def main():
    """Run the complete ETL pipeline."""

    print("=" * 60)
    print("  ETL Pipeline - Fashion Studio Competitor Analysis")
    print("=" * 60)

    # ─── EXTRACT ──────────────────────────────────────────────
    print("\n[1/3] EXTRACT: Scraping product data...\n")
    raw_data = scrape_all_pages(base_url=BASE_URL, total_pages=50, delay=1)

    if not raw_data:
        print("No data extracted. Pipeline aborted.")
        return

    print(f"\nRaw data extracted: {len(raw_data)} products")

    # ─── TRANSFORM ────────────────────────────────────────────
    print("\n[2/3] TRANSFORM: Cleaning and transforming data...\n")
    clean_df = transform_data(raw_data)
    print(f"Transformation complete: {len(clean_df)} clean rows")
    print(f"(Dropped {len(raw_data) - len(clean_df)} invalid/duplicate/null rows)\n")
    print(clean_df.info())

    # ─── LOAD ─────────────────────────────────────────────────
    print("\n[3/3] LOAD: Saving data to repositories...\n")

    # 1. CSV (always)
    load_to_csv(clean_df, filename="products.csv")

    # 2. Google Sheets 
    SPREADSHEET_URL = "https://docs.google.com/spreadsheets/d/1ybdWcoQNNsFt09dCt6m-To9It0lsBn_RsFSKZ965Grg/edit?gid=0#gid=0"
    load_to_google_sheets(clean_df, SPREADSHEET_URL, "google-sheets-api.json")

    # 3. PostgreSQL 
    DB_URL = "postgresql+psycopg2://developer:secretpassword@localhost:5432/fashiondb"
    load_to_postgresql(clean_df, DB_URL)

    print("\n" + "=" * 60)
    print("  ETL Pipeline completed successfully!")
    print("=" * 60)


if __name__ == "__main__":
    main()
