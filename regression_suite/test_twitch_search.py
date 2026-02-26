"""
Test: Twitch Mobile - Search and View Streamer

Test Case:
    1. Go to Twitch mobile (https://m.twitch.tv/)
    2. Click Browse in the bottom navigation (Home, Browse, Activity, Profile)
    3. Click on the search box and input "StarCraft II"
    4. Scroll down 2 times
    5. Select one streamer
    6. On the streamer page, wait until all is loaded and take a screenshot

This test uses the Page Object Model pattern, with each page
encapsulating its own locators and interactions.
"""

import logging
import os

import pytest

from pages.search_page import SearchPage
from pages.streamer_page import StreamerPage

logger = logging.getLogger(__name__)


class TestTwitchSearchStreamer:
    """Test suite for Twitch mobile search and streamer viewing."""

    # ── Test inputs ────────────────────────────────────────────────────────────
    # All data that drives this test is defined here.
    # Change these values to run the same flow against a different game/streamer.
    DEVICE_NAME      = "Samsung Galaxy S20 Ultra"       # overrides BrowserConfig.DEVICE_NAME
    SEARCH_TERM      = "StarCraft II"
    SCROLL_COUNT     = 2               # how many times to scroll before picking a streamer
    STREAMER_INDEX   = 0               # which result to click (0 = first in list)
    SCREENSHOT_LABEL = "starcraft_ii"  # prefix used in the saved filename

    def test_search_and_view_streamer(self, home_page):
        """
        End-to-end test: search for StarCraft II and view a streamer.

        Steps:
            1. Navigate to Twitch mobile home page + reject cookie banner
               (handled automatically by the home_page fixture)
            2. Click Browse in the bottom navigation bar
            3. Enter 'StarCraft II' in the search field
            4. Scroll down 2 times to load more results
            5. Select the first available streamer
            6. Wait for the streamer page to fully load
            7. Take a screenshot of the streamer page

        Validations:
            - Home page loads successfully
            - Browse / search page is accessible
            - Search results are returned
            - Streamer page loads completely
            - Screenshot is saved to disk
        """
        # ── Step 1: Home page + cookie rejection (done by fixture) ─────────────
        logger.info("Step 1: Home page loaded and cookie banner rejected")
        home = home_page

        # ── Step 2: Click Browse in the bottom navigation ──────────────────────
        logger.info("Step 2: Clicking Browse in bottom navigation")
        home.click_browse()

        # ── Step 3: Search ─────────────────────────────────────────────────────
        logger.info(f"Step 3: Searching for '{self.SEARCH_TERM}'")
        search = SearchPage(home_page.driver)
        search.enter_search_query(self.SEARCH_TERM)

        # ── Step 4: Scroll to load more results ────────────────────────────────
        logger.info(f"Step 4: Scrolling down {self.SCROLL_COUNT} times")
        search.scroll_results(times=self.SCROLL_COUNT)

        # ── Step 5: Select a live streamer ─────────────────────────────────────
        logger.info(f"Step 5: Selecting streamer at index {self.STREAMER_INDEX}")
        search.select_streamer(index=self.STREAMER_INDEX)

        # ── Step 6: Wait for page to fully load ────────────────────────────────
        logger.info("Step 6: Waiting for streamer page to fully load")
        streamer = StreamerPage(home_page.driver)
        streamer.wait_for_page_fully_loaded()

        # ── Step 7: Take screenshot ────────────────────────────────────────────
        screenshot_path = streamer.take_streamer_screenshot(
            streamer_name=self.SCREENSHOT_LABEL
        )
        assert os.path.exists(screenshot_path), (
            f"Screenshot was not saved: {screenshot_path}"
        )
        logger.info(f"Screenshot saved at: {screenshot_path}")
