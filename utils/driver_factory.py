"""
Driver Factory - Creates and configures WebDriver instances.

Encapsulates browser setup logic, including mobile device emulation
configuration for Chrome. This factory makes it easy to swap browsers
or modify driver settings without touching test code.
"""

import glob
import logging
import os
import shutil

from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.chrome.service import Service as ChromeService

from config.settings import BrowserConfig

logger = logging.getLogger(__name__)


def _find_chromedriver() -> str:
    """
    Locate the chromedriver executable without any network calls.

    Search order:
    1. ``CHROMEDRIVER_PATH`` environment variable (user override).
    2. ``chromedriver`` / ``chromedriver.exe`` on the system PATH.
    3. Common Windows Chrome / ChromeDriver installation directories.

    Returns:
        Absolute path to chromedriver.

    Raises:
        FileNotFoundError: When chromedriver cannot be found on this machine.
    """
    # 1. Explicit override via environment variable
    env_path = os.environ.get("CHROMEDRIVER_PATH", "").strip()
    if env_path and os.path.isfile(env_path):
        logger.info(f"ChromeDriver from env var: {env_path}")
        return env_path

    # 2. System PATH
    found = shutil.which("chromedriver") or shutil.which("chromedriver.exe")
    if found:
        logger.info(f"ChromeDriver found in PATH: {found}")
        return found

    # 3. Common Windows locations (Chrome for Testing, manual installs, etc.)
    candidates = [
        # Chrome for Testing drops chromedriver next to chrome.exe
        r"C:\Program Files\Google\Chrome\Application\chromedriver.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chromedriver.exe",
        # Versioned sub-folders, e.g. …\Application\133.0.6943.127\chromedriver.exe
        *glob.glob(
            r"C:\Program Files\Google\Chrome\Application\*\chromedriver.exe"
        ),
        *glob.glob(
            r"C:\Program Files (x86)\Google\Chrome\Application\*\chromedriver.exe"
        ),
        # User-level Chrome installation
        os.path.expandvars(
            r"%LOCALAPPDATA%\Google\Chrome\Application\chromedriver.exe"
        ),
        *glob.glob(
            os.path.expandvars(
                r"%LOCALAPPDATA%\Google\Chrome\Application\*\chromedriver.exe"
            )
        ),
        # Common manual download locations
        r"C:\chromedriver\chromedriver.exe",
        r"C:\tools\chromedriver.exe",
        os.path.expandvars(r"%USERPROFILE%\chromedriver\chromedriver.exe"),
        # webdriver_manager cache (~\.wdm)
        *glob.glob(
            os.path.expandvars(
                r"%USERPROFILE%\.wdm\drivers\chromedriver\**\chromedriver.exe"
            ),
            recursive=True,
        ),
        # Selenium Manager cache (~\.cache\selenium)
        *glob.glob(
            os.path.expandvars(
                r"%USERPROFILE%\.cache\selenium\chromedriver\**\chromedriver.exe"
            ),
            recursive=True,
        ),
    ]
    for path in candidates:
        if os.path.isfile(path):
            logger.info(f"ChromeDriver found at: {path}")
            return path

    raise FileNotFoundError(
        "chromedriver.exe not found.\n"
        "Options to fix this:\n"
        "  1. Download chromedriver matching your Chrome version from\n"
        "     https://googlechromelabs.github.io/chrome-for-testing/\n"
        "     and place it in C:\\chromedriver\\ or add it to PATH.\n"
        "  2. Set the CHROMEDRIVER_PATH environment variable to the full path.\n"
        f"  Chrome version check: chrome://version"
    )


class DriverFactory:
    """Factory for creating configured WebDriver instances."""

    @staticmethod
    def create_chrome_mobile_driver(device_name: str = None) -> webdriver.Chrome:
        """
        Create a Chrome WebDriver with mobile device emulation.

        Args:
            device_name: Chrome device-emulation name to use (e.g. "Pixel 7").
                         Defaults to ``BrowserConfig.DEVICE_NAME`` when not supplied.

        Returns:
            Configured Chrome WebDriver instance.
        """
        chrome_options = ChromeOptions()

        effective_device = device_name or BrowserConfig.DEVICE_NAME
        mobile_emulation = {"deviceName": effective_device}
        chrome_options.add_experimental_option("mobileEmulation", mobile_emulation)

        # Use 'eager' page load strategy so we don't wait for all
        # streaming/media resources to finish loading
        chrome_options.page_load_strategy = "eager"

        # Performance and stability options
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--disable-notifications")
        chrome_options.add_argument("--disable-popup-blocking")
        chrome_options.add_argument("--disable-application-cache")
        chrome_options.add_argument("--disable-site-isolation-trials")

        if BrowserConfig.HEADLESS:
            chrome_options.add_argument("--headless=new")

        # Resolve chromedriver locally — no network calls, no Selenium Manager
        chromedriver_path = _find_chromedriver()
        service = ChromeService(executable_path=chromedriver_path)
        driver = webdriver.Chrome(service=service, options=chrome_options)

        # Clear all cached data so each session starts fresh (cookies,
        # localStorage, sessionStorage, indexedDB, cache storage, etc.)
        driver.execute_cdp_cmd("Network.clearBrowserCookies", {})
        driver.execute_cdp_cmd("Network.clearBrowserCache", {})
        driver.execute_cdp_cmd("Storage.clearDataForOrigin", {
            "origin": "https://m.twitch.tv",
            "storageTypes": "all",
        })
        logger.info("Browser cookies, cache and storage cleared via CDP")

        # Resize the Chrome window to match the emulated mobile device exactly.
        # Query the emulated viewport via JS, then add padding for Chrome's own
        # UI chrome (title bar, address bar, etc.) so the full page is visible.
        viewport_w = driver.execute_script("return window.innerWidth")
        viewport_h = driver.execute_script("return window.innerHeight")
        outer_w = driver.execute_script("return window.outerWidth")
        outer_h = driver.execute_script("return window.outerHeight")
        chrome_bar_height = outer_h - viewport_h
        chrome_bar_width = outer_w - viewport_w
        # Use the emulated device pixel dimensions reported by the browser
        target_w = viewport_w + chrome_bar_width
        target_h = viewport_h + chrome_bar_height
        driver.set_window_size(target_w, target_h)
        logger.info(f"Window resized to {target_w}x{target_h} "
                    f"(viewport {viewport_w}x{viewport_h}, "
                    f"chrome bars {chrome_bar_width}x{chrome_bar_height})")

        # Set timeouts
        driver.implicitly_wait(BrowserConfig.IMPLICIT_WAIT)
        driver.set_page_load_timeout(BrowserConfig.PAGE_LOAD_TIMEOUT)
        driver.set_script_timeout(BrowserConfig.SCRIPT_TIMEOUT)

        logger.info(f"Chrome mobile driver created with device: {effective_device}")
        return driver

    @staticmethod
    def create_driver(browser: str = "chrome", device_name: str = None) -> webdriver.Chrome:
        """
        Create a WebDriver instance for the specified browser.

        Args:
            browser: Browser name (currently only 'chrome' supported).
            device_name: Optional device-emulation override. Falls back to
                         ``BrowserConfig.DEVICE_NAME`` when not supplied.

        Returns:
            Configured WebDriver instance.
        """
        if browser.lower() == "chrome":
            return DriverFactory.create_chrome_mobile_driver(device_name=device_name)
        else:
            raise ValueError(f"Unsupported browser: {browser}")
