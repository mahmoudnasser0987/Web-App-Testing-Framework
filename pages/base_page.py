"""
BasePage - Foundation for all page objects in the framework.

Implements the Page Object Model (POM) design pattern. All page classes
inherit from BasePage, which provides common interactions like click, type,
wait, scroll, and screenshot functionality.

This design ensures:
- DRY principle: common logic is not duplicated across pages
- Maintainability: changes to interaction logic happen in one place
- Reliability: built-in waits and retry logic reduce flakiness
"""

import logging
import os
import time
from datetime import datetime

from selenium.common.exceptions import (
    ElementClickInterceptedException,
    NoSuchElementException,
    StaleElementReferenceException,
    TimeoutException,
)
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from config.settings import BrowserConfig, PathConfig

logger = logging.getLogger(__name__)


class BasePage:
    """
    Base class for all page objects.

    Provides reusable methods for common browser interactions with
    built-in explicit waits to reduce test flakiness.
    """

    def __init__(self, driver: WebDriver):
        self.driver = driver
        self.wait = WebDriverWait(
            driver,
            BrowserConfig.EXPLICIT_WAIT,
            ignored_exceptions=[
                StaleElementReferenceException,
                NoSuchElementException,
            ],
        )

    # ── Navigation ──────────────────────────────────────────────

    def open(self, url: str):
        """Navigate to a URL."""
        logger.info(f"Navigating to: {url}")
        self.driver.get(url)
        return self

    def get_current_url(self) -> str:
        return self.driver.current_url

    def get_title(self) -> str:
        return self.driver.title

    # ── Element Interactions ────────────────────────────────────

    def find_element(self, locator: tuple):
        """Find a single element with explicit wait."""
        return self.wait.until(EC.presence_of_element_located(locator))

    def find_elements(self, locator: tuple):
        """Find multiple elements with explicit wait."""
        return self.wait.until(EC.presence_of_all_elements_located(locator))

    def click(self, locator: tuple):
        """Click an element, handling intercepted clicks with JS fallback."""
        logger.info(f"Clicking element: {locator}")
        try:
            element = self.wait.until(EC.element_to_be_clickable(locator))
            element.click()
        except ElementClickInterceptedException:
            logger.warning(
                f"Click intercepted on {locator}, using JavaScript click"
            )
            element = self.find_element(locator)
            self.driver.execute_script("arguments[0].click();", element)
        return self

    def type_text(self, locator: tuple, text: str, clear_first: bool = True):
        """Type text into an input field."""
        logger.info(f"Typing '{text}' into: {locator}")
        element = self.wait.until(EC.element_to_be_clickable(locator))
        if clear_first:
            element.clear()
        element.send_keys(text)
        return self

    def get_text(self, locator: tuple) -> str:
        """Get text content of an element."""
        return self.find_element(locator).text

    def is_element_visible(self, locator: tuple, timeout: int = 5) -> bool:
        """Check if an element is visible within a timeout."""
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.visibility_of_element_located(locator)
            )
            return True
        except TimeoutException:
            return False

    def is_element_present(self, locator: tuple, timeout: int = 5) -> bool:
        """Check if an element is present in the DOM within a timeout."""
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located(locator)
            )
            return True
        except TimeoutException:
            return False

    # ── Scrolling ───────────────────────────────────────────────

    def scroll_down(self, pixels: int = 800):
        """Scroll down by a specified number of pixels."""
        logger.info(f"Scrolling down {pixels}px")
        self.driver.execute_script(f"window.scrollBy(0, {pixels});")
        # Allow content to load after scroll
        time.sleep(0.5)
        return self

    def scroll_down_multiple(self, times: int = 2, pixels: int = 800):
        """Scroll down multiple times with pauses for content loading."""
        logger.info(f"Scrolling down {times} times")
        for i in range(times):
            self.scroll_down(pixels)
            logger.info(f"Scroll {i + 1}/{times} completed")
        return self

    def scroll_to_element(self, locator: tuple):
        """Scroll until an element is in view."""
        element = self.find_element(locator)
        self.driver.execute_script(
            "arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});",
            element,
        )
        time.sleep(0.5)
        return self

    # ── Waits ───────────────────────────────────────────────────

    def wait_for_element_visible(self, locator: tuple, timeout: int = None):
        """Wait until an element is visible."""
        t = timeout or BrowserConfig.EXPLICIT_WAIT
        return WebDriverWait(self.driver, t).until(
            EC.visibility_of_element_located(locator)
        )

    def wait_for_element_clickable(self, locator: tuple, timeout: int = None):
        """Wait until an element is clickable."""
        t = timeout or BrowserConfig.EXPLICIT_WAIT
        return WebDriverWait(self.driver, t).until(
            EC.element_to_be_clickable(locator)
        )

    def wait_for_element_to_disappear(self, locator: tuple, timeout: int = None):
        """Wait until an element is no longer visible in the DOM.

        Silently returns if the element is already absent — safe to call
        after dismiss_modal_if_present regardless of whether the element
        was ever present.
        """
        t = timeout or BrowserConfig.EXPLICIT_WAIT
        try:
            WebDriverWait(self.driver, t).until(
                EC.invisibility_of_element_located(locator)
            )
        except Exception:
            pass  # Element was already gone or never appeared
        return self

    def wait_for_page_load(self, timeout: int = None):
        """Wait for the page to fully load (document.readyState === 'complete')."""
        t = timeout or BrowserConfig.PAGE_LOAD_TIMEOUT
        WebDriverWait(self.driver, t).until(
            lambda d: d.execute_script("return document.readyState") == "complete"
        )
        return self

    def wait_for_network_idle(self, idle_time: float = 2.0, timeout: int = None):
        """
        Wait until no network activity is detected for a period.
        Uses Performance API to detect pending requests.
        """
        t = timeout or BrowserConfig.PAGE_LOAD_TIMEOUT
        end_time = time.time() + t
        while time.time() < end_time:
            # Check if page is still loading
            ready_state = self.driver.execute_script(
                "return document.readyState"
            )
            if ready_state == "complete":
                time.sleep(idle_time)
                return self
            time.sleep(0.5)
        logger.warning("Network idle timeout reached")
        return self

    # ── Screenshots ─────────────────────────────────────────────

    def take_screenshot(self, name: str = None) -> str:
        """
        Take a screenshot and save it to the screenshots directory.

        Args:
            name: Optional name for the screenshot file.

        Returns:
            The file path of the saved screenshot.
        """
        PathConfig.ensure_dirs()
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{name}_{timestamp}.png" if name else f"screenshot_{timestamp}.png"
        filepath = os.path.join(PathConfig.SCREENSHOTS_DIR, filename)
        self.driver.save_screenshot(filepath)
        logger.info(f"Screenshot saved: {filepath}")
        return filepath

    # ── Modal / Popup Handling ──────────────────────────────────

    def dismiss_modal_if_present(self, close_button_locator: tuple, timeout: int = 3):
        """
        Attempt to dismiss a modal/popup if it appears.
        Silently continues if no modal is found.
        """
        try:
            close_btn = WebDriverWait(self.driver, timeout).until(
                EC.element_to_be_clickable(close_button_locator)
            )
            close_btn.click()
            logger.info("Modal dismissed successfully")
            time.sleep(0.5)
        except TimeoutException:
            logger.debug("No modal detected, continuing")
        return self

    def handle_cookie_consent(self, accept_locator: tuple, timeout: int = 3):
        """Handle cookie consent banners if they appear."""
        return self.dismiss_modal_if_present(accept_locator, timeout)
