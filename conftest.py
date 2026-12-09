import pytest
from playwright.sync_api import sync_playwright

def pytest_addoption(parser):
    parser.addoption("--browser", action="store", default="chromium", help="Browser to use for tests")
    parser.addoption("--slow_mo", action="store", default=1000, help="Slow motion delay in milliseconds")
    parser.addoption("--base-url", action="store", default="http://localhost:8000", help="Base URL for tests")
    parser.addoption("--headless", action="store_true", default=False, help="Run tests in headless mode")

@pytest.fixture(scope="session")
def browser(request):
    browser_type = request.config.getoption("--browser")
    slow_mo = int(request.config.getoption("--slow_mo"))
    headless = request.config.getoption("--headless")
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