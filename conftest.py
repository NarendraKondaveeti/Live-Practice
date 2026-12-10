import os
import pytest
from playwright.sync_api import sync_playwright
from utils.json_reader import read_json_file

config = read_json_file("config.json")

def _parse_bool(val, default=False):
    if isinstance(val, bool):
        return val
    if val is None:
        return default
    return str(val).strip().lower() in ("1", "true", "yes", "on")

def pytest_addoption(parser):
    parser.addoption("--browser", action="store", default=None, help="Browser to use for tests")
    parser.addoption("--slow_mo", action="store", default=None, help="Slow motion delay in milliseconds")
    parser.addoption("--base-url", action="store", default=None, help="Base URL for tests")
    parser.addoption("--headless", action="store_true", default=None, help="Run tests in headless mode")

@pytest.fixture(scope="session")
def browser(request):
    env_browser = os.environ.get("BROWSER")
    browser_type = request.config.getoption("--browser") or env_browser or config.get("browser", "chromium")

    slow_mo_opt = request.config.getoption("--slow_mo")
    env_slow_mo = os.environ.get("SLOW_MO")
    slow_mo = int(slow_mo_opt if slow_mo_opt is not None else (env_slow_mo if env_slow_mo is not None else config.get("slow_mo", 0)))

    headless_opt = request.config.getoption("--headless")
    env_headless = os.environ.get("HEADLESS")
    if headless_opt is not None:
        headless = headless_opt
    elif env_headless is not None:
        headless = _parse_bool(env_headless, default=False)
    else:
        headless = _parse_bool(config.get("headless"), default=False)

    print(f"\n[Playwright Config] Browser: {browser_type} | Headless: {headless} | SlowMo: {slow_mo}")

    with sync_playwright() as p:
        if browser_type == "chromium":
            browser = p.chromium.launch(headless=headless, slow_mo=slow_mo)
        elif browser_type == "firefox":
            browser = p.firefox.launch(headless=headless, slow_mo=slow_mo)
        elif browser_type == "webkit":
            browser = p.webkit.launch(headless=headless, slow_mo=slow_mo)
        else:
            raise ValueError(f"Unsupported browser: {browser_type}")
        yield browser
        browser.close()

@pytest.fixture(scope="session")
def context(browser):
    context = browser.new_context()
    yield context
    context.close()

@pytest.fixture(scope="session")
def page(context):
    page = context.new_page()
    yield page
    page.close()