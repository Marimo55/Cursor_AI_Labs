"""
Login Page Object Model
"""
from selenium.webdriver.common.by import By
from tests.page_objects.base_page import BasePage
import logging

logger = logging.getLogger(__name__)


class LoginPage(BasePage):
    """Page Object for Login page"""
    
    # Locators
    USERNAME_INPUT = (By.ID, "username")
    PASSWORD_INPUT = (By.ID, "password")
    LOGIN_BUTTON = (By.ID, "login-button")
    REMEMBER_ME_CHECKBOX = (By.ID, "remember-me")
    FORGOT_PASSWORD_LINK = (By.LINK_TEXT, "Forgot Password?")
    ERROR_MESSAGE = (By.CLASS_NAME, "error-message")
    SUCCESS_MESSAGE = (By.CLASS_NAME, "success-message")
    SIGNUP_LINK = (By.LINK_TEXT, "Sign Up")
    
    def __init__(self, driver):
        """Initialize Login page"""
        super().__init__(driver)
        self.url = "/login"
    
    def navigate(self):
        """Navigate to login page"""
        self.driver.get(f"{self.driver.base_url}{self.url}")
        logger.info(f"Navigated to login page: {self.url}")
    
    def enter_username(self, username: str):
        """
        Enter username
        
        Args:
            username: Username to enter
        """
        self.enter_text(self.USERNAME_INPUT, username)
        logger.info(f"Entered username: {username}")
    
    def enter_password(self, password: str):
        """
        Enter password
        
        Args:
            password: Password to enter
        """
        self.enter_text(self.PASSWORD_INPUT, password)
        logger.info("Entered password")
    
    def click_login(self):
        """Click login button"""
        self.click(self.LOGIN_BUTTON)
        logger.info("Clicked login button")
    
    def check_remember_me(self):
        """Check remember me checkbox"""
        if not self.is_selected(self.REMEMBER_ME_CHECKBOX):
            self.click(self.REMEMBER_ME_CHECKBOX)
            logger.info("Checked remember me")
    
    def is_selected(self, locator):
        """Check if checkbox is selected"""
        element = self.find_element(locator)
        return element.is_selected()
    
    def click_forgot_password(self):
        """Click forgot password link"""
        self.click(self.FORGOT_PASSWORD_LINK)
        logger.info("Clicked forgot password")
    
    def click_signup(self):
        """Click sign up link"""
        self.click(self.SIGNUP_LINK)
        logger.info("Clicked sign up")
    
    def get_error_message(self) -> str:
        """
        Get error message text
        
        Returns:
            Error message
        """
        message = self.get_text(self.ERROR_MESSAGE)
        logger.info(f"Error message: {message}")
        return message
    
    def get_success_message(self) -> str:
        """
        Get success message text
        
        Returns:
            Success message
        """
        message = self.get_text(self.SUCCESS_MESSAGE)
        logger.info(f"Success message: {message}")
        return message
    
    def is_error_displayed(self) -> bool:
        """
        Check if error message is displayed
        
        Returns:
            True if error displayed
        """
        return self.is_displayed(self.ERROR_MESSAGE)
    
    def is_success_displayed(self) -> bool:
        """
        Check if success message is displayed
        
        Returns:
            True if success displayed
        """
        return self.is_displayed(self.SUCCESS_MESSAGE)
    
    def login(self, username: str, password: str, remember_me: bool = False):
        """
        Perform complete login action
        
        Args:
            username: Username
            password: Password
            remember_me: Check remember me checkbox
        """
        logger.info(f"Logging in as: {username}")
        self.enter_username(username)
        self.enter_password(password)
        
        if remember_me:
            self.check_remember_me()
        
        self.click_login()
        logger.info("Login action completed")
    
    def is_login_button_enabled(self) -> bool:
        """
        Check if login button is enabled
        
        Returns:
            True if enabled
        """
        return self.is_enabled(self.LOGIN_BUTTON)
