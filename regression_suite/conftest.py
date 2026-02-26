"""
Pytest fixtures for the Selenium test framework.

Provides shared setup/teardown logic for all tests:
- WebDriver lifecycle management
- Page object instantiation
- Logging configuration
- Automatic screenshot on failure
"""

import logging
import os
from datetime import datetime

import pytest

from config.settings import AppConfig, PathConfig
from pages.home_page import HomePage
from pages.search_page import SearchPage
from pages.streamer_page import StreamerPage
from utils.driver_factory import DriverFactory
from utils.logger import setup_logging

logger = logging.getLogger(__name__)


# ── Log file — runs before any fixture or test ──────────────────


def pytest_configure(config):
    """
    Point pytest's built-in log-file writer at a timestamped file.

    Runs before fixtures and before log_cli initialises, so the file
    handler is always in place and the log is never empty.
    """
    PathConfig.ensure_dirs()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_path = os.path.join(PathConfig.REPORTS_DIR, f"test_run_{timestamp}.log")

    config.option.log_file             = log_path
    config.option.log_file_level       = "DEBUG"
    config.option.log_file_format      = (
        "%(asctime)s | %(levelname)-8s | %(name)s:%(lineno)d | %(message)s"
    )
    config.option.log_file_date_format = "%Y-%m-%d %H:%M:%S"


# ── Session-scoped fixtures ─────────────────────────────────────


@pytest.fixture(scope="session", autouse=True)
def configure_logging():
    """Console handler only — pytest owns the file output via pytest_configure."""
    setup_logging()


# ── Function-scoped fixtures ────────────────────────────────────


@pytest.fixture
def driver(request):
    """
    Provide a fresh WebDriver instance for each test.

    Handles:
    - Driver creation via DriverFactory
    - Automatic cleanup after test completes
    - Screenshot capture on test failure

    Device resolution order:
    1. ``DEVICE_NAME`` class constant on the test class (per-test override)
    2. ``BrowserConfig.DEVICE_NAME`` in config/settings.py  (framework default)
    """
    # Allow each test class to declare its own DEVICE_NAME
    device_name = getattr(request.cls, "DEVICE_NAME", None)
    _driver = DriverFactory.create_driver("chrome", device_name=device_name)
    logger.info(f"WebDriver session started (device: {device_name or 'default'})")

    yield _driver

    # Teardown: capture screenshot on failure
    if hasattr(request.node, "rep_call") and request.node.rep_call.failed:
        test_name = request.node.name
        try:
            from config.settings import PathConfig
            import os
            from datetime import datetime

            PathConfig.ensure_dirs()
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            path = os.path.join(
                PathConfig.SCREENSHOTS_DIR,
                f"FAILURE_{test_name}_{timestamp}.png",
            )
            _driver.save_screenshot(path)
            logger.error(f"Test failed. Screenshot saved: {path}")
        except Exception as e:
            logger.error(f"Could not capture failure screenshot: {e}")

    _driver.quit()
    logger.info("WebDriver session closed")


@pytest.fixture
def home_page(driver):
    """
    Navigate to https://m.twitch.tv/ and reject the cookie banner.

    This is the guaranteed first step before every test.  Any test
    that depends on this fixture receives a fully loaded, cookie-free
    Twitch mobile home page.
    """
    logger.info(f"Navigating to {AppConfig.BASE_URL} and rejecting cookie banner")
    page = HomePage(driver)
    page.navigate()          # opens URL, waits for load, rejects cookies
    assert page.is_loaded(), "Twitch mobile home page did not load"
    logger.info("Cookie banner handled - home page ready")
    return page


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """
    Hook to capture test result status on the test item node.
    Used by the driver fixture to detect failures for screenshots.
    """
    import pluggy

    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)


# ── Page Object fixtures ────────────────────────────────────────


@pytest.fixture
def search_page(driver) -> SearchPage:
    """Provide a SearchPage instance."""
    return SearchPage(driver)


@pytest.fixture
def streamer_page(driver) -> StreamerPage:
    """Provide a StreamerPage instance."""
    return StreamerPage(driver)


# ── Multi-device fixture ────────────────────────────────────────


@pytest.fixture
def device_home_page(request):
    """
    Parametrized home-page fixture for multi-device tests.

    Each test that uses this fixture with indirect=True receives its own
    Chrome driver emulating the device name passed as the parameter value.

    Usage in a test:
        @pytest.mark.parametrize("device_home_page", ["iPhone 12 Pro", "Pixel 7"],
                                 indirect=True)
        def test_something(self, device_home_page): ...

    Run in parallel with:  pytest -n auto
    """
    device_name = request.param
    _driver = DriverFactory.create_driver("chrome", device_name=device_name)
    logger.info(f"[multi-device] WebDriver started (device: {device_name})")

    page = HomePage(_driver)
    page.navigate()
    assert page.is_loaded(), f"Twitch mobile home page did not load on {device_name}"
    logger.info(f"[multi-device] Home page ready on {device_name}")

    yield page

    # Teardown
    if hasattr(request.node, "rep_call") and request.node.rep_call.failed:
        try:
            from config.settings import PathConfig
            import os
            from datetime import datetime

            PathConfig.ensure_dirs()
            safe_device = device_name.replace(" ", "_")
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            path = os.path.join(
                PathConfig.SCREENSHOTS_DIR,
                f"FAILURE_{request.node.name}_{safe_device}_{timestamp}.png",
            )
            _driver.save_screenshot(path)
            logger.error(f"Test failed on {device_name}. Screenshot: {path}")
        except Exception as e:
            logger.error(f"Could not capture failure screenshot: {e}")

    _driver.quit()
    logger.info(f"[multi-device] WebDriver closed (device: {device_name})")


@pytest.fixture
def streamer_page(driver) -> StreamerPage:
    """Provide a StreamerPage instance."""
    return StreamerPage(driver)
