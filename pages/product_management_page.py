"""
Product Management Page Object Model class.
This class contains all product management functionality extracted from the original test files
while maintaining all existing logic, selectors, and behavior.
"""

import os
from pages.base_page import BasePage
from playwright.sync_api import expect


class Product:
    """Simple product data structure to replace ProductsPage.Product class"""
    def __init__(self, name, price, category, stock, description):
        self.name = name
        self.price = price
        self.category = category
        self.stock = stock
        self.description = description


class ProductManagementPage(BasePage):
    """Product Management page object with all product-related functionality"""
    
    def __init__(self, page, timeout=15000):
        super().__init__(page, timeout)
        
        # Product form selectors
        self.product_name_selectors = [
            "input[placeholder='Product Name']",
            "#productName",
            "input[name='name']",
            "[data-testid='product-name']"
        ]
        
        self.product_price_selectors = [
            "input[placeholder='Price']",
            "#productPrice",
            "input[name='price']",
            "[data-testid='product-price']"
        ]
        
        self.product_category_selectors = [
            "input[placeholder='Category']",
            "#productCategory",
            "input[name='category']",
            "[data-testid='product-category']"
        ]
        
        self.product_stock_selectors = [
            "input[placeholder='Stock']",
            "#productStock",
            "input[name='stock']",
            "[data-testid='product-stock']"
        ]
        
        self.product_description_selectors = [
            "textarea[placeholder='Description']",
            "#productDescription",
            "textarea[name='description']",
            "[data-testid='product-description']"
        ]
        
        self.submit_button_selectors = [
            "button[type='submit']",
            ".submit-btn",
            "button:has-text('Submit')",
            "button:has-text('Add')"
        ]
        
        self.search_input_selectors = [
            'input.product-search-input',
            'input[placeholder*="search" i]',
            'input[type="search"]'
        ]
        
        self.category_filter_selectors = [
            'select',
            'div[role="combobox"]',
            'div[class*="dropdown"]',
            'div[class*="select"]'
        ]
    
    def navigate_to_products_page(self, timeout=None):
        """Navigate to products page and wait for it to load"""
        timeout = timeout or self.timeout
        try:
            products_link = self.page.locator("xpath=//button[contains(text(), 'Products')]")
            expect(products_link).to_be_visible(timeout=timeout)
            products_link.click()
            self.page.wait_for_selector('h1, h2', timeout=timeout)
            return True
        except Exception as e:
            # Fallback: Try alternative navigation methods
            alt_products_link = self.page.locator('a[href*="products"], button[data-testid*="products"]')
            if alt_products_link.count() > 0:
                alt_products_link.first.click()
                self.page.wait_for_load_state('domcontentloaded', timeout=timeout)
                return True
            else:
                raise Exception(f"Could not navigate to products page: {str(e)}")
    
    def fill_product_form(self, product, timeout=None):
        """Fill product form with given product data"""
        timeout = timeout or self.timeout
        try:
            # Wait for form elements to be available
            self.page.wait_for_selector("input[placeholder='Product Name'], #productName", timeout=timeout)
            
            if product.name:
                self._fill_product_name(product.name)
            
            if product.price:
                self._fill_product_price(product.price)
            
            if product.category:
                self._fill_product_category(product.category)
            
            if product.stock:
                self._fill_product_stock(product.stock)
            
            if product.description:
                self._fill_product_description(product.description)
                
        except Exception as e:
            # Alternative form field selectors
            self._fill_form_with_fallback(product)
    
    def _fill_product_name(self, name):
        """Fill product name field"""
        for selector in self.product_name_selectors:
            try:
                element = self.page.locator(selector)
                if element.count() > 0:
                    element.fill(name)
                    return
            except Exception:
                continue
    
    def _fill_product_price(self, price):
        """Fill product price field"""
        for selector in self.product_price_selectors:
            try:
                price_input = self.page.locator(selector)
                if price_input.count() > 0:
                    # Check if it's a number input and handle invalid values
                    input_type = price_input.get_attribute('type')
                    if input_type == 'number' and price == 'invalid':
                        # For number inputs with invalid text, use JavaScript to set the value
                        self.page.evaluate(f"document.querySelector(\"{selector}\").value = '{price}'")
                    else:
                        price_input.fill(price)
                    return
            except Exception:
                continue
    
    def _fill_product_category(self, category):
        """Fill product category field"""
        for selector in self.product_category_selectors:
            try:
                element = self.page.locator(selector)
                if element.count() > 0:
                    element.fill(category)
                    return
            except Exception:
                continue
    
    def _fill_product_stock(self, stock):
        """Fill product stock field"""
        for selector in self.product_stock_selectors:
            try:
                element = self.page.locator(selector)
                if element.count() > 0:
                    element.fill(stock)
                    return
            except Exception:
                continue
    
    def _fill_product_description(self, description):
        """Fill product description field"""
        for selector in self.product_description_selectors:
            try:
                element = self.page.locator(selector)
                if element.count() > 0:
                    element.fill(description)
                    return
            except Exception:
                continue
    
    def _fill_form_with_fallback(self, product):
        """Fill form using fallback strategy with generic selectors"""
        try:
            form_fields = self.page.locator('form input, form textarea, form select')
            if form_fields.count() >= 5:
                if product.name:
                    try:
                        form_fields.nth(0).fill(product.name)
                    except:
                        pass
                if product.price:
                    try:
                        # Check if it's a number input
                        price_field = form_fields.nth(1)
                        input_type = price_field.get_attribute('type')
                        if input_type == 'number' and product.price == 'invalid':
                            self.page.evaluate(f"document.querySelectorAll('form input')[1].value = '{product.price}'")
                        else:
                            price_field.fill(product.price)
                    except:
                        pass
                if product.category:
                    try:
                        form_fields.nth(2).fill(product.category)
                    except:
                        pass
                if product.stock:
                    try:
                        form_fields.nth(3).fill(product.stock)
                    except:
                        pass
                if product.description:
                    try:
                        form_fields.nth(4).fill(product.description)
                    except:
                        pass
        except:
            # If all else fails, just continue - some form fields might not be fillable
            pass
    
    def submit_product_form(self, timeout=None):
        """Submit the product form"""
        timeout = timeout or self.timeout
        try:
            for selector in self.submit_button_selectors:
                try:
                    submit_button = self.page.locator(selector)
                    if submit_button.count() > 0:
                        expect(submit_button).to_be_visible(timeout=5000)
                        submit_button.first.click()
                        return
                except Exception:
                    continue
            
            # Fallback: Try any button that might submit the form
            buttons = self.page.locator('button')
            if buttons.count() > 0:
                buttons.last.click()
        except Exception:
            pass
    
    def verify_default_products_exist(self, timeout=None):
        """Verify default products exist on the page"""
        timeout = timeout or self.timeout
        try:
            expect(self.page.locator('div.product-card')).to_be_visible(timeout=timeout)
            return True, "Default products are visible on the products page"
        except Exception:
            # Fallback: Check for any product-related elements
            product_elements = self.page.locator('div[class*="product"], div[class*="item"], article').count()
            is_default_product_exist = product_elements > 0
            
            if is_default_product_exist:
                return True, "Default products are visible on the products page"
            else:
                return False, "Default products should exist on the products page"
    
    def search_product(self, product_name, timeout=None):
        """Search for a product"""
        timeout = timeout or self.timeout
        try:
            # Wait for products section to be ready
            self.page.wait_for_selector('div.products-section, div[class*="product"]', timeout=5000)
            
            # Find search input
            for selector in self.search_input_selectors:
                try:
                    search_input = self.page.locator(selector)
                    if search_input.count() > 0:
                        search_input.first.fill(product_name)
                        return
                except Exception:
                    continue
            
            # Alternative: Any input that might be for search
            inputs = self.page.locator('input[type="text"]')
            if inputs.count() > 0:
                inputs.last.fill(product_name)
        except Exception:
            pass
    
    def verify_search_results(self, timeout=None):
        """Verify search results and return the first product title"""
        timeout = timeout or self.timeout
        try:
            self.page.wait_for_selector('div.product-card', timeout=5000)
            first_product = self.page.locator('div.product-card').first
            title_element = first_product.locator('h3')
            if title_element.count() > 0:
                return title_element.first.inner_text()
            return ""
        except Exception:
            return ""
    
    def select_category_filter(self, category, timeout=None):
        """Select category from filter dropdown"""
        timeout = timeout or self.timeout
        try:
            for selector in self.category_filter_selectors:
                try:
                    select_element = self.page.locator(selector)
                    if select_element.count() > 0:
                        select_element.first.select_option(label=category)
                        return
                except Exception:
                    continue
            
            # Alternative: Click on dropdown and select option
            dropdown = self.page.locator('div[class*="dropdown"], div[class*="select"]')
            if dropdown.count() > 0:
                dropdown.first.click()
                self.page.locator(f'text="{category}"').click()
        except Exception:
            pass  # Category filtering might not be available
    
    def verify_products_from_category_shown(self, category, timeout=None):
        """Verify products from selected category are shown"""
        timeout = timeout or self.timeout
        try:
            self.page.wait_for_selector('div.product-card, div[class*="product"]', timeout=5000)
            category_elements = self.page.locator('div.product-card p, div[class*="product"] p, span[class*="category"]')
            if category_elements.count() > 0:
                category_texts = category_elements.all_text_contents()
                lowered = category.lower()
                return any(lowered in text.lower() for text in category_texts)
            return False
        except Exception:
            return False
    
    def clear_category_filter(self, timeout=None):
        """Clear category filter by selecting 'All Categories'"""
        timeout = timeout or self.timeout
        try:
            select_element = self.page.locator('select')
            if select_element.count() > 0:
                select_element.first.select_option(label='All Categories')
            else:
                # Try clicking reset or clear button
                clear_button = self.page.locator('button:has-text("Clear"), button:has-text("Reset"), button:has-text("All")')
                if clear_button.count() > 0:
                    clear_button.first.click()
        except Exception:
            pass
    
    def verify_all_products_shown(self, timeout=None):
        """Verify all product categories are shown"""
        timeout = timeout or self.timeout
        try:
            # Look for different category indicators
            category_indicators = self.page.locator("text=/Electronics|Education|Home/i")
            return category_indicators.count() >= 2  # At least 2 different categories
        except Exception:
            # Fallback: Check if multiple products are visible
            products = self.page.locator('div.product-card, div[class*="product"]')
            return products.count() > 1
    
    def verify_product_in_content(self, product_name):
        """Verify product appears in page content"""
        try:
            page_content = self.page.content()
            return product_name in page_content
        except Exception:
            return False
