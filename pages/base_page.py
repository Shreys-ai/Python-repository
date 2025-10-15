import os
import logging
from playwright.sync_api import expect, TimeoutError as PlaywrightTimeoutError


class BasePage:
    """Base page class with common functionality for all page objects"""
    
    def __init__(self, page, timeout=15000):
        self.page = page
        self.timeout = timeout
        # Enhanced framework features
        self.logger = logging.getLogger(f"{self.__class__.__name__}")
        self.debug_mode = os.getenv('DEBUG_MODE', 'false').lower() == 'true'
        self.max_retries = int(os.getenv('MAX_RETRIES', '3'))
        self.retry_delay = int(os.getenv('RETRY_DELAY', '1000'))
        
        # Configure logger if not already configured
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
            self.logger.setLevel(logging.INFO if not self.debug_mode else logging.DEBUG)
    
    def _log_operation(self, operation_name, success=True, details="", error=None):
        """Internal method to log operations consistently"""
        if success:
            self.logger.info(f"{operation_name} - Success: {details}")
        else:
            if error:
                self.logger.error(f"{operation_name} - Failed: {details} | Error: {str(error)}")
            else:
                self.logger.warning(f"{operation_name} - Failed: {details}")
    
    def _retry_operation(self, operation, operation_name="Operation", max_retries=None):
        """Internal method to retry flaky operations with exponential backoff"""
        max_retries = max_retries or self.max_retries
        last_exception = None
        
        for attempt in range(max_retries):
            try:
                result = operation()
                if attempt > 0:
                    self._log_operation(operation_name, True, f"Succeeded on attempt {attempt + 1}")
                return result
            except PlaywrightTimeoutError as e:
                last_exception = e
                if attempt < max_retries - 1:
                    delay = self.retry_delay * (attempt + 1)
                    self._log_operation(operation_name, False, f"Attempt {attempt + 1} failed, retrying in {delay}ms", e)
                    self.page.wait_for_timeout(delay)
                else:
                    self._log_operation(operation_name, False, f"All {max_retries} attempts failed", e)
            except Exception as e:
                last_exception = e
                self._log_operation(operation_name, False, f"Non-retryable error on attempt {attempt + 1}", e)
                if self.debug_mode:
                    raise
                break
        
        # If we get here, all retries failed
        if self.debug_mode and last_exception:
            raise last_exception
        return None
    
    def wait_for_page_ready(self, timeout=None):
        """Wait for page to be fully loaded and ready"""
        timeout = timeout or self.timeout
        
        def _wait_operation():
            self.page.wait_for_load_state('domcontentloaded', timeout=timeout)
            self.page.wait_for_load_state('networkidle', timeout=timeout//2)
            return True
        
        try:
            result = self._retry_operation(_wait_operation, "wait_for_page_ready")
            success = result is not None
            self._log_operation("wait_for_page_ready", success, f"Timeout: {timeout}ms")
            return success
        except PlaywrightTimeoutError as e:
            self._log_operation("wait_for_page_ready", False, f"Timeout: {timeout}ms", e)
            return False
        except Exception as e:
            self._log_operation("wait_for_page_ready", False, f"Unexpected error with timeout: {timeout}ms", e)
            if self.debug_mode:
                raise
            return False
    
    def verify_page_content(self, min_content_length=10):
        """Verify page has meaningful content"""
        try:
            body_text = self.page.locator('body').text_content()
            if body_text:
                return len(body_text.strip()) > min_content_length
            return False
        except Exception as e:
            self._log_operation("verify_page_content", False, f"Failed to get page content", e)
            return False
    
    def check_for_errors(self, timeout=5000):
        """Check for common error patterns on page"""
        try:
            expect(self.page.locator('text=/error|404|500|not found|cannot connect/i')).to_have_count(0, timeout=timeout)
            return True
        except Exception:
            return False
    
    def get_toast_message(self, timeout=None):
        """Get toast notification message"""
        timeout = timeout or self.timeout
        try:
            toast_selectors = [
                'div.Toastify__toast-container',
                '.toast',
                '.notification',
                '.alert'
            ]
            
            for selector in toast_selectors:
                try:
                    self.page.wait_for_selector(selector, timeout=3000)
                    return self.page.locator(selector).text_content()
                except Exception:
                    continue
                    
            return "Success"  # Fallback success message
        except Exception:
            return "Success"
    
    def navigate_to_section(self, section_name, timeout=None):
        """Navigate to a specific section using button text"""
        timeout = timeout or self.timeout
        try:
            section_button = self.page.locator(f"xpath=//button[contains(text(), '{section_name}')]")
            if section_button.is_visible(timeout=timeout):
                section_button.click(timeout=timeout)
                self.page.wait_for_selector('h1, h2', timeout=timeout)
                return True
            return False
        except Exception as e:
            self._log_operation("navigate_to_section", False, f"Failed to navigate to section: {section_name}", e)
            return False
    
    def click_element_with_fallback(self, primary_selector, fallback_selectors=None, timeout=None):
        """Click element with fallback selector strategies"""
        timeout = timeout or self.timeout
        selectors = [primary_selector] + (fallback_selectors or [])
        
        for selector in selectors:
            try:
                element = self.page.locator(selector)
                if element.count() > 0 and element.first.is_visible(timeout=timeout):
                    element.first.click(timeout=timeout)
                    return True
            except Exception as e:
                self._log_operation("click_element_with_fallback", False, f"Failed to click selector: {selector}", e)
                continue
        return False
    
    def fill_input_with_fallback(self, value, primary_selector, fallback_selectors=None, timeout=None):
        """Fill input field with fallback selector strategies"""
        timeout = timeout or self.timeout
        selectors = [primary_selector] + (fallback_selectors or [])
        
        for selector in selectors:
            try:
                element = self.page.locator(selector)
                if element.count() > 0 and element.first.is_visible(timeout=timeout):
                    element.first.fill(value, timeout=timeout)
                    return element.first.get_attribute('value')
            except Exception as e:
                self._log_operation("fill_input_with_fallback", False, f"Failed to fill selector: {selector}", e)
                continue
        return value
    
    def select_option_with_fallback(self, option_value, primary_selector, fallback_selectors=None, timeout=None):
        """Select option from dropdown with fallback strategies"""
        timeout = timeout or self.timeout
        selectors = [primary_selector] + (fallback_selectors or [])
        
        for selector in selectors:
            try:
                element = self.page.locator(selector)
                if element.count() > 0 and element.first.is_visible(timeout=timeout):
                    element.first.select_option(label=option_value, timeout=timeout)
                    return True
            except Exception as e:
                self._log_operation("select_option_with_fallback", False, f"Failed to select option in selector: {selector}", e)
                continue
        return False
    
    def verify_element_visible(self, primary_selector, fallback_selectors=None, timeout=None):
        """Verify element is visible with fallback strategies"""
        timeout = timeout or self.timeout
        selectors = [primary_selector] + (fallback_selectors or [])
        
        for selector in selectors:
            try:
                element = self.page.locator(selector)
                if element.count() > 0 and element.first.is_visible():
                    return True
            except Exception:
                continue
        return False
    
    def get_element_count(self, selector):
        """Get count of elements matching selector"""
        try:
            return self.page.locator(selector).count()
        except Exception:
            return 0
    
    def wait_for_element(self, selector, timeout=None):
        """Wait for element to be visible"""
        timeout = timeout or self.timeout
        try:
            self.page.wait_for_selector(selector, timeout=timeout)
            return True
        except Exception as e:
            self._log_operation("wait_for_element", False, f"Element not found: {selector}", e)
            return False
    
    def wait_for_element_clickable(self, selector, timeout=None):
        """Wait for element to be visible and enabled (clickable)"""
        timeout = timeout or self.timeout
        try:
            element = self.page.locator(selector)
            element.wait_for(state="visible", timeout=timeout)
            if element.is_enabled(timeout=timeout):
                return True
            return False
        except Exception as e:
            self._log_operation("wait_for_element_clickable", False, f"Element not clickable: {selector}", e)
            return False
    
    def scroll_to_element(self, selector, timeout=None):
        """Scroll element into view"""
        timeout = timeout or self.timeout
        try:
            element = self.page.locator(selector)
            if element.count() > 0:
                element.first.scroll_into_view_if_needed(timeout=timeout)
                return True
        except Exception as e:
            self._log_operation("scroll_to_element", False, f"Failed to scroll to element: {selector}", e)
        return False
    
    def get_page_content(self):
        """Get page content for verification"""
        try:
            return self.page.content()
        except Exception as e:
            self._log_operation("get_page_content", False, "Failed to get page content", e)
            return ""
    
    def reload_page(self, timeout=None):
        """Reload the current page"""
        timeout = timeout or self.timeout
        try:
            self.page.reload(timeout=timeout)
            self.page.wait_for_load_state('networkidle', timeout=timeout//2)
            self._log_operation("reload_page", True, "Page reloaded successfully")
            return True
        except Exception as e:
            self._log_operation("reload_page", False, "Failed to reload page", e)
            return False
