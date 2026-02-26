# How to Add a New Test

## Quick Start

| Step | What to do |
|------|------------|
| 1 | Copy `tests/testcase_template.py` and rename it `tests/test_<what_you_are_testing>.py` |
| 2 | Rename the class `TestTemplate` → `Test<YourFeatureName>` |
| 3 | Rename the method `test_template` → `test_<your_scenario>` |
| 4 | Replace the `# ── Step N` comment blocks with your real actions and assertions |
| 5 | Delete the header comment block from your new file |

Example rename:

```
tests/testcase_template.py  →  tests/test_browse_categories.py
class TestTemplate           →  class TestBrowseCategories
def test_template            →  def test_browse_game_category
```

---

## Available Fixtures

Add these as method arguments — no setup required.

| Fixture | What it does |
|---------|-------------|
| `home_page` | Opens `https://m.twitch.tv/`, rejects cookies, dismisses popups. **Use this for most tests.** |
| `driver` | Raw Selenium WebDriver. Use only when you don't need the home page. |

---

## Available Page Objects

| Class | File | Responsibility |
|-------|------|----------------|
| `HomePage` | `pages/home_page.py` | Navigation bar, cookie/popup handling |
| `SearchPage` | `pages/search_page.py` | Search input, result scrolling, streamer selection |
| `StreamerPage` | `pages/streamer_page.py` | Stream load detection, popups, screenshots |

---

## Test Markers

Add above the test method to tag it for selective runs.

```python
@pytest.mark.smoke       # quick sanity check — run first
@pytest.mark.regression  # full regression suite
@pytest.mark.ui          # UI / browser tests
def test_my_scenario(self, home_page):
    ...
```

Run a specific marker:

```bash
python -m pytest -m smoke
python -m pytest -m regression
```

---

## Minimal Test Example

Each test file is **self-contained**: all inputs live inside the test class as
class-level constants. Never import `AppConfig` for test-specific values —
page objects and `BrowserConfig` are used only as functional helpers.

```python
import logging
import pytest
from pages.search_page import SearchPage

logger = logging.getLogger(__name__)

class TestBrowseCategories:
    """Verifies Browse navigation and category display."""

    # ── Test inputs ────────────────────────────────────────────────────────────
    EXPECTED_URL_FRAGMENT = "/directory"

    @pytest.mark.smoke
    def test_browse_opens_directory(self, home_page):
        # Step 1: Home page loaded + cookies rejected (automatic via fixture)
        logger.info("Step 1: Home page ready")

        # Step 2: Click Browse
        logger.info("Step 2: Navigate to Browse")
        home_page.click_browse()

        # Step 3: Assert URL changed
        logger.info("Step 3: Assert Browse page loaded")
        assert self.EXPECTED_URL_FRAGMENT in home_page.driver.current_url, \
            f"Expected '{self.EXPECTED_URL_FRAGMENT}' in URL"
```

---

## Common Actions Reference

### Navigation
```python
home_page.click_browse()
home_page.driver.get("https://m.twitch.tv/some-page")
current_url = home_page.driver.current_url
```

### Search
```python
search = SearchPage(home_page.driver)
search.enter_search_query("Game Name")
search.scroll_results(times=2)
search.select_streamer(index=0)
```

### Streamer Page
```python
from pages.streamer_page import StreamerPage
streamer = StreamerPage(home_page.driver)
streamer.wait_for_page_fully_loaded()
streamer.handle_popups_and_modals()
path = streamer.take_streamer_screenshot(streamer_name="my_streamer")
```

### Assertions
```python
assert condition, "Failure message shown in report"
assert "word" in some_text, f"Expected 'word' in: {some_text}"
assert element.is_displayed(), "Element should be visible"
assert os.path.exists(screenshot_path), "Screenshot was not saved"
```

### Manual Screenshot
```python
from datetime import datetime
ts = datetime.now().strftime("%Y%m%d_%H%M%S")
home_page.driver.save_screenshot(f"screenshots/my_step_{ts}.png")
```

---

## File Naming Convention

| Type | Pattern | Example |
|------|---------|---------|
| Test file | `test_<feature>.py` | `test_browse_categories.py` |
| Test class | `Test<FeatureName>` | `TestBrowseCategories` |
| Test method | `test_<scenario>` | `test_browse_game_category` |
| Screenshot | `<feature>_<timestamp>.png` | `browse_20260224_143000.png` |

---

## What Is Handled Automatically

You do **not** need to configure any of the following — the framework takes care of them:

- ChromeDriver discovery (no network calls, uses local cache)
- Chrome mobile emulation (Samsung Galaxy S20 Ultra)
- Opening `https://m.twitch.tv/`
- Rejecting the cookie/advertising banner
- Dismissing the "Keep using web" app-upsell prompt
- Tearing down the browser after the test
- Saving a failure screenshot if the test fails
- Writing logs to `reports/test_run_<timestamp>.log`
- Generating an HTML report at `reports/report.html`
