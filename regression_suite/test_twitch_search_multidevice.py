"""
Test: Twitch Mobile - Search and View Streamer (Multi-Device)

Runs the identical E2E flow on every device listed in DEVICES.
Each device becomes a separate test case in the report.

Run sequentially:
    python -m pytest regrssion_suite/test_twitch_search_multidevice.py -v

Run in parallel (one worker per device — fastest):
    python -m pytest regrssion_suite/test_twitch_search_multidevice.py -n 3 -v
"""

import logging
import os

import pytest

from pages.search_page import SearchPage
from pages.streamer_page import StreamerPage

logger = logging.getLogger(__name__)


class TestTwitchSearchMultiDevice:
    """
    Same StarCraft II search flow executed across multiple mobile devices.

    To add or remove a device, edit the DEVICES list — no other changes needed.
    """

    # ── Test inputs ────────────────────────────────────────────────────────────
    # Devices to test against. Each entry runs as an independent test case.
    DEVICES = [
        "iPhone 12 Pro",
        "Pixel 7",
        "Galaxy Z Fold 5",
    ]

    SEARCH_TERM      = "StarCraft II"
    SCROLL_COUNT     = 2
    STREAMER_INDEX   = 0
    SCREENSHOT_LABEL = "starcraft_ii"

    # ── Tests ──────────────────────────────────────────────────────────────────

    @pytest.mark.parametrize("device_home_page", DEVICES, indirect=True)
    def test_search_and_view_streamer(self, device_home_page):
        """
        End-to-end test: search for StarCraft II and view a streamer.

        Parametrized over DEVICES — each device appears as a separate test
        entry in the HTML report, e.g.:
            test_search_and_view_streamer[iPhone 12 Pro]
            test_search_and_view_streamer[Pixel 7]
            test_search_and_view_streamer[Galaxy Z Fold 5]

        Steps:
            1. Navigate to Twitch mobile + reject cookie banner  (fixture)
            2. Click Browse in the bottom navigation bar
            3. Enter search term in the search field
            4. Scroll down to load more results
            5. Select a live streamer
            6. Wait for the streamer page to fully load
            7. Take a screenshot
        """
        home = device_home_page

        # ── Step 1: Home page ready (handled by fixture) ───────────────────────
        logger.info("Step 1: Home page loaded and cookie banner rejected")

        # ── Step 2: Click Browse ───────────────────────────────────────────────
        logger.info("Step 2: Clicking Browse in bottom navigation")
        home.click_browse()

        # ── Step 3: Search ─────────────────────────────────────────────────────
        logger.info(f"Step 3: Searching for '{self.SEARCH_TERM}'")
        search = SearchPage(home.driver)
        search.enter_search_query(self.SEARCH_TERM)

        # ── Step 4: Scroll to load more results ────────────────────────────────
        logger.info(f"Step 4: Scrolling down {self.SCROLL_COUNT} times")
        search.scroll_results(times=self.SCROLL_COUNT)

        # ── Step 5: Select a live streamer ─────────────────────────────────────
        logger.info(f"Step 5: Selecting streamer at index {self.STREAMER_INDEX}")
        search.select_streamer(index=self.STREAMER_INDEX)

        # ── Step 6: Wait for page to fully load ────────────────────────────────
        logger.info("Step 6: Waiting for streamer page to fully load")
        streamer = StreamerPage(home.driver)
        streamer.wait_for_page_fully_loaded()

        # ── Step 7: Take screenshot ────────────────────────────────────────────
        screenshot_path = streamer.take_streamer_screenshot(
            streamer_name=self.SCREENSHOT_LABEL
        )
        assert os.path.exists(screenshot_path), (
            f"Screenshot was not saved: {screenshot_path}"
        )
        logger.info(f"Screenshot saved at: {screenshot_path}")
