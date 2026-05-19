"""
Unit tests for the Extract module.

Tests cover:
- fetch_page: HTTP request handling (success & failure)
- extract_product_data: Parsing individual product cards with error handling
- scrape_page: Parsing a full HTML page with error handling
- scrape_all_pages: Multi-page scraping with timestamp and error handling
"""

from unittest.mock import patch, MagicMock
import pytest
from bs4 import BeautifulSoup

from utils.extract import fetch_page, extract_product_data, scrape_page, scrape_all_pages


# ── Sample HTML Fixtures ────────────────────────────────────

SAMPLE_PRODUCT_CARD = """
<div class="collection-card">
  <div>
    <img class="collection-image" src="image.jpg" alt="T-shirt 1">
  </div>
  <div class="product-details">
    <h3 class="product-title">T-shirt 1</h3>
    <div class="price-container">
      <span class="price">$102.15</span>
    </div>
    <p>Rating: ⭐ 3.9 / 5</p>
    <p>3 Colors</p>
    <p>Size: M</p>
    <p>Gender: Women</p>
  </div>
</div>
"""

SAMPLE_CARD_PRICE_UNAVAILABLE = """
<div class="collection-card">
  <div class="product-details">
    <h3 class="product-title">Pants 16</h3>
    <p class="price">Price Unavailable</p>
    <p>Rating: Not Rated</p>
    <p>8 Colors</p>
    <p>Size: S</p>
    <p>Gender: Men</p>
  </div>
</div>
"""

SAMPLE_CARD_INVALID_RATING = """
<div class="collection-card">
  <div class="product-details">
    <h3 class="product-title">Unknown Product</h3>
    <div class="price-container">
      <span class="price">$50.00</span>
    </div>
    <p>Rating: ⭐ Invalid Rating / 5</p>
    <p>5 Colors</p>
    <p>Size: M</p>
    <p>Gender: Men</p>
  </div>
</div>
"""

SAMPLE_CARD_NO_PRICE = """
<div class="collection-card">
  <div class="product-details">
    <h3 class="product-title">Hoodie 3</h3>
    <p>Rating: ⭐ 4.8 / 5</p>
    <p>3 Colors</p>
    <p>Size: L</p>
    <p>Gender: Unisex</p>
  </div>
</div>
"""

SAMPLE_CARD_NO_TITLE = """
<div class="collection-card">
  <div class="product-details">
    <div class="price-container">
      <span class="price">$25.00</span>
    </div>
    <p>Rating: ⭐ 3.0 / 5</p>
    <p>2 Colors</p>
    <p>Size: S</p>
    <p>Gender: Men</p>
  </div>
</div>
"""

SAMPLE_PAGE_HTML = f"""
<html>
<body>
  {SAMPLE_PRODUCT_CARD}
  {SAMPLE_CARD_PRICE_UNAVAILABLE}
  {SAMPLE_CARD_INVALID_RATING}
</body>
</html>
"""


# ── Tests for fetch_page ────────────────────────────────────

class TestFetchPage:
    @patch("utils.extract.requests.Session")
    def test_fetch_page_success(self, mock_session_cls):
        mock_session = MagicMock()
        mock_response = MagicMock()
        mock_response.text = "<html>test</html>"
        mock_response.raise_for_status = MagicMock()
        mock_session.get.return_value = mock_response
        mock_session_cls.return_value = mock_session

        result = fetch_page("https://example.com")
        assert result == "<html>test</html>"

    @patch("utils.extract.requests.Session")
    def test_fetch_page_http_error(self, mock_session_cls):
        import requests as req
        mock_session = MagicMock()
        mock_response = MagicMock()
        mock_response.raise_for_status.side_effect = req.exceptions.HTTPError("404")
        mock_session.get.return_value = mock_response
        mock_session_cls.return_value = mock_session

        assert fetch_page("https://example.com/404", retries=1) is None

    @patch("utils.extract.requests.Session")
    def test_fetch_page_connection_error(self, mock_session_cls):
        import requests as req
        mock_session = MagicMock()
        mock_session.get.side_effect = req.exceptions.ConnectionError("Failed")
        mock_session_cls.return_value = mock_session

        assert fetch_page("https://unreachable.example.com", retries=1) is None


# ── Tests for extract_product_data ──────────────────────────

