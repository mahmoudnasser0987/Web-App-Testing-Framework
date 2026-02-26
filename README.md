# Twitch Mobile Selenium Test Framework

A scalable, maintainable Selenium-based test automation framework using the **Page Object Model (POM)** design pattern for testing the Twitch mobile web application.


## Project Structure

```
twitch-selenium-framework/
├── config/
│   ├── __init__.py
│   └── settings.py              # Centralized configuration (URLs, timeouts, device)
├── pages/
│   ├── __init__.py
│   ├── base_page.py             # Base page with reusable interactions
│   ├── home_page.py             # Twitch home page object
│   ├── search_page.py           # Search page object
│   └── streamer_page.py         # Streamer/channel page object
├── tests/
│   ├── __init__.py
│   ├── conftest.py              # Pytest fixtures (driver, pages, hooks)
│   └── test_twitch_search.py    # Test implementation
├── utils/
│   ├── __init__.py
│   ├── driver_factory.py        # WebDriver creation & configuration
│   └── logger.py                # Logging setup
├── screenshots/                 # Auto-generated screenshots
├── reports/                     # Test reports & logs
├── pytest.ini                   # Pytest configuration
├── requirements.txt             # Python dependencies
└── README.md
```

## Framework Design

### Page Object Model (POM)
Each page in the application is represented by a class that encapsulates:
- **Locators**: CSS selectors for page elements  
- **Actions**: Methods for user interactions  
- **Validations**: Methods to verify page state  

### Key Design Decisions

| Decision | Rationale |
|----------|-----------|
| **BasePage class** | Common interactions (click, type, scroll, wait, screenshot) in one place — DRY principle |
| **DriverFactory** | Decouples driver creation from tests; easy to add new browsers |
| **Config module** | All settings centralized; change device/timeouts without touching test code |
| **Modal handling in StreamerPage** | Twitch shows various popups — handled gracefully to prevent flakiness |
| **Explicit waits over `sleep`** | Reduces flakiness; waits only as long as needed |
| **Screenshot on failure** | Automatic failure screenshots via pytest hooks for debugging |
| **Fixture-based setup/teardown** | Clean driver lifecycle; no shared state between tests |



## Test Case created "test_twitch_search.py"

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Go to `https://m.twitch.tv/` | Twitch mobile home page loads |
| 2 | Click the search icon | Search page / input appears |
| 3 | Input "StarCraft II" | Search results for StarCraft II are displayed |
| 4 | Scroll down 2 times | More results load dynamically |
| 5 | Select one streamer | Navigates to the streamer's channel page |
| 6 | Wait for page to fully load and take a screenshot | Screenshot saved in `/screenshots` |

## Demo

<!-- Replace with your recorded GIF -->
![Test Run Demo](twitch_web_app.gif)

### Adding New Tests
1. If testing a new page → create a new page object in `pages/`
2. If reusing an existing page → import the existing page object
3. Add test file in `tests/` — fixtures auto-inject driver and page objects

### Adding New Pages
1. Create `pages/new_page.py` inheriting from `BasePage`
2. Define locators and action methods
3. (Optional) Add a fixture in `conftest.py`

## Setup & Run

### Prerequisites
- Python 3.9+
- Google Chrome installed

### Installation
```bash
git clone <repo-url>
cd twitch-selenium-framework
pip install -r requirements.txt
```

### Run Tests
```bash
# Normal run
pytest

# Headless mode
HEADLESS=true pytest

# With HTML report
pytest --html=reports/report.html --self-contained-html
```

### Run the Full Regression Suite

The easiest way to execute **all** test cases in the regression suite is with the `autolaunch.py` script — no extra arguments needed:

```bash
python autolaunch.py
```

This will automatically discover and run every test inside the `regression_suite/` directory with verbose output. Ideal for QA engineers who want a single command to kick off the entire regression.

### Environment Variables
| Variable  | Default | Description            |
|-----------|---------|------------------------|
| `HEADLESS` | `false` | Run browser in headless mode |

## Technologies
- **Python 3.9+**
- **Selenium WebDriver** — Browser automation
- **Pytest** — Test runner & fixtures
- **webdriver-manager** — Automatic ChromeDriver management
- **pytest-html** — HTML test reports
