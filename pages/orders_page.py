"""
Orders Page Object Model class.
This class contains all order management functionality migrated from TestNG framework
while maintaining the same locators and behavior patterns.
"""

from pages.base_page import BasePage
from playwright.sync_api import expect


class OrdersPage(BasePage):
    """Orders page object with all order-related functionality"""
    
    def __init__(self, page, timeout=15000):
        super().__init__(page, timeout)
        
        # Page Elements - Using same locator strategies as TestNG
        self.create_order_title_selectors = [
            "xpath=//h2[contains(text(), 'Create New Order')]",
            "h2:has-text('Create New Order')",
            "h2[class*='order']"
        ]
        
        self.user_dropdown_selectors = [
            "xpath=//option[text()='Select User']//parent::select",
            "select:has(option:text('Select User'))",
            "select[name*='user']"
        ]
        
        self.product_dropdown_selectors = [
            "xpath=//option[text()='Select Product']//parent::select",
            "select:has(option:text('Select Product'))",
            "select[name*='product']"
        ]
        
        self.quantity_input_selectors = [
            "xpath=//input[@type='number' or @name='quantity']",
            "input[type='number']",
            "input[name='quantity']"
        ]
        
        self.create_order_button_selectors = [
            "xpath=//button[contains(text(), 'Create Order')]",
            "button:has-text('Create Order')",
            "button[type='submit']"
        ]
        
        self.orders_counter_selectors = [
            "xpath=//div[@class='orders-section']//h2",
            "div.orders-section h2",
            "h2:has-text('Orders')"
        ]
        
        self.order_items_selectors = [
            "xpath=//div[contains(@class, 'order-item') or contains(@class, 'order')]",
            "div[class*='order-item']",
            "div[class*='order']"
        ]
        
        self.success_notification_selectors = [
            "xpath=//div[contains(@class, 'notification') or contains(@class, 'toast') or contains(@class, 'alert')]",
            "div[class*='notification']",
            "div[class*='toast']",
            "div[class*='alert']"
        ]
        
        self.insufficient_stock_error_selectors = [
            "xpath=//div[text()='Error: Insufficient stock']",
            "div:has-text('Error: Insufficient stock')",
            "div:has-text('Insufficient stock')"
        ]
    
    def navigate_to_orders_page(self, timeout=None):
        """Navigate to orders page and wait for it to load"""
        timeout = timeout or self.timeout
        try:
            orders_link = self.page.locator("xpath=//button[contains(text(), 'Orders')]")
            expect(orders_link).to_be_visible(timeout=timeout)
            orders_link.click()
            self.page.wait_for_selector('h1, h2', timeout=timeout)
            return True
        except Exception as e:
            # Fallback: Try alternative navigation methods
            alt_orders_link = self.page.locator('a[href*="orders"], button[data-testid*="orders"]')
            if alt_orders_link.count() > 0:
                alt_orders_link.first.click()
                self.page.wait_for_load_state('domcontentloaded', timeout=timeout)
                return True
            else:
                raise Exception(f"Could not navigate to orders page: {str(e)}")
    
    def is_page_loaded(self, timeout=None):
        """Check if orders page is loaded"""
        timeout = timeout or self.timeout
        try:
            for selector in self.create_order_title_selectors:
                try:
                    self.page.wait_for_selector(selector, timeout=timeout)
                    return True
                except Exception:
                    continue
            return False
        except Exception:
            return False
    
    def is_create_order_form_visible(self, timeout=None):
        """Check if create order form is visible with all elements"""
        timeout = timeout or self.timeout
        try:
            # Check if all form elements are visible
            title_visible = self.verify_element_visible(self.create_order_title_selectors[0], self.create_order_title_selectors[1:])
            user_dropdown_visible = self.verify_element_visible(self.user_dropdown_selectors[0], self.user_dropdown_selectors[1:])
            product_dropdown_visible = self.verify_element_visible(self.product_dropdown_selectors[0], self.product_dropdown_selectors[1:])
            quantity_input_visible = self.verify_element_visible(self.quantity_input_selectors[0], self.quantity_input_selectors[1:])
            create_button_visible = self.verify_element_visible(self.create_order_button_selectors[0], self.create_order_button_selectors[1:])
            
            return title_visible and user_dropdown_visible and product_dropdown_visible and quantity_input_visible and create_button_visible
        except Exception:
            return False
    
    def select_user(self, user_name, timeout=None):
        """Select user from dropdown"""
        timeout = timeout or self.timeout
        try:
            for selector in self.user_dropdown_selectors:
                try:
                    dropdown = self.page.locator(selector)
                    if dropdown.count() > 0:
                        dropdown.first.select_option(label=user_name)
                        return self
                except Exception:
                    continue
            return self
        except Exception:
            return self
    
    def select_product(self, product_name, timeout=None):
        """Select product from dropdown"""
        timeout = timeout or self.timeout
        try:
            # First try to click the dropdown
            for selector in self.product_dropdown_selectors:
                try:
                    dropdown = self.page.locator(selector)
                    if dropdown.count() > 0:
                        dropdown.first.click()
                        break
                except Exception:
                    continue
            
            # Then select the specific product option
            product_option_selector = f"xpath=//option[text()='Select Product']//parent::select//option[contains(text(),'{product_name}')]"
            try:
                self.page.locator(product_option_selector).click()
            except Exception:
                # Fallback: Try selecting by label
                for selector in self.product_dropdown_selectors:
                    try:
                        dropdown = self.page.locator(selector)
                        if dropdown.count() > 0:
                            dropdown.first.select_option(label=product_name)
                            break
                    except Exception:
                        continue
            return self
        except Exception:
            return self
    
    def enter_quantity(self, quantity, timeout=None):
        """Enter quantity in the input field"""
        timeout = timeout or self.timeout
        try:
            for selector in self.quantity_input_selectors:
                try:
                    quantity_input = self.page.locator(selector)
                    if quantity_input.count() > 0:
                        quantity_input.first.fill(quantity)
                        return self
                except Exception:
                    continue
            return self
        except Exception:
            return self
    
    def click_create_order(self, timeout=None):
        """Click the create order button"""
        timeout = timeout or self.timeout
        try:
            for selector in self.create_order_button_selectors:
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
    
    def create_order(self, user_name, product_name, quantity, timeout=None):
        """Create order with given details"""
        timeout = timeout or self.timeout
        try:
            self.select_user(user_name)
            self.select_product(product_name)
            self.enter_quantity(quantity)
            self.click_create_order()
            return self
        except Exception:
            return self
    
    def get_orders_count(self, timeout=None):
        """Get the current count of orders"""
        timeout = timeout or self.timeout
        try:
            for selector in self.orders_counter_selectors:
                try:
                    counter_element = self.page.locator(selector)
                    if counter_element.count() > 0:
                        counter_text = counter_element.first.text_content()
                        # Extract number from text like "Orders (2)"
                        import re
                        numbers = re.findall(r'\d+', counter_text)
                        if numbers:
                            return int(numbers[0])
                        return 0
                except Exception:
                    continue
            return 0
        except Exception:
            return 0
    
    def is_order_created_successfully(self, timeout=None):
        """Check if order was created successfully by looking for success notification"""
        timeout = timeout or self.timeout
        try:
            for selector in self.success_notification_selectors:
                try:
                    notification = self.page.locator(selector)
                    if notification.count() > 0 and notification.first.is_visible():
                        return True
                except Exception:
                    continue
            return False
        except Exception:
            return False
    
    def clear_form(self, timeout=None):
        """Clear the order form"""
        timeout = timeout or self.timeout
        try:
            # Reset user dropdown
            for selector in self.user_dropdown_selectors:
                try:
                    dropdown = self.page.locator(selector)
                    if dropdown.count() > 0:
                        dropdown.first.select_option(label="Select User")
                        break
                except Exception:
                    continue
            
            # Reset product dropdown
            for selector in self.product_dropdown_selectors:
                try:
                    dropdown = self.page.locator(selector)
                    if dropdown.count() > 0:
                        dropdown.first.select_option(label="Select Product")
                        break
                except Exception:
                    continue
            
            # Reset quantity to 1
            for selector in self.quantity_input_selectors:
                try:
                    quantity_input = self.page.locator(selector)
                    if quantity_input.count() > 0:
                        quantity_input.first.fill("1")
                        break
                except Exception:
                    continue
            
            return self
        except Exception:
            return self
    
    def get_available_users(self, timeout=None):
        """Get list of available users from dropdown"""
        timeout = timeout or self.timeout
        try:
            for selector in self.user_dropdown_selectors:
                try:
                    dropdown = self.page.locator(selector)
                    if dropdown.count() > 0:
                        options = dropdown.locator('option').all()
                        users = []
                        for option in options:
                            text = option.text_content()
                            if text and text != "Select User":
                                users.append(text)
                        return users
                except Exception:
                    continue
            return []
        except Exception:
            return []
    
    def get_available_products(self, timeout=None):
        """Get list of available products from dropdown"""
        timeout = timeout or self.timeout
        try:
            for selector in self.product_dropdown_selectors:
                try:
                    dropdown = self.page.locator(selector)
                    if dropdown.count() > 0:
                        options = dropdown.locator('option').all()
                        products = []
                        for option in options:
                            text = option.text_content()
                            if text and text != "Select Product":
                                products.append(text)
                        return products
                except Exception:
                    continue
            return []
        except Exception:
            return []
    
    def insufficient_stock_notification_visible(self, timeout=None):
        """Check if insufficient stock error message is visible"""
        timeout = timeout or self.timeout
        try:
            for selector in self.insufficient_stock_error_selectors:
                try:
                    error_message = self.page.locator(selector)
                    if error_message.count() > 0 and error_message.first.is_visible():
                        return True
                except Exception:
                    continue
            return False
        except Exception:
            return False