class TestExtractProductData:
    def test_extract_normal_product(self):
        soup = BeautifulSoup(SAMPLE_PRODUCT_CARD, "html.parser")
        card = soup.find("div", class_="collection-card")
        result = extract_product_data(card)

        assert result["Title"] == "T-shirt 1"
        assert result["Price"] == "$102.15"
        assert "3.9" in result["Rating"]
        assert "3 Colors" in result["Colors"]
        assert "M" in result["Size"]
        assert "Women" in result["Gender"]

    def test_extract_product_price_unavailable(self):
        soup = BeautifulSoup(SAMPLE_CARD_PRICE_UNAVAILABLE, "html.parser")
        card = soup.find("div", class_="collection-card")
        result = extract_product_data(card)

        assert result["Title"] == "Pants 16"
        assert "Unavailable" in result["Price"]

    def test_extract_product_invalid_rating(self):
        soup = BeautifulSoup(SAMPLE_CARD_INVALID_RATING, "html.parser")
        card = soup.find("div", class_="collection-card")
        result = extract_product_data(card)

        assert result["Title"] == "Unknown Product"
        assert "Invalid" in result["Rating"]

    def test_extract_product_no_price_element(self):
        soup = BeautifulSoup(SAMPLE_CARD_NO_PRICE, "html.parser")
        card = soup.find("div", class_="collection-card")
        result = extract_product_data(card)
        assert result["Price"] == "Price Unavailable"

    def test_extract_product_no_title(self):
        soup = BeautifulSoup(SAMPLE_CARD_NO_TITLE, "html.parser")
        card = soup.find("div", class_="collection-card")
        result = extract_product_data(card)
        assert result["Title"] == "Unknown"

    def test_extract_product_returns_dict(self):
        soup = BeautifulSoup(SAMPLE_PRODUCT_CARD, "html.parser")
        card = soup.find("div", class_="collection-card")
        result = extract_product_data(card)

        assert isinstance(result, dict)
        expected_keys = {"Title", "Price", "Rating", "Colors", "Size", "Gender"}
        assert set(result.keys()) == expected_keys

    def test_extract_product_error_handling(self):
        """Test that extract_product_data returns None on unexpected input."""
        result = extract_product_data(None)
        assert result is None


# ── Tests for scrape_page ───────────────────────────────────

class TestScrapePage:
    def test_scrape_page_returns_list(self):
        result = scrape_page(SAMPLE_PAGE_HTML)
        assert isinstance(result, list)

    def test_scrape_page_correct_count(self):
        result = scrape_page(SAMPLE_PAGE_HTML)
        assert len(result) == 3

    def test_scrape_page_empty_html(self):
        result = scrape_page("<html><body><p>No products</p></body></html>")
        assert result == []

    def test_scrape_page_product_structure(self):
        result = scrape_page(SAMPLE_PAGE_HTML)
        for product in result:
            assert "Title" in product
            assert "Price" in product
            assert "Rating" in product

    def test_scrape_page_error_handling(self):
        """Test that scrape_page handles invalid input gracefully."""
        result = scrape_page(None)
        assert result == []


# ── Tests for scrape_all_pages ──────────────────────────────

class TestScrapeAllPages:
    @patch("utils.extract.time.sleep")
    @patch("utils.extract.fetch_page")
    def test_scrape_all_pages_success(self, mock_fetch, mock_sleep):
        mock_fetch.return_value = SAMPLE_PAGE_HTML
        result = scrape_all_pages(base_url="https://test.com", total_pages=2, delay=0)
        assert isinstance(result, list)
        assert len(result) == 6  # 3 products * 2 pages

    @patch("utils.extract.time.sleep")
    @patch("utils.extract.fetch_page")
    def test_scrape_all_pages_adds_timestamp(self, mock_fetch, mock_sleep):
        mock_fetch.return_value = SAMPLE_PAGE_HTML
        result = scrape_all_pages(base_url="https://test.com", total_pages=1, delay=0)
        for product in result:
            assert "Timestamp" in product
            assert product["Timestamp"] != ""

    @patch("utils.extract.time.sleep")
    @patch("utils.extract.fetch_page")
    def test_scrape_all_pages_page1_url(self, mock_fetch, mock_sleep):
        mock_fetch.return_value = SAMPLE_PAGE_HTML
        scrape_all_pages(base_url="https://test.com", total_pages=1, delay=0)
        mock_fetch.assert_called_with("https://test.com")

    @patch("utils.extract.time.sleep")
    @patch("utils.extract.fetch_page")
    def test_scrape_all_pages_page2_url(self, mock_fetch, mock_sleep):
        mock_fetch.return_value = SAMPLE_PAGE_HTML
        scrape_all_pages(base_url="https://test.com", total_pages=2, delay=0)
        calls = mock_fetch.call_args_list
        assert calls[1][0][0] == "https://test.com/page2"

    @patch("utils.extract.time.sleep")
    @patch("utils.extract.fetch_page")
    def test_scrape_all_pages_handles_failed_page(self, mock_fetch, mock_sleep):
        mock_fetch.side_effect = [SAMPLE_PAGE_HTML, None]
        result = scrape_all_pages(base_url="https://test.com", total_pages=2, delay=0)
        assert len(result) == 3  # Only page 1

    @patch("utils.extract.time.sleep")
    @patch("utils.extract.fetch_page")
    def test_scrape_all_pages_empty_result(self, mock_fetch, mock_sleep):
        mock_fetch.return_value = None
        result = scrape_all_pages(base_url="https://test.com", total_pages=2, delay=0)
        assert result == []

    @patch("utils.extract.time.sleep")
    @patch("utils.extract.fetch_page")
    def test_scrape_all_pages_delay_called(self, mock_fetch, mock_sleep):
        mock_fetch.return_value = SAMPLE_PAGE_HTML
        scrape_all_pages(base_url="https://test.com", total_pages=3, delay=2)
        assert mock_sleep.call_count == 2
