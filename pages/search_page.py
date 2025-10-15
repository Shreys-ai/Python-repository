"""
Search Page Object Model class.
This class contains all search functionality migrated from TestNG framework
while maintaining the same locators and behavior patterns.
"""

from pages.base_page import BasePage
from playwright.sync_api import expect
import time


class SearchPage(BasePage):
    """Search page object with all search-related functionality"""
    
    def __init__(self, page, timeout=15000):
        super().__init__(page, timeout)
        
        # Page Elements - Using same locator strategies as TestNG
        self.search_heading_selectors = [
            "xpath=//h2[contains(text(), 'Search')]",
            "h2:has-text('Search')",
            "h2[class*='search']"
        ]
        
        self.search_input_field_selectors = [
            "xpath=//input[@placeholder='Search users, products, tasks...']",
            "input[placeholder='Search users, products, tasks...']",
            "input[placeholder*='Search']"
        ]
        
        self.search_button_selectors = [
            "xpath=//button[contains(text(), 'Search')]",
            "button:has-text('Search')",
            "button[type='submit']"
        ]
        
        self.search_results_section_selectors = [
            "xpath=//div[contains(@class, 'search-results') or contains(text(), 'Search Results')]",
            "div[class*='search-results']",
            "div:has-text('Search Results')"
        ]
        
        self.search_results_heading_selectors = [
            "xpath=//h3[contains(text(), 'Search Results for')]",
            "h3:has-text('Search Results for')",
            "h3[class*='results']"
        ]
        
        self.no_results_message_selectors = [
            "xpath=//p[contains(text(), 'No results found')]",
            "p:has-text('No results found')",
            "div:has-text('No results found')"
        ]
    
    def navigate_to_search_page(self, timeout=None):
        """Navigate to search page and wait for it to load"""
        timeout = timeout or self.timeout
        try:
            search_link = self.page.locator("xpath=//button[contains(text(), 'SEARCH')]")
            expect(search_link).to_be_visible(timeout=timeout)
            search_link.click()
            self.page.wait_for_selector('h1, h2', timeout=timeout)
            return True
        except Exception as e:
            # Fallback: Try alternative navigation methods
            alt_search_link = self.page.locator('a[href*="search"], button[data-testid*="search"]')
            if alt_search_link.count() > 0:
                alt_search_link.first.click()
                self.page.wait_for_load_state('domcontentloaded', timeout=timeout)
                return True
            else:
                raise Exception(f"Could not navigate to search page: {str(e)}")
    
    def is_page_loaded(self, timeout=None):
        """Check if search page is loaded"""
        timeout = timeout or self.timeout
        try:
            for selector in self.search_heading_selectors:
                try:
                    self.page.wait_for_selector(selector, timeout=timeout)
                    return True
                except Exception:
                    continue
            return False
        except Exception:
            return False
    
    def is_search_input_field_visible(self, timeout=None):
        """Check if search input field is visible"""
        timeout = timeout or self.timeout
        try:
            return self.verify_element_visible(self.search_input_field_selectors[0], self.search_input_field_selectors[1:])
        except Exception:
            return False
    
    def get_search_input_placeholder_text(self, timeout=None):
        """Get the placeholder text of the search input field"""
        timeout = timeout or self.timeout
        try:
            for selector in self.search_input_field_selectors:
                try:
                    input_field = self.page.locator(selector)
                    if input_field.count() > 0:
                        placeholder = input_field.first.get_attribute('placeholder')
                        return placeholder if placeholder else ""
                except Exception:
                    continue
            return ""
        except Exception:
            return ""
    
    def is_search_button_visible(self, timeout=None):
        """Check if search button is visible"""
        timeout = timeout or self.timeout
        try:
            return self.verify_element_visible(self.search_button_selectors[0], self.search_button_selectors[1:])
        except Exception:
            return False
    
    def is_search_button_clickable(self, timeout=None):
        """Check if search button is clickable"""
        timeout = timeout or self.timeout
        try:
            for selector in self.search_button_selectors:
                try:
                    button = self.page.locator(selector)
                    if button.count() > 0:
                        expect(button.first).to_be_enabled(timeout=timeout)
                        return True
                except Exception:
                    continue
            return False
        except Exception:
            return False
    
    def click_search_button(self, timeout=None):
        """Click the search button"""
        timeout = timeout or self.timeout
        try:
            for selector in self.search_button_selectors:
                try:
                    button = self.page.locator(selector)
                    if button.count() > 0:
                        button.first.click()
                        return self
                except Exception:
                    continue
            return self
        except Exception:
            return self
    
    def enter_search_text(self, search_text, timeout=None):
        """Enter text in the search input field"""
        timeout = timeout or self.timeout
        try:
            for selector in self.search_input_field_selectors:
                try:
                    input_field = self.page.locator(selector)
                    if input_field.count() > 0:
                        input_field.first.fill(search_text)
                        return self
                except Exception:
                    continue
            return self
        except Exception:
            return self
    
    def is_search_results_section_visible(self, timeout=None):
        """Check if search results section is visible"""
        timeout = timeout or self.timeout
        try:
            return self.verify_element_visible(self.search_results_section_selectors[0], self.search_results_section_selectors[1:])
        except Exception:
            return False
    
    def is_search_results_heading_displayed(self, timeout=None):
        """Check if search results heading is displayed"""
        timeout = timeout or self.timeout
        try:
            return self.verify_element_visible(self.search_results_heading_selectors[0], self.search_results_heading_selectors[1:])
        except Exception:
            return False
    
    def get_search_results_heading_text(self, timeout=None):
        """Get the text of the search results heading"""
        timeout = timeout or self.timeout
        try:
            for selector in self.search_results_heading_selectors:
                try:
                    heading = self.page.locator(selector)
                    if heading.count() > 0:
                        return heading.first.text_content()
                except Exception:
                    continue
            return ""
        except Exception:
            return ""
    
    def is_no_results_message_displayed(self, timeout=None):
        """Check if no results message is displayed"""
        timeout = timeout or self.timeout
        try:
            return self.verify_element_visible(self.no_results_message_selectors[0], self.no_results_message_selectors[1:])
        except Exception:
            return False
    
    def get_no_results_message_text(self, timeout=None):
        """Get the text of the no results message"""
        timeout = timeout or self.timeout
        try:
            for selector in self.no_results_message_selectors:
                try:
                    message = self.page.locator(selector)
                    if message.count() > 0:
                        return message.first.text_content()
                except Exception:
                    continue
            return ""
        except Exception:
            return ""
    
    def perform_search(self, search_term, timeout=None):
        """Perform search operation with given search term"""
        timeout = timeout or self.timeout
        try:
            self.enter_search_text(search_term)
            self.click_search_button()
            # Wait for search results to load
            time.sleep(2)  # Allow time for search operation
            return self
        except Exception:
            return self
    
    def verify_search_executed(self, search_term, timeout=None):
        """Verify that search was executed for the given search term"""
        timeout = timeout or self.timeout
        try:
            # Check if search results heading is displayed with the search term
            if self.is_search_results_heading_displayed():
                heading_text = self.get_search_results_heading_text()
                if search_term in heading_text:
                    return True
            
            # Alternative check - if no results message is displayed with the search term
            if self.is_no_results_message_displayed():
                message_text = self.get_no_results_message_text()
                if search_term in message_text:
                    return True
            
            return False
        except Exception:
            return False
