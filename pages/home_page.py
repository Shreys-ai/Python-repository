"""
Home Page Object Model for navigation functionality
Migrated from TestNG HomePage.java
"""

from playwright.sync_api import Page, expect
from .base_page import BasePage
import logging

logger = logging.getLogger(__name__)


class HomePage(BasePage):
    """Home page with navigation functionality"""
    
    def __init__(self, page: Page):
        super().__init__(page)
        self.page = page
        logger.info("HomePage initialized")
        
        # Page Elements
        self.header_element = "h1"
        self.navigation_menu = "nav"
        self.dashboard_link = "//button[contains(text(), 'Dashboard')]"
        self.products_link = "//button[contains(text(), 'Products')]"
        self.orders_link = "//button[contains(text(), 'Orders')]"
        self.users_link = "//button[contains(text(), 'Users')]"
        self.tasks_link = "//button[contains(text(), 'Tasks')]"
        self.search_link = "//button[contains(text(), 'SEARCH')]"

    def is_page_loaded(self) -> bool:
        """Check if home page is loaded"""
        try:
            expect(self.page.locator(self.header_element)).to_be_visible()
            logger.info("Home page loaded successfully")
            return True
        except Exception as e:
            logger.error(f"Home page not loaded: {e}")
            return False

    def is_navigation_menu_visible(self) -> bool:
        """Check if navigation menu is visible"""
        try:
            visible = self.page.locator(self.navigation_menu).is_visible()
            logger.info(f"Navigation menu visible: {visible}")
            return visible
        except Exception as e:
            logger.error(f"Error checking navigation menu visibility: {e}")
            return False

    def click_dashboard(self):
        """Click on Dashboard navigation link"""
        logger.info("Clicking on Dashboard link")
        self.page.locator(self.dashboard_link).click()
        from .dashboard_page import DashboardPage
        return DashboardPage(self.page)

    def click_products(self):
        """Click on Products navigation link"""
        logger.info("Clicking on Products link")
        self.page.locator(self.products_link).click()
        from .product_management_page import ProductManagementPage
        return ProductManagementPage(self.page)

    def click_orders(self):
        """Click on Orders navigation link"""
        logger.info("Clicking on Orders link")
        self.page.locator(self.orders_link).click()
        from .orders_page import OrdersPage
        return OrdersPage(self.page)

    def click_users(self):
        """Click on Users navigation link"""
        logger.info("Clicking on Users link")
        self.page.locator(self.users_link).click()
        from .user_management_page import UserManagementPage
        return UserManagementPage(self.page)

    def click_tasks(self):
        """Click on Tasks navigation link"""
        logger.info("Clicking on Tasks link")
        self.page.locator(self.tasks_link).click()
        from .task_management_page import TaskManagementPage
        return TaskManagementPage(self.page)

    def click_search(self):
        """Click on Search navigation link"""
        logger.info("Clicking on Search link")
        self.page.locator(self.search_link).click()
        from .search_page import SearchPage
        return SearchPage(self.page)

    def are_all_navigation_links_present(self) -> bool:
        """Check if all navigation links are present"""
        try:
            all_present = (
                self.page.locator(self.dashboard_link).is_visible() and
                self.page.locator(self.products_link).is_visible() and
                self.page.locator(self.orders_link).is_visible() and
                self.page.locator(self.users_link).is_visible() and
                self.page.locator(self.tasks_link).is_visible()
            )
            logger.info(f"All navigation links present: {all_present}")
            return all_present
        except Exception as e:
            logger.error(f"Error checking navigation links: {e}")
            return False
