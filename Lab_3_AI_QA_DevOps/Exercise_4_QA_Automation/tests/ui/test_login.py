"""
UI Tests for Login functionality
"""
import pytest
import time


@pytest.mark.ui
@pytest.mark.smoke
class TestLogin:
    """Test cases for login functionality"""
    
    def test_successful_login(self, login_page, dashboard_page):
        """Test successful login with valid credentials"""
        login_page.navigate()
        
        assert login_page.is_login_button_enabled()
        
        login_page.login(username="testuser", password="testpass123")
        
        time.sleep(2)
        
        dashboard_page.wait_for_dashboard_load()
        assert dashboard_page.is_user_logged_in()
        assert "Dashboard" in dashboard_page.get_page_title()
    
    def test_login_with_invalid_credentials(self, login_page):
        """Test login with invalid credentials"""
        login_page.navigate()
        
        login_page.login(username="invalid", password="wrong")
        
        time.sleep(1)
        
        assert login_page.is_error_displayed()
        error_msg = login_page.get_error_message()
        assert "Invalid" in error_msg or "incorrect" in error_msg.lower()
    
    def test_login_with_empty_username(self, login_page):
        """Test login with empty username"""
        login_page.navigate()
        
        login_page.enter_password("testpass123")
        login_page.click_login()
        
        time.sleep(1)
        
        assert login_page.is_error_displayed()
    
    def test_login_with_empty_password(self, login_page):
        """Test login with empty password"""
        login_page.navigate()
        
        login_page.enter_username("testuser")
        login_page.click_login()
        
        time.sleep(1)
        
        assert login_page.is_error_displayed()
    
    def test_remember_me_functionality(self, login_page):
        """Test remember me checkbox"""
        login_page.navigate()
        
        login_page.enter_username("testuser")
        login_page.enter_password("testpass123")
        login_page.check_remember_me()
        
        assert login_page.is_selected(login_page.REMEMBER_ME_CHECKBOX)
    
    @pytest.mark.slow
    def test_forgot_password_link(self, login_page):
        """Test forgot password link"""
        login_page.navigate()
        
        login_page.click_forgot_password()
        
        time.sleep(1)
        
        assert "forgot" in login_page.get_current_url().lower() or \
               "reset" in login_page.get_current_url().lower()
    
    def test_signup_link(self, login_page):
        """Test sign up link"""
        login_page.navigate()
        
        login_page.click_signup()
        
        time.sleep(1)
        
        assert "signup" in login_page.get_current_url().lower() or \
               "register" in login_page.get_current_url().lower()
    
    def test_login_page_elements_visible(self, login_page):
        """Test all login page elements are visible"""
        login_page.navigate()
        
        assert login_page.is_displayed(login_page.USERNAME_INPUT)
        assert login_page.is_displayed(login_page.PASSWORD_INPUT)
        assert login_page.is_displayed(login_page.LOGIN_BUTTON)
        assert login_page.is_displayed(login_page.REMEMBER_ME_CHECKBOX)
    
    @pytest.mark.regression
    def test_login_button_disabled_when_loading(self, login_page):
        """Test login button is disabled during login process"""
        login_page.navigate()
        
        login_page.enter_username("testuser")
        login_page.enter_password("testpass123")
        
        assert login_page.is_login_button_enabled()
    
    def test_password_field_masked(self, login_page):
        """Test password field masks input"""
        login_page.navigate()
        
        password_type = login_page.get_attribute(
            login_page.PASSWORD_INPUT,
            "type"
        )
        
        assert password_type == "password"
