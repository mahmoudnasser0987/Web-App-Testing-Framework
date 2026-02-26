# open_browser.py
from pages.home_page import HomePage
from utils.driver_factory import DriverFactory

driver = DriverFactory.create_driver("chrome")
home = HomePage(driver)
home.navigate()   # opens https://m.twitch.tv/ and rejects the cookie banner
input("Browser is open. Press Enter to close...")
driver.quit()