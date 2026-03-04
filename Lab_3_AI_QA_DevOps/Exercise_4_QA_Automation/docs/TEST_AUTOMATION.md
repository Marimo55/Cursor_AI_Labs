# Test Automation Guide

Comprehensive guide to the test automation framework using Page Object Model.

## Architecture

### Page Object Model (POM)

The framework uses POM for maintainable and reusable test code:

```
tests/
├── page_objects/          # Page Object classes
│   ├── base_page.py      # Base class with common methods
│   ├── login_page.py     # Login page object
│   └── dashboard_page.py # Dashboard page object
├── ui/                   # UI test cases
├── api/                  # API test cases
└── conftest.py          # Pytest fixtures and configuration
```

## Page Objects

### Base Page

All page objects inherit from `BasePage`:

```python
from tests.page_objects.base_page import BasePage
from selenium.webdriver.common.by import By

class MyPage(BasePage):
    # Define locators
    BUTTON = (By.ID, "my-button")
    
    def click_button(self):
        self.click(self.BUTTON)
```

### Common Methods

- `find_element(locator)` - Find single element
- `find_elements(locator)` - Find multiple elements
- `click(locator)` - Click element
- `enter_text(locator, text)` - Enter text
- `get_text(locator)` - Get element text
- `is_displayed(locator)` - Check visibility
- `wait_for_element_visible(locator)` - Wait for element
- `scroll_to_element(locator)` - Scroll to element
- `take_screenshot(filename)` - Capture screenshot

## Writing Tests

### Basic Test Structure

```python
import pytest

@pytest.mark.ui
class TestMyFeature:
    def test_something(self, login_page):
        """Test description"""
        login_page.navigate()
        login_page.login("user", "pass")
        assert login_page.is_success_displayed()
```

### Using Fixtures

Available fixtures in `conftest.py`:

```python
def test_with_driver(driver):
    """Use WebDriver directly"""
    driver.get("http://example.com")

def test_with_page_object(login_page):
    """Use page object"""
    login_page.navigate()

def test_authenticated(authenticated_user):
    """Start with logged-in user"""
    # User is already logged in
```

### Test Markers

Organize tests with markers:

```python
@pytest.mark.smoke      # Smoke tests
@pytest.mark.regression # Regression tests
@pytest.mark.ui         # UI tests
@pytest.mark.api        # API tests
@pytest.mark.slow       # Slow tests
```

Run specific markers:
```bash
pytest -m smoke
pytest -m "ui and not slow"
```

## API Testing

### Basic API Test

```python
import requests

def test_api_endpoint():
    response = requests.get("http://api.example.com/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
```

### Authenticated API Test

```python
def test_protected_endpoint():
    # Login
    login_response = requests.post(
        "http://api.example.com/auth/login",
        json={"username": "user", "password": "pass"}
    )
    token = login_response.json()["token"]
    
    # Use token
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(
        "http://api.example.com/protected",
        headers=headers
    )
    assert response.status_code == 200
```

## Running Tests

### All Tests

```bash
pytest tests/
```

### Specific Test File

```bash
pytest tests/ui/test_login.py
```

### Specific Test

```bash
pytest tests/ui/test_login.py::TestLogin::test_successful_login
```

### With Coverage

```bash
pytest --cov=src --cov-report=html
```

### Parallel Execution

```bash
pytest -n 4  # Run with 4 workers
```

### Headless Mode

```bash
pytest --headless=true
```

### Different Browser

```bash
pytest --browser=firefox
```

## Configuration

### pytest.ini

Configure pytest behavior:

```ini
[pytest]
testpaths = tests
addopts = -v --strict-markers
markers =
    smoke: Smoke tests
    regression: Regression tests
```

### Environment Variables

Set in `.env`:

```bash
TEST_BROWSER=chrome
TEST_HEADLESS=true
TEST_TIMEOUT=30
APP_URL=http://localhost:8000
```

## Best Practices

### 1. Test Independence

Each test should be independent:

```python
# Good
def test_login(login_page):
    login_page.navigate()
    login_page.login("user", "pass")
    assert login_page.is_success_displayed()

# Bad - depends on previous test
def test_dashboard():
    # Assumes already logged in
    dashboard_page.check_welcome()
```

### 2. Use Page Objects

```python
# Good
def test_login(login_page):
    login_page.login("user", "pass")

# Bad
def test_login(driver):
    driver.find_element(By.ID, "username").send_keys("user")
    driver.find_element(By.ID, "password").send_keys("pass")
    driver.find_element(By.ID, "login").click()
```

### 3. Explicit Waits

```python
# Good
login_page.wait_for_element_visible(login_page.SUCCESS_MESSAGE)

# Bad
import time
time.sleep(5)
```

### 4. Meaningful Test Names

```python
# Good
def test_login_with_invalid_credentials_shows_error():
    pass

# Bad
def test_1():
    pass
```

### 5. Use Fixtures for Setup

```python
@pytest.fixture
def test_user():
    return {"username": "testuser", "password": "testpass"}

def test_login(login_page, test_user):
    login_page.login(**test_user)
```

## Debugging Tests

### Run with Verbose Output

```bash
pytest -vv
```

### Show Print Statements

```bash
pytest -s
```

### Stop on First Failure

```bash
pytest -x
```

### Run Last Failed Tests

```bash
pytest --lf
```

### Drop into Debugger on Failure

```bash
pytest --pdb
```

### Take Screenshots on Failure

Automatically enabled via `screenshot_on_failure` fixture.

Screenshots saved to: `reports/screenshots/`

## Coverage Reports

### Generate HTML Report

```bash
pytest --cov=src --cov-report=html
open htmlcov/index.html
```

### Generate JSON Report

```bash
pytest --cov=src --cov-report=json
```

### Coverage Thresholds

Set minimum coverage:

```bash
pytest --cov=src --cov-fail-under=80
```

## Continuous Integration

### GitHub Actions Example

```yaml
name: Tests
on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.10'
      - run: pip install -r requirements.txt
      - run: pytest --cov=src
      - uses: actions/upload-artifact@v3
        with:
          name: coverage-report
          path: htmlcov/
```

## Advanced Topics

### Parameterized Tests

```python
@pytest.mark.parametrize("username,password,expected", [
    ("valid", "valid123", True),
    ("invalid", "wrong", False),
])
def test_login_scenarios(login_page, username, password, expected):
    login_page.login(username, password)
    assert login_page.is_success_displayed() == expected
```

### Custom Fixtures

```python
@pytest.fixture(scope="session")
def database():
    db = setup_database()
    yield db
    teardown_database(db)
```

### Test Data Generation

```python
from faker import Faker

@pytest.fixture
def random_user():
    fake = Faker()
    return {
        "username": fake.user_name(),
        "email": fake.email(),
        "password": fake.password()
    }
```

## Troubleshooting

### Element Not Found

- Check locator is correct
- Add explicit wait
- Verify element is in viewport
- Check for iframes

### Stale Element Reference

- Re-find element after page change
- Use fresh locators

### Timeout Errors

- Increase timeout value
- Check network speed
- Verify element actually appears

### Tests Pass Locally but Fail in CI

- Use headless mode locally
- Check timing issues
- Verify dependencies installed
- Review CI logs

## Resources

- [Selenium Documentation](https://selenium-python.readthedocs.io/)
- [Pytest Documentation](https://docs.pytest.org/)
- [Page Object Model Pattern](https://selenium-python.readthedocs.io/page-objects.html)
