"""
Configuration settings for the Selenium test framework.
Centralizes all configurable parameters for easy maintenance and scalability.
"""

import os


class BrowserConfig:
    """Browser and device emulation settings."""

    # Default device used by all tests that do not declare their own DEVICE_NAME.
    # Override per-test by adding DEVICE_NAME = "..." to the test class.
    # Common choices: "iPhone 12 Pro", "Samsung Galaxy S20 Ultra", "Pixel 7"
    DEVICE_NAME = "Samsung Galaxy S20 Ultra"

    # Browser options
    HEADLESS = os.getenv("HEADLESS", "false").lower() == "true"

    # Implicit/Explicit wait timeouts (seconds)
    IMPLICIT_WAIT = 3
    EXPLICIT_WAIT = 5
    PAGE_LOAD_TIMEOUT = 15
    SCRIPT_TIMEOUT = 10
    STREAMER_LOAD_TIMEOUT = 8  # Extra time for the live stream to buffer


class AppConfig:
    """Application-specific settings."""

    BASE_URL = "https://m.twitch.tv/"
    #SEARCH_TERM = "StarCraft II"
    #SCROLL_COUNT = 2


class PathConfig:
    """File system paths."""

    ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    SCREENSHOTS_DIR = os.path.join(ROOT_DIR, "screenshots")
    REPORTS_DIR = os.path.join(ROOT_DIR, "reports")

    @classmethod
    def ensure_dirs(cls):
        """Create output directories if they don't exist."""
        os.makedirs(cls.SCREENSHOTS_DIR, exist_ok=True)
        os.makedirs(cls.REPORTS_DIR, exist_ok=True)
