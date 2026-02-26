"""
HomePage - Page object for the Twitch mobile home page.

Represents the landing page at m.twitch.tv and provides
methods to interact with the search functionality.
"""

import logging

from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver

from pages.base_page import BasePage
from config.settings import AppConfig

logger = logging.getLogger(__name__)


class HomePage(BasePage):
    """Page object for the Twitch mobile home page."""

    # ── Locators ────────────────────────────────────────────────
    # Bottom navigation bar on Twitch mobile (Home, Browse, Activity, Profile)
    BOTTOM_NAV = (
        By.CSS_SELECTOR,
        "nav, div[class*='bottom-nav'], div[class*='BottomNav'], "
        "div[data-a-target='bottom-nav']",
    )
    BROWSE_NAV_LINK = (
        By.XPATH,
        "//div[contains(text(),'Browse')]",
    )
    # Cookie / Advertising Choices reject button
    COOKIE_REJECT_BTN = (
        By.XPATH,
        "//div[contains(text(),'Reject')]",
    )
    # "Keep using web" app-upsell banner (appears before the cookie popup)
    KEEP_USING_WEB_BTN = (
        By.XPATH,
        "//p[contains(text(),'Keep using web')]",
    )

    def __init__(self, driver: WebDriver):
        super().__init__(driver)
        self.url = AppConfig.BASE_URL

    # ── Actions ─────────────────────────────────────────────────

    def navigate(self):
        """Open the Twitch mobile home page."""
        self.open(self.url)
        self.wait_for_page_load()
        self._handle_app_prompt()   # dismiss "Keep using web" banner first
        self._handle_cookies()       # then reject the cookie/advertising banner
        return self

    def _handle_app_prompt(self):
        """Dismiss the 'Keep using web' app-upsell banner if it appears.

        This popup can appear immediately after page load, before the
        cookie consent banner. Silently continues if not present.
        """
        self.dismiss_modal_if_present(self.KEEP_USING_WEB_BTN, timeout=3)
        logger.info("'Keep using web' prompt handled")
        self.wait_for_element_to_disappear(self.KEEP_USING_WEB_BTN, timeout=2)

    def _handle_cookies(self):
        """Reject the 'Cookies and Advertising Choices' banner.

        Waits for the banner to render, then clicks the reject button.
        Silently continues if no banner appears.
        """
        # No hard sleep — dismiss_modal_if_present already waits for the
        # element to become clickable within the given timeout.
        self.dismiss_modal_if_present(self.COOKIE_REJECT_BTN, timeout=3)
        logger.info("Cookie / Advertising Choices banner rejected")

        self.wait_for_element_to_disappear(self.COOKIE_REJECT_BTN, timeout=2)


    def click_browse(self):
        """Click the Browse link in the bottom navigation bar."""
        self.click(self.BROWSE_NAV_LINK)
        self.wait_for_page_load()
        return self

    def is_loaded(self) -> bool:
        """Verify the home page has loaded.

        Checks the URL first (fast, network-independent), then falls back
        to checking the bottom nav element with a generous timeout.
        """
        import time
        # Primary: URL-based check — if we're on m.twitch.tv the page loaded
        current_url = self.driver.current_url
        if "twitch.tv" in current_url:
            return True
        # Fallback: wait up to 8s for the bottom nav to appear
        return self.is_element_visible(self.BROWSE_NAV_LINK, timeout=8)
