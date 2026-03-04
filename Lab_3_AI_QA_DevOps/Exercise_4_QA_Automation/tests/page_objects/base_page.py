"""
Base Page Object Model class
Provides common functionality for all page objects
"""
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from typing import Tuple, List, Optional
import logging

logger = logging.getLogger(__name__)


class BasePage:
    """Base class for all page objects"""
    
    def __init__(self, driver, timeout: int = 10):
        """
        Initialize base page
        
        Args:
            driver: Selenium WebDriver instance
            timeout: Default timeout for waits
        """
        self.driver = driver
        self.timeout = timeout
        self.wait = WebDriverWait(driver, timeout)
    
    def find_element(self, locator: Tuple[str, str]):
        """
        Find element with wait
        
        Args:
            locator: Tuple of (By.TYPE, "value")
            
        Returns:
            WebElement
        """
        try:
            element = self.wait.until(
                EC.presence_of_element_located(locator)
            )
            logger.debug(f"Found element: {locator}")
            return element
        except TimeoutException:
            logger.error(f"Element not found: {locator}")
            raise
    
    def find_elements(self, locator: Tuple[str, str]) -> List:
        """
        Find multiple elements
        
        Args:
            locator: Tuple of (By.TYPE, "value")
            
        Returns:
            List of WebElements
        """
        try:
            elements = self.wait.until(
                EC.presence_of_all_elements_located(locator)
            )
            logger.debug(f"Found {len(elements)} elements: {locator}")
            return elements
        except TimeoutException:
            logger.error(f"Elements not found: {locator}")
            return []
    
    def click(self, locator: Tuple[str, str]):
        """
        Click element with wait for clickability
        
        Args:
            locator: Tuple of (By.TYPE, "value")
        """
        try:
            element = self.wait.until(
                EC.element_to_be_clickable(locator)
            )
            element.click()
            logger.debug(f"Clicked element: {locator}")
        except TimeoutException:
            logger.error(f"Element not clickable: {locator}")
            raise
    
    def enter_text(self, locator: Tuple[str, str], text: str, clear: bool = True):
        """
        Enter text into input field
        
        Args:
            locator: Tuple of (By.TYPE, "value")
            text: Text to enter
            clear: Clear field before entering text
        """
        element = self.find_element(locator)
        if clear:
            element.clear()
        element.send_keys(text)
        logger.debug(f"Entered text into {locator}: {text}")
    
    def get_text(self, locator: Tuple[str, str]) -> str:
        """
        Get text from element
        
        Args:
            locator: Tuple of (By.TYPE, "value")
            
        Returns:
            Element text
        """
        element = self.find_element(locator)
        text = element.text
        logger.debug(f"Got text from {locator}: {text}")
        return text
    
    def get_attribute(self, locator: Tuple[str, str], attribute: str) -> str:
        """
        Get attribute value from element
        
        Args:
            locator: Tuple of (By.TYPE, "value")
            attribute: Attribute name
            
        Returns:
            Attribute value
        """
        element = self.find_element(locator)
        value = element.get_attribute(attribute)
        logger.debug(f"Got attribute {attribute} from {locator}: {value}")
        return value
    
    def is_displayed(self, locator: Tuple[str, str]) -> bool:
        """
        Check if element is displayed
        
        Args:
            locator: Tuple of (By.TYPE, "value")
            
        Returns:
            True if displayed, False otherwise
        """
        try:
            element = self.find_element(locator)
            displayed = element.is_displayed()
            logger.debug(f"Element {locator} displayed: {displayed}")
            return displayed
        except (TimeoutException, NoSuchElementException):
            return False
    
    def is_enabled(self, locator: Tuple[str, str]) -> bool:
        """
        Check if element is enabled
        
        Args:
            locator: Tuple of (By.TYPE, "value")
            
        Returns:
            True if enabled, False otherwise
        """
        try:
            element = self.find_element(locator)
            enabled = element.is_enabled()
            logger.debug(f"Element {locator} enabled: {enabled}")
            return enabled
        except (TimeoutException, NoSuchElementException):
            return False
    
    def wait_for_element_visible(self, locator: Tuple[str, str], timeout: Optional[int] = None):
        """
        Wait for element to be visible
        
        Args:
            locator: Tuple of (By.TYPE, "value")
            timeout: Custom timeout (uses default if None)
        """
        wait_time = timeout or self.timeout
        wait = WebDriverWait(self.driver, wait_time)
        try:
            wait.until(EC.visibility_of_element_located(locator))
            logger.debug(f"Element visible: {locator}")
        except TimeoutException:
            logger.error(f"Element not visible: {locator}")
            raise
    
    def wait_for_element_invisible(self, locator: Tuple[str, str], timeout: Optional[int] = None):
        """
        Wait for element to be invisible
        
        Args:
            locator: Tuple of (By.TYPE, "value")
            timeout: Custom timeout (uses default if None)
        """
        wait_time = timeout or self.timeout
        wait = WebDriverWait(self.driver, wait_time)
        try:
            wait.until(EC.invisibility_of_element_located(locator))
            logger.debug(f"Element invisible: {locator}")
        except TimeoutException:
            logger.error(f"Element still visible: {locator}")
            raise
    
    def wait_for_text_present(self, locator: Tuple[str, str], text: str, timeout: Optional[int] = None):
        """
        Wait for specific text to be present in element
        
        Args:
            locator: Tuple of (By.TYPE, "value")
            text: Expected text
            timeout: Custom timeout (uses default if None)
        """
        wait_time = timeout or self.timeout
        wait = WebDriverWait(self.driver, wait_time)
        try:
            wait.until(EC.text_to_be_present_in_element(locator, text))
            logger.debug(f"Text '{text}' present in {locator}")
        except TimeoutException:
            logger.error(f"Text '{text}' not present in {locator}")
            raise
    
    def scroll_to_element(self, locator: Tuple[str, str]):
        """
        Scroll to element
        
        Args:
            locator: Tuple of (By.TYPE, "value")
        """
        element = self.find_element(locator)
        self.driver.execute_script("arguments[0].scrollIntoView(true);", element)
        logger.debug(f"Scrolled to element: {locator}")
    
    def hover_over_element(self, locator: Tuple[str, str]):
        """
        Hover over element
        
        Args:
            locator: Tuple of (By.TYPE, "value")
        """
        element = self.find_element(locator)
        actions = ActionChains(self.driver)
        actions.move_to_element(element).perform()
        logger.debug(f"Hovered over element: {locator}")
    
    def select_dropdown_by_text(self, locator: Tuple[str, str], text: str):
        """
        Select dropdown option by visible text
        
        Args:
            locator: Tuple of (By.TYPE, "value")
            text: Visible text of option
        """
        from selenium.webdriver.support.select import Select
        element = self.find_element(locator)
        select = Select(element)
        select.select_by_visible_text(text)
        logger.debug(f"Selected '{text}' from dropdown {locator}")
    
    def select_dropdown_by_value(self, locator: Tuple[str, str], value: str):
        """
        Select dropdown option by value
        
        Args:
            locator: Tuple of (By.TYPE, "value")
            value: Value attribute of option
        """
        from selenium.webdriver.support.select import Select
        element = self.find_element(locator)
        select = Select(element)
        select.select_by_value(value)
        logger.debug(f"Selected value '{value}' from dropdown {locator}")
    
    def switch_to_frame(self, locator: Tuple[str, str]):
        """
        Switch to iframe
        
        Args:
            locator: Tuple of (By.TYPE, "value")
        """
        frame = self.find_element(locator)
        self.driver.switch_to.frame(frame)
        logger.debug(f"Switched to frame: {locator}")
    
    def switch_to_default_content(self):
        """Switch back to default content"""
        self.driver.switch_to.default_content()
        logger.debug("Switched to default content")
    
    def accept_alert(self):
        """Accept JavaScript alert"""
        try:
            alert = self.wait.until(EC.alert_is_present())
            alert.accept()
            logger.debug("Accepted alert")
        except TimeoutException:
            logger.error("No alert present")
            raise
    
    def dismiss_alert(self):
        """Dismiss JavaScript alert"""
        try:
            alert = self.wait.until(EC.alert_is_present())
            alert.dismiss()
            logger.debug("Dismissed alert")
        except TimeoutException:
            logger.error("No alert present")
            raise
    
    def get_alert_text(self) -> str:
        """
        Get text from JavaScript alert
        
        Returns:
            Alert text
        """
        try:
            alert = self.wait.until(EC.alert_is_present())
            text = alert.text
            logger.debug(f"Alert text: {text}")
            return text
        except TimeoutException:
            logger.error("No alert present")
            raise
    
    def take_screenshot(self, filename: str):
        """
        Take screenshot
        
        Args:
            filename: Path to save screenshot
        """
        self.driver.save_screenshot(filename)
        logger.info(f"Screenshot saved: {filename}")
    
    def get_current_url(self) -> str:
        """
        Get current URL
        
        Returns:
            Current URL
        """
        url = self.driver.current_url
        logger.debug(f"Current URL: {url}")
        return url
    
    def get_page_title(self) -> str:
        """
        Get page title
        
        Returns:
            Page title
        """
        title = self.driver.title
        logger.debug(f"Page title: {title}")
        return title
    
    def refresh_page(self):
        """Refresh current page"""
        self.driver.refresh()
        logger.debug("Page refreshed")
    
    def navigate_back(self):
        """Navigate back in browser history"""
        self.driver.back()
        logger.debug("Navigated back")
    
    def navigate_forward(self):
        """Navigate forward in browser history"""
        self.driver.forward()
        logger.debug("Navigated forward")
    
    def execute_script(self, script: str, *args):
        """
        Execute JavaScript
        
        Args:
            script: JavaScript code
            *args: Arguments to pass to script
            
        Returns:
            Script return value
        """
        result = self.driver.execute_script(script, *args)
        logger.debug(f"Executed script: {script}")
        return result
