"""
Pytest configuration and shared fixtures for playwright-browserstack testing.
This conftest.py file provides centralized fixture definitions that can be used
across all test files in the project.

OPTIMIZED VERSION: Enhanced with robust error handling, performance monitoring,
automatic failure screenshots, and improved debugging capabilities while maintaining
all existing fixture functionality and signatures.
"""

import os
import time
import logging
import pytest
from playwright.sync_api import expect, TimeoutError as PlaywrightTimeoutError


# BrowserStack Integration Utilities
def mark_test_status(status, reason, page):
    """Mark test status for BrowserStack reporting"""
    try:
        page.evaluate("_ => {}",
                      "browserstack_executor: {\"action\": \"setSessionStatus\", \"arguments\": {\"status\":\"" + status + "\", \"reason\": \"" + reason + "\"}}")
    except Exception:
        # If marking status fails, don't fail the test
        print(f"Could not mark test status: {status} - {reason}")


# Enhanced Framework Configuration Fixtures
@pytest.fixture(scope="session")
def framework_config():
    """Centralized framework configuration with environment variable support"""
    return {
        "max_retries": int(os.getenv('MAX_RETRIES', '3')),
        "retry_delay": int(os.getenv('RETRY_DELAY', '1000')),
        "debug_mode": os.getenv('DEBUG_MODE', 'false').lower() == 'true',
        "screenshot_on_failure": os.getenv('SCREENSHOT_ON_FAILURE', 'true').lower() == 'true',
        "performance_monitoring": os.getenv('PERFORMANCE_MONITORING', 'false').lower() == 'true',
        "log_level": os.getenv('LOG_LEVEL', 'INFO').upper()
    }

@pytest.fixture(scope="session")
def test_logger():
    """Centralized logging configuration for test framework"""
    logger = logging.getLogger("test_framework")
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        log_level = os.getenv('LOG_LEVEL', 'INFO').upper()
        logger.setLevel(getattr(logging, log_level, logging.INFO))
    return logger



# Application URL Fixtures
@pytest.fixture
def app_base_url():
    """Base URL for the localhost application under test"""
    return "http://localhost:3000"


@pytest.fixture
def app_api_url():
    """API URL for the localhost application under test"""
    return "http://localhost:5001/api"


# Timeout Configuration Fixtures
@pytest.fixture
def localhost_timeout():
    """Timeout configuration for localhost testing"""
    return 15000  # 15 seconds - reasonable for localhost


# Test Data Fixtures
@pytest.fixture
def test_data():
    """Common test data for application testing"""
    return {
        "valid_titles": ["App", "Application", "Dashboard", "Home"],
        "error_patterns": ["error", "404", "500", "not found", "cannot connect", "timeout"],
        "success_patterns": ["welcome", "dashboard", "login", "home"],
        "api_endpoints": ["/health", "/status", "/api/v1", "/ping"]
    }


@pytest.fixture
def api_test_endpoints(app_api_url):
    """Dynamic API endpoints for testing"""
    base_endpoints = [
        app_api_url,
        f"{app_api_url}/health",
        f"{app_api_url}/status",
        f"{app_api_url}/ping"
    ]
    return base_endpoints


# Page Object Model Fixtures
@pytest.fixture
def base_page(page, localhost_timeout):
    """Base page object with common functionality"""
    from pages.base_page import BasePage
    return BasePage(page, localhost_timeout)


@pytest.fixture
def dashboard_page(page, localhost_timeout):
    """Dashboard page object"""
    from pages.dashboard_page import DashboardPage
    return DashboardPage(page, localhost_timeout)


@pytest.fixture
def user_management_page(page, localhost_timeout):
    """User management page object"""
    from pages.user_management_page import UserManagementPage
    return UserManagementPage(page, localhost_timeout)


@pytest.fixture
def product_management_page(page, localhost_timeout):
    """Product management page object"""
    from pages.product_management_page import ProductManagementPage
    return ProductManagementPage(page, localhost_timeout)


@pytest.fixture
def task_management_page(page, localhost_timeout):
    """Task management page object"""
    from pages.task_management_page import TaskManagementPage
    return TaskManagementPage(page, localhost_timeout)


@pytest.fixture
def theme_and_files_page(page, localhost_timeout):
    """Theme and files page object"""
    from pages.theme_and_files_page import ThemeAndFilesPage
    return ThemeAndFilesPage(page, localhost_timeout)


