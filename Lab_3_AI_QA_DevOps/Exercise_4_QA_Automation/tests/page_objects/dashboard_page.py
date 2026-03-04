"""
Dashboard Page Object Model
"""
from selenium.webdriver.common.by import By
from tests.page_objects.base_page import BasePage
from typing import List
import logging

logger = logging.getLogger(__name__)


class DashboardPage(BasePage):
    """Page Object for Dashboard page"""
    
    # Locators
    WELCOME_MESSAGE = (By.CLASS_NAME, "welcome-message")
    USER_PROFILE = (By.ID, "user-profile")
    LOGOUT_BUTTON = (By.ID, "logout-button")
    MENU_ITEMS = (By.CLASS_NAME, "menu-item")
    SEARCH_INPUT = (By.ID, "search")
    SEARCH_BUTTON = (By.ID, "search-button")
    NOTIFICATIONS = (By.CLASS_NAME, "notification")
    NOTIFICATION_BADGE = (By.CLASS_NAME, "notification-badge")
    SETTINGS_LINK = (By.ID, "settings-link")
    HELP_LINK = (By.ID, "help-link")
    
    # Dashboard widgets
    WIDGET_CONTAINER = (By.CLASS_NAME, "widget-container")
    STATS_WIDGET = (By.ID, "stats-widget")
    CHART_WIDGET = (By.ID, "chart-widget")
    ACTIVITY_WIDGET = (By.ID, "activity-widget")
    
    def __init__(self, driver):
        """Initialize Dashboard page"""
        super().__init__(driver)
        self.url = "/dashboard"
    
    def navigate(self):
        """Navigate to dashboard page"""
        self.driver.get(f"{self.driver.base_url}{self.url}")
        logger.info(f"Navigated to dashboard page: {self.url}")
    
    def get_welcome_message(self) -> str:
        """
        Get welcome message text
        
        Returns:
            Welcome message
        """
        message = self.get_text(self.WELCOME_MESSAGE)
        logger.info(f"Welcome message: {message}")
        return message
    
    def is_user_logged_in(self) -> bool:
        """
        Check if user is logged in
        
        Returns:
            True if logged in
        """
        return self.is_displayed(self.USER_PROFILE)
    
    def click_logout(self):
        """Click logout button"""
        self.click(self.LOGOUT_BUTTON)
        logger.info("Clicked logout button")
    
    def get_menu_items(self) -> List[str]:
        """
        Get all menu item texts
        
        Returns:
            List of menu item texts
        """
        elements = self.find_elements(self.MENU_ITEMS)
        items = [element.text for element in elements]
        logger.info(f"Menu items: {items}")
        return items
    
    def click_menu_item(self, item_text: str):
        """
        Click menu item by text
        
        Args:
            item_text: Text of menu item to click
        """
        elements = self.find_elements(self.MENU_ITEMS)
        for element in elements:
            if element.text == item_text:
                element.click()
                logger.info(f"Clicked menu item: {item_text}")
                return
        raise ValueError(f"Menu item not found: {item_text}")
    
    def search(self, query: str):
        """
        Perform search
        
        Args:
            query: Search query
        """
        self.enter_text(self.SEARCH_INPUT, query)
        self.click(self.SEARCH_BUTTON)
        logger.info(f"Searched for: {query}")
    
    def get_notification_count(self) -> int:
        """
        Get number of notifications
        
        Returns:
            Notification count
        """
        try:
            badge_text = self.get_text(self.NOTIFICATION_BADGE)
            count = int(badge_text)
            logger.info(f"Notification count: {count}")
            return count
        except (ValueError, Exception):
            return 0
    
    def get_notifications(self) -> List[str]:
        """
        Get all notification texts
        
        Returns:
            List of notification texts
        """
        elements = self.find_elements(self.NOTIFICATIONS)
        notifications = [element.text for element in elements]
        logger.info(f"Notifications: {notifications}")
        return notifications
    
    def click_settings(self):
        """Click settings link"""
        self.click(self.SETTINGS_LINK)
        logger.info("Clicked settings")
    
    def click_help(self):
        """Click help link"""
        self.click(self.HELP_LINK)
        logger.info("Clicked help")
    
    def is_widget_displayed(self, widget_id: str) -> bool:
        """
        Check if widget is displayed
        
        Args:
            widget_id: Widget ID
            
        Returns:
            True if displayed
        """
        locator = (By.ID, widget_id)
        return self.is_displayed(locator)
    
    def get_stats_widget_data(self) -> dict:
        """
        Get data from stats widget
        
        Returns:
            Dictionary of stats
        """
        stats = {}
        widget = self.find_element(self.STATS_WIDGET)
        stat_items = widget.find_elements(By.CLASS_NAME, "stat-item")
        
        for item in stat_items:
            label = item.find_element(By.CLASS_NAME, "stat-label").text
            value = item.find_element(By.CLASS_NAME, "stat-value").text
            stats[label] = value
        
        logger.info(f"Stats widget data: {stats}")
        return stats
    
    def wait_for_dashboard_load(self, timeout: int = 10):
        """
        Wait for dashboard to fully load
        
        Args:
            timeout: Timeout in seconds
        """
        self.wait_for_element_visible(self.WELCOME_MESSAGE, timeout)
        self.wait_for_element_visible(self.USER_PROFILE, timeout)
        logger.info("Dashboard loaded")
