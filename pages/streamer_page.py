"""
StreamerPage - Page object for an individual streamer's page on Twitch mobile.

Handles the streamer's channel page, including modal/popup dismissal
(e.g., mature content warnings, subscription prompts) and page load
verification.
"""

import logging
import time

from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from config.settings import BrowserConfig
from pages.base_page import BasePage

logger = logging.getLogger(__name__)


class StreamerPage(BasePage):
    """Page object for a Twitch streamer's channel page."""

    # ── Locators ────────────────────────────────────────────────

    # Content / Mature warning modals
    MATURE_CONTENT_ACCEPT = (
        By.CSS_SELECTOR,
        "button[data-a-target='content-classification-gate-overlay-start-watching-button'], "
        "button[data-a-target='player-overlay-mature-accept'], "
        "button[class*='ScCoreButton'][class*='primary']",
    )
    GENERIC_MODAL_CLOSE = (
        By.CSS_SELECTOR,
        "button[aria-label='Close'], "
        "button[data-a-target='modal-close-button'], "
        "button[aria-label='Close modal'], "
        "button[class*='close'], "
        "button[aria-label='Dismiss']",
    )
    # Subscription / login prompts
    DISMISS_SUB_PROMPT = (
        By.CSS_SELECTOR,
        "button[data-a-target='modal-close-button'], "
        "button[aria-label='Close']",
    )
    # Video player element (indicates stream loaded)
    VIDEO_PLAYER = (
        By.CSS_SELECTOR,
        "video, div[data-a-target='video-player'], "
        "div[class*='video-player'], "
        "div[data-a-target='player-overlay-click-handler']",
    )
    # Channel info elements
    CHANNEL_HEADER = (
        By.CSS_SELECTOR,
        "h1, h2, [data-a-target='stream-title'], "
        "p[data-a-target='stream-title'], "
        "span[class*='CoreText']",
    )
    # Offline channel indicator
    OFFLINE_INDICATOR = (
        By.CSS_SELECTOR,
        "div[data-a-target='home-offline-carousel'], "
        "p[class*='offline'], "
        "div[class*='channel-status']",
    )

    def __init__(self, driver: WebDriver):
        super().__init__(driver)

    # ── Actions ─────────────────────────────────────────────────

    def handle_popups_and_modals(self):
        """
        Handle any popup/modal that may appear before the stream loads.

        Twitch may show:
        - Mature content warnings
        - Login prompts
        - Subscription modals
        - Cookie consent banners

        This method attempts to dismiss each type silently.
        """
        # Handle mature content gate
        self.dismiss_modal_if_present(self.MATURE_CONTENT_ACCEPT, timeout=3)
        # Handle generic close modals
        self.dismiss_modal_if_present(self.GENERIC_MODAL_CLOSE, timeout=2)
        # Handle subscription prompts
        self.dismiss_modal_if_present(self.DISMISS_SUB_PROMPT, timeout=2)
        return self

    def wait_for_page_fully_loaded(self, timeout: int = None):
        """
        Wait until the streamer page is fully loaded, including the live video.

        On slow networks the video element may take a long time to buffer.
        This method:
        1. Waits for document readyState === 'complete'.
        2. Dismisses any modals / mature-content gates.
        3. Waits for the <video> element to appear in the DOM.
        4. Polls until the video has buffered enough to start playing
           (readyState >= 3  ==  HAVE_FUTURE_DATA), or until 
           the generous timeout expires.
        5. Adds a short settle period after the video is ready.
        """
        load_timeout = timeout or BrowserConfig.STREAMER_LOAD_TIMEOUT
        logger.info(f"Waiting up to {load_timeout}s for streamer page to fully load")

        # 1. DOM ready
        self.wait_for_page_load(timeout=load_timeout)

        # 2. Dismiss popups that could block the player
        self.handle_popups_and_modals()

        # 3. Wait for a <video> element to appear
        try:
            WebDriverWait(self.driver, load_timeout).until(
                EC.presence_of_element_located((By.TAG_NAME, "video"))
            )
            logger.info("<video> element found")
        except Exception:
            logger.warning("No <video> element found - streamer may be offline")
            # Still take the screenshot of whatever loaded
            time.sleep(1)
            return self

        # 4. Poll until the video has buffered enough to play
        deadline = time.time() + load_timeout
        while time.time() < deadline:
            try:
                ready_state = self.driver.execute_script(
                    "var v = document.querySelector('video');"
                    "return v ? v.readyState : 0;"
                )
                # readyState: 0=HAVE_NOTHING  1=HAVE_METADATA  2=HAVE_CURRENT_DATA
                #             3=HAVE_FUTURE_DATA  4=HAVE_ENOUGH_DATA
                if ready_state is not None and ready_state >= 3:
                    logger.info(f"Video ready (readyState={ready_state})")
                    break
                logger.debug(f"Video buffering (readyState={ready_state}), waiting...")
            except Exception:
                pass
            time.sleep(0.5)
        else:
            logger.warning("Video did not fully buffer within timeout - proceeding anyway")

        # 5. Brief settle so the screenshot isn't a black frame
        time.sleep(2)
        logger.info("Streamer page fully loaded")
        return self

    def take_streamer_screenshot(self, streamer_name: str = None) -> str:
        """
        Take a screenshot of the streamer's page.

        Args:
            streamer_name: Optional streamer name for the filename.

        Returns:
            File path of the saved screenshot.
        """
        name = f"streamer_{streamer_name}" if streamer_name else "streamer_page"
        return self.take_screenshot(name=name)

    def is_stream_live(self) -> bool:
        """Check if the streamer is currently live."""
        return self.is_element_visible(self.VIDEO_PLAYER, timeout=5)

    def get_channel_title(self) -> str:
        """Get the channel/stream title if available."""
        try:
            return self.get_text(self.CHANNEL_HEADER)
        except Exception:
            return ""