# Utility Fixtures for Common Operations
@pytest.fixture
def page_utils():
    """Basic page utility functions - DEPRECATED: Use page objects instead"""
    
    def wait_for_page_ready(page, timeout=15000):
        """Wait for page to be fully loaded and ready"""
        try:
            page.wait_for_load_state('domcontentloaded', timeout=timeout)
            page.wait_for_load_state('networkidle', timeout=timeout//2)
            return True
        except PlaywrightTimeoutError:
            return False
    
    def verify_page_content(page, min_content_length=10):
        """Verify page has meaningful content"""
        body_text = page.locator('body').text_content()
        return len(body_text.strip()) > min_content_length
    
    def check_for_errors(page, timeout=5000):
        """Check for common error patterns on page"""
        try:
            expect(page.locator('text=/error|404|500|not found|cannot connect/i')).to_have_count(0, timeout=timeout)
            return True
        except Exception:
            return False
    
    return {
        "wait_for_ready": wait_for_page_ready,
        "verify_content": verify_page_content,
        "check_errors": check_for_errors
    }


@pytest.fixture
def api_utils():
    """Utility functions for API testing"""
    
    def test_api_connectivity(page, endpoints, timeout=10000):
        """Test API connectivity using browser context"""
        return page.evaluate(f"""
            async () => {{
                const endpoints = {endpoints};
                
                for (const endpoint of endpoints) {{
                    try {{
                        const response = await fetch(endpoint, {{
                            method: 'GET',
                            timeout: {timeout}
                        }});
                        return {{
                            success: true,
                            endpoint: endpoint,
                            status: response.status,
                            ok: response.ok,
                            statusText: response.statusText
                        }};
                    }} catch (error) {{
                        continue;
                    }}
                }}
                
                return {{
                    success: false,
                    error: 'All API endpoints unreachable',
                    attempted_endpoints: endpoints
                }};
            }}
        """)
    
    def validate_api_response(result):
        """Validate API response structure"""
        if result.get('success', False):
            status = result.get('status', 0)
            return 200 <= status < 600
        return False
    
    return {
        "test_connectivity": test_api_connectivity,
        "validate_response": validate_api_response
    }


# Navigation Hook - Automatically navigate to base URL for all tests
@pytest.fixture(autouse=True)
def auto_navigate_to_app(page, app_base_url, localhost_timeout, page_utils, request):
    """
    Automatically navigate to the base URL before each test runs.
    This eliminates the need to call page.goto(app_base_url) in individual tests.
    """
    # Skip auto-navigation for specific tests that need custom navigation
    skip_auto_navigation = getattr(request.node.function, '_skip_auto_navigation', False)
    
    if not skip_auto_navigation:
        try:
            # Navigate to the application
            page.goto(app_base_url)
            
            # Wait for page to be ready using utility
            if not page_utils["wait_for_ready"](page, localhost_timeout):
                print(f"Warning: Page may not be fully loaded within {localhost_timeout}ms")
                # Continue anyway - some tests might handle this differently
                
        except Exception as e:
            print(f"Warning: Auto-navigation failed: {str(e)}")
            # Continue anyway - let individual tests handle navigation errors
    
    yield
    
    # Cleanup can be added here if needed


# Custom decorator for tests that need to skip auto-navigation
def skip_auto_navigation(func):
    """
    Decorator to mark tests that should skip automatic navigation.
    Use this for tests that need custom navigation logic.
    
    Usage:
    @skip_auto_navigation
    def test_custom_navigation(page):
        # This test will not auto-navigate
        pass
    """
    func._skip_auto_navigation = True
    return func


# Enhanced Pytest Hooks for Robust Testing
@pytest.fixture(autouse=True)
def auto_screenshot_on_failure(request, page, framework_config):
    """Automatically capture screenshots on test failures"""
    yield
    
    # Check if test failed and screenshot is enabled
    if hasattr(request.node, 'rep_call') and request.node.rep_call.failed:
        if framework_config["screenshot_on_failure"]:
            try:
                timestamp = int(time.time())
                test_name = request.node.name.replace("::", "_").replace("[", "_").replace("]", "_")
                screenshot_path = f"screenshots/{test_name}_{timestamp}.png"
                
                # Create screenshots directory if it doesn't exist
                os.makedirs("screenshots", exist_ok=True)
                
                # Capture screenshot
                page.screenshot(path=screenshot_path)
                print(f"Screenshot captured: {screenshot_path}")
                
            except Exception as e:
                print(f"Failed to capture screenshot: {str(e)}")

@pytest.fixture(autouse=True)
def test_logging(request, test_logger):
    """Automatic test logging for all tests with enhanced logging"""
    test_name = request.node.name
    test_logger.info(f"Starting test: {test_name}")
    print(f"\n--- Starting test: {test_name} ---")
    
    start_time = time.time()
    
    yield
    
    duration = time.time() - start_time
    test_logger.info(f"Completed test: {test_name} (Duration: {duration:.2f}s)")
    print(f"--- Completed test: {test_name} (Duration: {duration:.2f}s) ---")

@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Hook to capture test results for screenshot functionality"""
    outcome = yield
    rep = outcome.get_result()
    setattr(item, "rep_" + rep.when, rep)


@pytest.fixture
def browserstack_reporter():
    """BrowserStack specific reporting utilities"""
    
    def report_test_start(page, test_name):
        """Report test start to BrowserStack"""
        mark_test_status("info", f"Starting test: {test_name}", page)
    
    def report_test_success(page, test_name, details=""):
        """Report successful test to BrowserStack"""
        reason = f"Test '{test_name}' passed successfully"
        if details:
            reason += f" - {details}"
        mark_test_status("passed", reason, page)
    
    def report_test_failure(page, test_name, error_msg):
        """Report failed test to BrowserStack"""
        reason = f"Test '{test_name}' failed: {error_msg}"
        mark_test_status("failed", reason, page)
    
    def report_feature(feature_name):
        """Report feature information to BrowserStack"""
        # This is a placeholder for feature reporting
        print(f"Feature: {feature_name}")
    
    def report_step_passed(message):
        """Report passed step to BrowserStack"""
        # This is a placeholder for step reporting
        print(f"Step Passed: {message}")
    
    def report_step_failed(message):
        """Report failed step to BrowserStack"""
        # This is a placeholder for step reporting
        print(f"Step Failed: {message}")
    
    return {
        "start": report_test_start,
        "success": report_test_success,
        "failure": report_test_failure,
        "mark_status": mark_test_status,
        "feature": report_feature,
        "step_passed": report_step_passed,
        "step_failed": report_step_failed
    }


# Configuration for different environments
@pytest.fixture(params=["localhost"])
def environment_config(request):
    """Parameterized environment configurations"""
    configs = {
        "localhost": {
            "base_url": "http://localhost:3000",
            "api_url": "http://localhost:5001/api",
            "timeout": 15000,
            "retry_attempts": 2
        },
        "staging": {
            "base_url": "https://staging.example.com",
            "api_url": "https://api-staging.example.com",
            "timeout": 30000,
            "retry_attempts": 3
        }
    }
    return configs[request.param]