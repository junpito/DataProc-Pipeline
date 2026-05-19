"""
Extract module: Web scraping functions for Fashion Studio website.

This module handles fetching HTML pages and extracting product data
from https://fashion-studio.dicoding.dev/.
"""

import time
from datetime import datetime

import requests
from bs4 import BeautifulSoup


HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/96.0.4664.110 Safari/537.36"
    )
}

BASE_URL = "https://fashion-studio.dicoding.dev"


def fetch_page(url, retries=3):
    """Fetch HTML content from the given URL with retry logic.

    Args:
        url (str): The URL to fetch.
        retries (int): Number of retry attempts on failure (default 3).

    Returns:
        str or None: HTML content as string, or None if all retries failed.
    """
    for attempt in range(1, retries + 1):
        try:
            session = requests.Session()
            response = session.get(url, headers=HEADERS, timeout=10)
            response.raise_for_status()
            return response.text
        except requests.exceptions.RequestException as e:
            print(f"Error fetching {url} (attempt {attempt}/{retries}): {e}")
            if attempt < retries:
                time.sleep(2)
    return None


def extract_product_data(card):
    """Extract product data from a single product card element.

    Args:
        card (bs4.element.Tag): A BeautifulSoup Tag representing a product card
                                 (div.collection-card).

    Returns:
        dict or None: Dictionary containing product fields, or None if
                      extraction fails due to unexpected HTML structure.
    """
    try:
        # Extract title
        title_el = card.find("h3", class_="product-title")
        title = title_el.text.strip() if title_el else "Unknown"

        # Extract price — can be in <span class="price"> or <p class="price">
        price_span = card.find("span", class_="price")
        price_p = card.find("p", class_="price")

        if price_span:
            price = price_span.text.strip()
        elif price_p:
            price = price_p.text.strip()
        else:
            price = "Price Unavailable"

        # Extract remaining info from <p> tags inside .product-details
        details = card.find("div", class_="product-details")
        p_tags = details.find_all("p") if details else []

        rating = "Not Rated"
        colors = "0 Colors"
        size = "Unknown"
        gender = "Unknown"

        for p in p_tags:
            text = p.text.strip()
            # Skip price paragraph (already handled)
            if p.get("class") and "price" in p.get("class"):
                continue
            if text.startswith("Rating:"):
                rating = text
            elif "Colors" in text:
                colors = text
            elif text.startswith("Size:"):
                size = text
            elif text.startswith("Gender:"):
                gender = text

        return {
            "Title": title,
            "Price": price,
            "Rating": rating,
            "Colors": colors,
            "Size": size,
            "Gender": gender,
        }

    except Exception as e:
        print(f"Error extracting product data: {e}")
        return None


def scrape_page(html_content):
    """Parse HTML content and extract all product data from a single page.

    Args:
        html_content (str): Raw HTML content of a page.

    Returns:
        list[dict]: List of product dictionaries extracted from the page.
    """
    try:
        soup = BeautifulSoup(html_content, "html.parser")
        cards = soup.find_all("div", class_="collection-card")

        products = []
        for card in cards:
            product = extract_product_data(card)
            if product is not None:
                products.append(product)

        return products

    except Exception as e:
        print(f"Error parsing page content: {e}")
        return []


def scrape_all_pages(base_url=BASE_URL, total_pages=50, delay=1):
    """Scrape product data from all pages of the Fashion Studio website.

    Adds a 'Timestamp' field to each product indicating when the
    extraction was performed.

    Args:
        base_url (str): The base URL of the website.
        total_pages (int): Number of pages to scrape (default 50).
        delay (int): Delay in seconds between page requests (default 1).

    Returns:
        list[dict]: Combined list of all product dictionaries.
    """
    all_products = []
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    for page_num in range(1, total_pages + 1):
        try:
            if page_num == 1:
                url = base_url
            else:
                url = f"{base_url}/page{page_num}"

            print(f"Scraping page {page_num}/{total_pages}: {url}")

            html_content = fetch_page(url)
            if html_content is None:
                print(f"Failed to fetch page {page_num}, skipping...")
                continue

            products = scrape_page(html_content)

            # Add timestamp to each product
            for product in products:
                product["Timestamp"] = timestamp

            all_products.extend(products)
            print(f"  -> Extracted {len(products)} products (total: {len(all_products)})")

            if page_num < total_pages:
                time.sleep(delay)

        except Exception as e:
            print(f"Error scraping page {page_num}: {e}")
            continue

    print(f"\nScraping complete! Total products extracted: {len(all_products)}")
    return all_products
