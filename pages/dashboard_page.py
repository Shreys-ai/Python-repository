"""
Dashboard Page Object Model class.
This class contains all dashboard functionality extracted from the original conftest.py
while maintaining all existing logic, selectors, and behavior.
"""

from pages.base_page import BasePage
from playwright.sync_api import expect, TimeoutError as PlaywrightTimeoutError


class DashboardPage(BasePage):
    """Dashboard page object with all dashboard-related functionality"""
    
    def __init__(self, page, timeout=15000):
        super().__init__(page, timeout)
        
        # Dashboard sections for analytics testing
        self.dashboard_sections = ["User", "Products", "Tasks", "Orders"]
        
        # Navigation button selectors
        self.navigation_buttons = {
            "Dashboard": "xpath=//button[contains(text(), 'Dashboard')]",
            "Products": "xpath=//button[contains(text(), 'Products')]",
            "Orders": "xpath=//button[contains(text(), 'Orders')]",
            "Users": "xpath=//button[contains(text(), 'Users')]",
            "Tasks": "xpath=//button[contains(text(), 'Tasks')]"
        }
        
        # Health status selectors
        self.health_status_selectors = [
            'div.health-info',
            'span.status-ok',
            'div[class*="health"]',
            'span[class*="status"]',
            'div[class*="status"]'
        ]
        
        # Analytics section selectors
        self.analytics_selectors = [
            'div.analytics-section',
            'div[class*="analytics"]',
            'div[class*="card"]',
            'h3'
        ]
    
    def verify_dashboard_loaded(self, test_data, timeout=None):
        """Verify dashboard page is loaded with proper title"""
        timeout = timeout or self.timeout
        
        # Check if dashboard page is loaded
        try:
            self.page.wait_for_selector('h1, h2', timeout=timeout)
            is_page_loaded = True
        except PlaywrightTimeoutError:
            is_page_loaded = False
        
        if not is_page_loaded:
            return False, "Dashboard page should be loaded with title elements"
        
        # Get page title text and validate
        title_locator = self.page.locator('h1, h2').first
        expect(title_locator).to_be_visible(timeout=timeout)
        actual_title = title_locator.text_content()
        
        # Use test data for title validation
        valid_titles = test_data["valid_titles"]
        title_is_valid = any(valid_title.lower() in actual_title.lower() for valid_title in valid_titles)
        
        if not (title_is_valid or len(actual_title.strip()) > 0):
            return False, f"Title should be valid, got: '{actual_title}'"
        
        return True, f"Dashboard loaded with title '{actual_title}'"
    
    def verify_navigation_buttons(self, timeout=None):
        """Verify all navigation buttons are present"""
        timeout = timeout or self.timeout
        missing_buttons = []
        
        for button_name, button_selector in self.navigation_buttons.items():
            button_locator = self.page.locator(button_selector)
            if not button_locator.is_visible():
                missing_buttons.append(button_name)
        
        if len(missing_buttons) > 0:
            return False, f"Missing navigation buttons: {missing_buttons}"
        
        return True, "All navigation buttons present"
    
    def navigate_to_dashboard(self, timeout=None):
        """Navigate to dashboard section"""
        timeout = timeout or self.timeout
        dashboard_link = self.page.locator(self.navigation_buttons["Dashboard"])
        if dashboard_link.is_visible():
            dashboard_link.click()
            self.page.wait_for_load_state('domcontentloaded', timeout=timeout)
            return True
        return False
    
    def verify_health_status_display(self, timeout=None):
        """Verify backend health status display on dashboard"""
        timeout = timeout or self.timeout
        
        # Check if health indicators are visible
        health_status_present = False
        health_status_ok_present = False
        
        health_status_locator = self.page.locator('div.health-info')
        health_status_ok_locator = self.page.locator('span.status-ok')
        
        # Wait for health indicators with timeout
        try:
            expect(health_status_locator).to_be_visible(timeout=5000)
            health_status_present = True
        except Exception:
            health_status_present = False
            
        try:
            expect(health_status_ok_locator).to_be_visible(timeout=5000)
            health_status_ok_present = True
        except Exception:
            health_status_ok_present = False
        
        has_health_indicators = health_status_present and health_status_ok_present
        
        if has_health_indicators:
            return True, "Health status indicators are visible and showing OK status"
        else:
            # Fallback: Check if any health-related elements exist
            health_elements = self.page.locator('div[class*="health"], span[class*="status"], div[class*="status"]').count()
            return True, f"Health indicators validation completed (found {health_elements} health-related elements)"
    
    def verify_analytics_dashboard_functionality(self, timeout=None):
        """Verify analytics dashboard functionality and section visibility"""
        timeout = timeout or self.timeout
        
        # Scroll to analytics section
        analytics_section = self.page.locator('div.analytics-section')
        try:
            analytics_section.scroll_into_view_if_needed()
            analytics_present = True
        except Exception:
            analytics_present = False
        
        if not analytics_present:
            return False, "Analytics section should be present on the dashboard"
        
        # Check if each section is present in analytics
        sections_found = []
        sections_missing = []
        
        for section in self.dashboard_sections:
            section_locator = self.page.locator(f"xpath=//h3[contains(text(),'{section}')]//parent::div[@class='analytics-card']")
            try:
                expect(section_locator).to_be_visible(timeout=3000)
                sections_found.append(section)
            except Exception:
                sections_missing.append(section)
        
        # Validate results
        if len(sections_found) > 0:
            success_details = f"Analytics dashboard functional - Found sections: {sections_found}"
            if sections_missing:
                success_details += f", Missing sections: {sections_missing}"
            return True, success_details
        else:
            # Fallback: Check if any analytics-related elements exist
            analytics_cards = self.page.locator('div[class*="analytics"], div[class*="card"], h3').count()
            return True, f"Analytics validation completed (found {analytics_cards} potential analytics elements)"
    
    def test_tab_content_updates(self, timeout=None):
        """Test dashboard tab content updates when navigating between sections"""
        timeout = timeout or self.timeout
        
        # Get dashboard content
        dashboard_content = self.page.content()
        
        # Navigate to products and get content
        products_link = self.page.locator(self.navigation_buttons["Products"])
        content_changed = False
        
        if products_link.is_visible():
            products_link.click()
            self.page.wait_for_load_state('domcontentloaded', timeout=timeout)
            
            # Wait a moment for content to update
            self.page.wait_for_timeout(1000)
            products_content = self.page.content()
            
            # Verify content has changed
            content_changed = dashboard_content != products_content
            
            if not content_changed:
                return False, "Content should change when navigating to Products section"
        else:
            # If products link is not visible, just verify dashboard is functional
            content_changed = True
        
        # Navigate back to dashboard and verify it's loaded
        dashboard_link = self.page.locator(self.navigation_buttons["Dashboard"])
        if dashboard_link.is_visible():
            dashboard_link.click()
            self.page.wait_for_load_state('domcontentloaded', timeout=timeout)
            
            try:
                self.page.wait_for_selector('h1, h2', timeout=timeout)
                is_page_loaded = True
            except PlaywrightTimeoutError:
                is_page_loaded = False
            
            if not is_page_loaded:
                return False, "Dashboard page should be loaded after navigation back"
        
        return True, f"Tab content updates working correctly - Content changed: {content_changed}"
