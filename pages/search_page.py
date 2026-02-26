"""
SearchPage - Page object for the Twitch mobile search page.

Handles search input, results display, and scrolling through
search results.
"""

from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.remote.webdriver import WebDriver

from pages.base_page import BasePage


class SearchPage(BasePage):
    """Page object for the Twitch mobile search / browse page."""

    # ── Locators ────────────────────────────────────────────────
    # The search trigger button/link on the Browse page (before the input is active)
    SEARCH_TRIGGER = (
        By.CSS_SELECTOR,
        "input[type='search'], "
        "input[aria-label*='Search'], "
        "input[placeholder*='Search'], "
        "a[href*='/search'], "
        "button[aria-label*='Search'], "
        "div[aria-label*='Search']",
    )
    # Search box (active text input)
    SEARCH_INPUT = (
        By.CSS_SELECTOR,
        "input[type='search'], "
        "input[aria-label*='Search'], "
        "input[placeholder*='Search'], "
        "input[type='text']",
    )
    # Browse page content (categories, directory)
    BROWSE_PAGE_CONTENT = (
        By.CSS_SELECTOR,
        "div[class*='directory'], "
        "div[class*='browse'], "
        "div[class*='Directory'], "
        "a[href*='/directory'], "
        "h2, h1",
    )
    SEARCH_RESULTS_CONTAINER = (By.CSS_SELECTOR, "[class*='search']")
    STREAMER_LINKS = (
        By.CSS_SELECTOR,
        "a[href*='/videos/'], a[href*='twitch.tv/'] div p, a[class*='ScHalo']",
    )
    # More specific selectors for search result items
    SEARCH_RESULT_ITEMS = (
        By.CSS_SELECTOR,
        "div[class*='SearchResults'] a, a[class*='search-result'], "
        "div[data-target*='search'] a, "
        "a[href*='/directory/'] , "
        "a[data-a-target*='card'], "
        "div[class*='tw-tower'] a, "
        "article a",
    )
    CHANNEL_CARDS = (
        By.CSS_SELECTOR,
        "a[data-a-target*='card'], "
        "div[class*='SearchResult'] a[href], "
        "a[class*='ScCoreLink']",
    )
    # Live result matching the search term on the search results page
    LIVE_RESULT = (
        By.CSS_SELECTOR,
        "#page-main-content-wrapper > div > div > section:nth-child(1) > "
        "div:nth-child(4) > button > div > div.Layout-sc-1xcs6mc-0.cOFToR > "
        "p.CoreText-sc-1txzju1-0.gZouTT",
    )

    def __init__(self, driver: WebDriver):
        super().__init__(driver)

    # ── Actions ─────────────────────────────────────────────────

    def click_search_box(self):
        """Navigate directly to the Twitch mobile search page."""
        self.driver.get("https://m.twitch.tv/search")
        self.wait_for_page_load()
        return self

    def enter_search_query(self, query: str):
        """Click the search box, type a search query and submit."""
        import time
        # First click the search trigger to activate the input
        self.click_search_box()
        # Now type into the active search input
        self.type_text(self.SEARCH_INPUT, query)
        # Press Enter to trigger search
        element = self.find_element(self.SEARCH_INPUT)
        element.send_keys(Keys.RETURN)
        # Wait for results to load
        self.wait_for_page_load()
        return self

    def scroll_results(self, times: int = 2):
        """Scroll down through search results."""
        self.scroll_down_multiple(times=times, pixels=600)
        return self

    def get_search_results(self) -> list:
        """Get all visible search result elements."""
        try:
            return self.find_elements(self.CHANNEL_CARDS)
        except Exception:
            return self.find_elements(self.SEARCH_RESULT_ITEMS)

    def select_streamer(self, index: int = 0):
        """
        Select a live streamer from search results.

        Finds elements matching the search term text (e.g. 'StarCraft II'),
        scrolls to the one at the given index, and clicks it.

        Args:
            index: Zero-based index of the streamer to select.
                   Defaults to the first one found.
        """
        import time
        import logging

        logger = logging.getLogger(__name__)

        results = self.find_elements(self.LIVE_RESULT)
        logger.info(f"Found {len(results)} live results")

        if not results:
            raise ValueError("No live results found on the search results page")

        # Pick the streamer at the given index (clamp to valid range)
        target_index = min(index, len(results) - 1)
        streamer = results[target_index]

        # Scroll to the element first to ensure visibility
        self.driver.execute_script(
            "arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});",
            streamer,
        )
        time.sleep(0.5)

        # Click the streamer
        logger.info(f"Clicking streamer at index {target_index}: '{streamer.text}'")
        try:
            streamer.click()
        except Exception:
            self.driver.execute_script("arguments[0].click();", streamer)

        # Wait for streamer page to load
        self.wait_for_page_load()
        return self

    def is_loaded(self) -> bool:
        """Verify the browse/search page has loaded."""
        # The Browse page may show categories or a search trigger;
        # check for either the search trigger or browse content
        return (
            self.is_element_visible(self.SEARCH_TRIGGER, timeout=10)
            or self.is_element_visible(self.BROWSE_PAGE_CONTENT, timeout=5)
        )
