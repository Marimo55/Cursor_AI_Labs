"""
UI Tests for Dashboard functionality
"""
import pytest
import time


@pytest.mark.ui
class TestDashboard:
    """Test cases for dashboard functionality"""
    
    @pytest.mark.smoke
    def test_dashboard_loads_after_login(self, authenticated_user, dashboard_page):
        """Test dashboard loads successfully after login"""
        dashboard_page.navigate()
        dashboard_page.wait_for_dashboard_load()
        
        assert dashboard_page.is_user_logged_in()
        assert "Dashboard" in dashboard_page.get_page_title()
    
    def test_welcome_message_displayed(self, authenticated_user, dashboard_page):
        """Test welcome message is displayed"""
        dashboard_page.navigate()
        
        welcome_msg = dashboard_page.get_welcome_message()
        assert welcome_msg
        assert "Welcome" in welcome_msg or "Hello" in welcome_msg
    
    def test_logout_functionality(self, authenticated_user, dashboard_page, login_page):
        """Test logout functionality"""
        dashboard_page.navigate()
        
        dashboard_page.click_logout()
        time.sleep(1)
        
        assert "login" in login_page.get_current_url().lower()
    
    def test_menu_items_displayed(self, authenticated_user, dashboard_page):
        """Test menu items are displayed"""
        dashboard_page.navigate()
        
        menu_items = dashboard_page.get_menu_items()
        assert len(menu_items) > 0
    
    def test_search_functionality(self, authenticated_user, dashboard_page):
        """Test search functionality"""
        dashboard_page.navigate()
        
        dashboard_page.search("test query")
        time.sleep(1)
        
        current_url = dashboard_page.get_current_url()
        assert "search" in current_url.lower() or "query" in current_url.lower()
    
    @pytest.mark.regression
    def test_notifications_displayed(self, authenticated_user, dashboard_page):
        """Test notifications are displayed"""
        dashboard_page.navigate()
        
        notification_count = dashboard_page.get_notification_count()
        assert notification_count >= 0
    
    def test_settings_link(self, authenticated_user, dashboard_page):
        """Test settings link navigation"""
        dashboard_page.navigate()
        
        dashboard_page.click_settings()
        time.sleep(1)
        
        assert "settings" in dashboard_page.get_current_url().lower()
    
    def test_help_link(self, authenticated_user, dashboard_page):
        """Test help link navigation"""
        dashboard_page.navigate()
        
        dashboard_page.click_help()
        time.sleep(1)
        
        assert "help" in dashboard_page.get_current_url().lower()
    
    def test_widgets_displayed(self, authenticated_user, dashboard_page):
        """Test dashboard widgets are displayed"""
        dashboard_page.navigate()
        
        assert dashboard_page.is_widget_displayed("stats-widget")
        assert dashboard_page.is_widget_displayed("chart-widget")
        assert dashboard_page.is_widget_displayed("activity-widget")
    
    @pytest.mark.slow
    def test_stats_widget_data(self, authenticated_user, dashboard_page):
        """Test stats widget displays data"""
        dashboard_page.navigate()
        
        stats = dashboard_page.get_stats_widget_data()
        assert len(stats) > 0
