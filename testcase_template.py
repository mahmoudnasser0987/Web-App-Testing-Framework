"""
Test Case: <short description of what this test validates>
    1. Describe step 1 here
    2. Describe step 2 here
    ...

See HOW_TO_ADD_A_NEW_TEST.md for full instructions.
"""

# ── Imports ────────────────────────────────────────────────────────────────────
import logging
import os

import pytest

# Add the page objects you need for this test
from pages.search_page import SearchPage
from pages.streamer_page import StreamerPage

logger = logging.getLogger(__name__)


# ──────────────────────────────────────────────────────────────────────────────
# Test Class
# Rename: TestTemplate → Test<YourFeatureName>
# ──────────────────────────────────────────────────────────────────────────────
class TestTemplate:
    """
    Test suite for: <describe what this test class covers>

    Rename this class to match the feature being tested.
    """

    # ── Test inputs ────────────────────────────────────────────────────────────
    # Define ALL data that drives this test here.
    # Never import AppConfig or any shared config for test-specific values.
    # Page objects and BrowserConfig are used only as functional helpers.
    DEVICE_NAME      = "Pixel 7"              # overrides default in settings.py; remove to use default
    SEARCH_TERM      = "<what to search for>"  # e.g. "StarCraft II"
    SCROLL_COUNT     = 2                       # how many times to scroll
    STREAMER_INDEX   = 0                       # which result to click
    SCREENSHOT_LABEL = "<label>"              # prefix for the saved filename

    # --------------------------------------------------------------------------
    # @pytest.mark.smoke          ← uncomment to tag as a smoke test
    # @pytest.mark.regression     ← uncomment to tag as a regression test
    # @pytest.mark.ui             ← uncomment to tag as a UI test
    # --------------------------------------------------------------------------
    def test_template(self, home_page):
        """
        <One-line summary of what this test validates>

        Steps:
            1. <Describe step 1>
            2. <Describe step 2>
            3. <Describe step 3>
            ...

        Validations:
            - <What you assert at step 1>
            - <What you assert at step 2>
        """

        # ── Step 1: Home page is already loaded + cookies rejected ─────────────
        # The `home_page` fixture handles this automatically.
        # home_page.driver  → the raw Selenium WebDriver if needed
        logger.info("Step 1: Home page loaded and cookie banner rejected")
        home = home_page

        # ── Step 2: <Your action here> ─────────────────────────────────────────
        # Example: click Browse
        logger.info("Step 2: <describe what you are doing>")
        # home.click_browse()

        # ── Step 3: <Your action here> ─────────────────────────────────────────
        # Example: search for a term — use self.SEARCH_TERM, not a hard-coded string
        logger.info("Step 3: <describe what you are doing>")
        # search = SearchPage(home_page.driver)
        # search.enter_search_query(self.SEARCH_TERM)
        # search.scroll_results(times=self.SCROLL_COUNT)
        # search.select_streamer(index=self.STREAMER_INDEX)

        # ── Step 4: <Your assertion here> ─────────────────────────────────────
        # Always assert something meaningful.
        # Example: assert the URL changed to the expected page
        logger.info("Step 4: <describe your assertion>")
        # assert "expected_value" in home_page.driver.current_url, \
        #     "URL did not change as expected"

        # ── Step 5: Take a screenshot (optional but recommended) ───────────────
        # screenshot_path = home_page.driver.save_screenshot(
        #     f"screenshots/my_test_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        # )

        # ── ADD MORE STEPS AS NEEDED ───────────────────────────────────────────
        pass  # Remove this line once you add real steps


# ==============================================================================
#   QUICK REFERENCE — Common Actions
# ==============================================================================
#
#  NAVIGATION
#  ──────────
#  home.click_browse()                         # click Browse in bottom nav
#  home_page.driver.get("https://m.twitch.tv/some-page")  # navigate to any URL
#  current_url = home_page.driver.current_url  # get current URL
#
#  SEARCH
#  ──────
#  search = SearchPage(home_page.driver)
#  search.enter_search_query("Game Name")      # type + submit search
#  search.scroll_results(times=2)             # scroll down N times
#  search.select_streamer(index=0)            # click the first result
#
#  STREAMER PAGE
#  ─────────────
#  streamer = StreamerPage(home_page.driver)
#  streamer.wait_for_page_fully_loaded()       # waits for video to buffer
#  streamer.handle_popups_and_modals()         # dismiss mature/sub prompts
#  path = streamer.take_streamer_screenshot(streamer_name="my_streamer")
#
#  ASSERTIONS
#  ──────────
#  assert condition, "Failure message shown in report"
#  assert "word" in some_text, f"Expected 'word' in: {some_text}"
#  assert element.is_displayed(), "Element should be visible"
#  assert os.path.exists(screenshot_path), "Screenshot was not saved"
#
#  SCREENSHOTS (manual)
#  ─────────────────────
#  from datetime import datetime
#  ts = datetime.now().strftime("%Y%m%d_%H%M%S")
#  home_page.driver.save_screenshot(f"screenshots/my_step_{ts}.png")
#
# ==============================================================================
