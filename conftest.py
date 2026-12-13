import os
import pytest

from playwright.sync_api import sync_playwright
from utils.json_reader import read_json_file


# ============================================================
# Read configuration
# ============================================================

config = read_json_file("config.json")


# ============================================================
# Convert values into boolean
# ============================================================

def _parse_bool(val, default=False):

    if isinstance(val, bool):
        return val

    if val is None:
        return default

    return str(val).strip().lower() in (
        "1", "true", "yes", "on"
    )


# ============================================================
# Custom pytest command-line options
# ============================================================

def pytest_addoption(parser):

    parser.addoption(
        "--test-browser",
        action="store",
        default=None,
        choices=["chromium", "firefox", "webkit"],
        help="Browser to use for automation tests"
    )

    parser.addoption(
        "--slow_mo",
        action="store",
        default=None,
        help="Slow motion delay in milliseconds"
    )

    parser.addoption(
        "--headless",
        action="store_true",
        default=None,
        help="Run tests in headless mode"
    )

    parser.addoption(
        "--test-base-url",
        action="store",
        default=None,
        help="Base URL for automation tests"
    )


# ============================================================
# Browser fixture
# ============================================================

@pytest.fixture(scope="session")
def browser(request):

    # Browser configuration
    browser_option = request.config.getoption(
        "--test-browser"
    )

    env_browser = os.environ.get("BROWSER")

    browser_type = (
        browser_option
        or env_browser
        or config.get("browser")
        or "chromium"
    )

    browser_type = str(
        browser_type
    ).strip().lower()

    supported_browsers = [
        "chromium",
        "firefox",
        "webkit"
    ]

    if browser_type not in supported_browsers:

        raise ValueError(
            f"Unsupported browser: {browser_type}"
        )

    # ========================================================
    # Slow motion configuration
    # ========================================================

    slow_mo_opt = request.config.getoption(
        "--slow_mo"
    )

    env_slow_mo = os.environ.get("SLOW_MO")

    if slow_mo_opt is not None:

        slow_mo = int(slow_mo_opt)

    elif env_slow_mo is not None:

        slow_mo = int(env_slow_mo)

    else:

        slow_mo = int(
            config.get("slow_mo", 0)
        )

    if slow_mo < 0:

        raise ValueError(
            "Slow motion cannot be negative"
        )

    # ========================================================
    # Headless configuration
    # ========================================================

    headless_opt = request.config.getoption(
        "--headless"
    )

    env_headless = os.environ.get("HEADLESS")

    is_azure_pipeline = _parse_bool(
        os.environ.get("TF_BUILD"),
        default=False
    )

    if headless_opt is not None:

        headless = headless_opt

    elif env_headless is not None:

        headless = _parse_bool(
            env_headless,
            default=False
        )

    elif is_azure_pipeline:

        headless = True

    else:

        headless = _parse_bool(
            config.get("headless"),
            default=False
        )

    # ========================================================
    # Print execution configuration
    # ========================================================

    print("\n========================================")

    print("       PLAYWRIGHT CONFIGURATION")

    print("========================================")

    print(f"Browser        : {browser_type}")

    print(f"Headless       : {headless}")

    print(f"Slow Motion    : {slow_mo} ms")

    print(f"Azure Pipeline : {is_azure_pipeline}")

    print(
        f"Test Suite     : "
        f"{os.environ.get('SUITE', 'Local')}"
    )

    print("========================================\n")

    # ========================================================
    # Launch Playwright browser
    # ========================================================

    with sync_playwright() as p:

        if browser_type == "chromium":

            browser_instance = p.chromium.launch(
                headless=headless,
                slow_mo=slow_mo
            )

        elif browser_type == "firefox":

            browser_instance = p.firefox.launch(
                headless=headless,
                slow_mo=slow_mo
            )

        elif browser_type == "webkit":

            browser_instance = p.webkit.launch(
                headless=headless,
                slow_mo=slow_mo
            )

        print(
            f"{browser_type.upper()} browser "
            f"launched successfully"
        )

        try:

            yield browser_instance

        finally:

            browser_instance.close()

            print(
                f"\n{browser_type.upper()} browser "
                f"closed successfully"
            )


# ============================================================
# Browser context fixture
# ============================================================

@pytest.fixture(scope="session")
def context(browser, request):

    base_url = (
        request.config.getoption("--test-base-url")
        or os.environ.get("BASE_URL")
        or config.get("base_url")
    )

    if base_url:

        browser_context = browser.new_context(
            base_url=base_url
        )

    else:

        browser_context = browser.new_context()

    print("Browser context created successfully")

    try:

        yield browser_context

    finally:

        browser_context.close()

        print("Browser context closed successfully")


# ============================================================
# Page fixture
# ============================================================

@pytest.fixture(scope="session")
def page(context):

    browser_page = context.new_page()

    print("Browser page created successfully")

    try:

        yield browser_page

    finally:

        browser_page.close()

        print("Browser page closed successfully")