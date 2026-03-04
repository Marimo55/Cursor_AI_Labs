"""
Pytest configuration and fixtures
"""
import pytest
import os
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.firefox.service import Service as FirefoxService
from webdriver_manager.chrome import ChromeDriverManager
from webdriver_manager.firefox import GeckoDriverManager
from dotenv import load_dotenv
import logging

load_dotenv()

logger = logging.getLogger(__name__)


def pytest_addoption(parser):
    """Add custom command line options"""
    parser.addoption(
        "--browser",
        action="store",
        default=os.getenv("TEST_BROWSER", "chrome"),
        help="Browser to run tests: chrome, firefox"
    )
    parser.addoption(
        "--headless",
        action="store",
        default=os.getenv("TEST_HEADLESS", "true"),
        help="Run browser in headless mode: true, false"
    )
    parser.addoption(
        "--base-url",
        action="store",
        default=os.getenv("APP_URL", "http://localhost:8000"),
        help="Base URL for application"
    )


@pytest.fixture(scope="session")
def browser_type(request):
    """Get browser type from command line"""
    return request.config.getoption("--browser")


@pytest.fixture(scope="session")
def headless_mode(request):
    """Get headless mode from command line"""
    return request.config.getoption("--headless").lower() == "true"


@pytest.fixture(scope="session")
def base_url(request):
    """Get base URL from command line"""
    return request.config.getoption("--base-url")


@pytest.fixture(scope="function")
def driver(browser_type, headless_mode, base_url):
    """
    Create WebDriver instance
    
    Args:
        browser_type: Browser to use
        headless_mode: Run in headless mode
        base_url: Base URL for application
        
    Yields:
        WebDriver instance
    """
    logger.info(f"Initializing {browser_type} driver (headless: {headless_mode})")
    
    if browser_type.lower() == "chrome":
        options = webdriver.ChromeOptions()
        if headless_mode:
            options.add_argument("--headless")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")
        options.add_argument("--window-size=1920,1080")
        
        service = ChromeService(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)
        
    elif browser_type.lower() == "firefox":
        options = webdriver.FirefoxOptions()
        if headless_mode:
            options.add_argument("--headless")
        options.add_argument("--width=1920")
        options.add_argument("--height=1080")
        
        service = FirefoxService(GeckoDriverManager().install())
        driver = webdriver.Firefox(service=service, options=options)
        
    else:
        raise ValueError(f"Unsupported browser: {browser_type}")
    
    driver.base_url = base_url
    driver.implicitly_wait(int(os.getenv("SELENIUM_IMPLICIT_WAIT", "10")))
    driver.set_page_load_timeout(int(os.getenv("SELENIUM_PAGE_LOAD_TIMEOUT", "30")))
    
    logger.info(f"Driver initialized: {browser_type}")
    
    yield driver
    
    logger.info("Closing driver")
    driver.quit()


@pytest.fixture(scope="function")
def login_page(driver):
    """
    Create LoginPage instance
    
    Args:
        driver: WebDriver instance
        
    Returns:
        LoginPage instance
    """
    from tests.page_objects.login_page import LoginPage
    return LoginPage(driver)


@pytest.fixture(scope="function")
def dashboard_page(driver):
    """
    Create DashboardPage instance
    
    Args:
        driver: WebDriver instance
        
    Returns:
        DashboardPage instance
    """
    from tests.page_objects.dashboard_page import DashboardPage
    return DashboardPage(driver)


@pytest.fixture(scope="function")
def authenticated_user(driver, login_page):
    """
    Login user before test
    
    Args:
        driver: WebDriver instance
        login_page: LoginPage instance
        
    Returns:
        Authenticated driver
    """
    login_page.navigate()
    login_page.login(
        username=os.getenv("TEST_USERNAME", "testuser"),
        password=os.getenv("TEST_PASSWORD", "testpass123")
    )
    return driver


@pytest.fixture(scope="function", autouse=True)
def test_logger(request):
    """Log test start and end"""
    logger.info(f"Starting test: {request.node.name}")
    yield
    logger.info(f"Finished test: {request.node.name}")


@pytest.fixture(scope="function")
def screenshot_on_failure(request, driver):
    """Take screenshot on test failure"""
    yield
    if request.node.rep_call.failed:
        screenshot_dir = "reports/screenshots"
        os.makedirs(screenshot_dir, exist_ok=True)
        screenshot_path = f"{screenshot_dir}/{request.node.name}.png"
        driver.save_screenshot(screenshot_path)
        logger.info(f"Screenshot saved: {screenshot_path}")


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Make test result available to fixtures"""
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)


def pytest_configure(config):
    """Configure pytest"""
    config.addinivalue_line("markers", "smoke: mark test as smoke test")
    config.addinivalue_line("markers", "regression: mark test as regression test")
    config.addinivalue_line("markers", "ui: mark test as UI test")
    config.addinivalue_line("markers", "api: mark test as API test")
    config.addinivalue_line("markers", "integration: mark test as integration test")
    config.addinivalue_line("markers", "slow: mark test as slow running")
