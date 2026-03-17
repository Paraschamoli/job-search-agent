# |---------------------------------------------------------|
# |                                                         |
# |                 Give Feedback / Get Help                |
# | https://github.com/getbindu/Bindu/issues/new/choose    |
# |                                                         |
# |---------------------------------------------------------|
#
#  Thank you users! We ❤️ you! - 🌻

"""Lever Authenticator."""

import time
from selenium.common.exceptions import NoSuchElementException, TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait
import logging

from ..base_job_portal import BaseJobPortal

logger = logging.getLogger(__name__)


class LeverAuthenticator:
    """Authenticator for Lever job portal."""
    
    def __init__(self, driver):
        """Initialize authenticator."""
        self.driver = driver
        self.home_url = "https://jobs.lever.co/"
        logger.debug(f"LeverAuthenticator initialized with driver: {driver}")

    def start(self):
        """Start authentication process."""
        logger.info("Starting Chrome browser to log in to Lever.")
        self.driver.get(self.home_url)
        if self.is_logged_in:
            logger.info("User is already logged in. Skipping login process.")
            return
        else:
            logger.info("User is not logged in. Proceeding with login.")
            self.handle_login()

    def handle_login(self):
        """Handle login process."""
        try:
            logger.info("Navigating to the Lever login page...")
            self.navigate_to_login()
            self.prompt_for_credentials()
        except NoSuchElementException as e:
            logger.error(f"Could not log in to Lever. Element not found: {e}")
        self.handle_security_checks()

    def navigate_to_login(self):
        """Navigate to login page."""
        # Lever doesn't typically require login for browsing jobs
        # This method can be used if specific login is needed
        pass

    @property
    def is_logged_in(self):
        """Check if user is logged in."""
        # For Lever, most job browsing doesn't require login
        # This can be enhanced to check for specific login indicators
        return True

    def prompt_for_credentials(self):
        """Prompt for credentials if needed."""
        try:
            logger.debug("Waiting for user interaction if needed...")
            # For most job applications, Lever will prompt for login when needed
            time.sleep(2)
        except TimeoutException:
            logger.error("Login prompt not found. Continuing without login.")

    def handle_security_checks(self):
        """Handle security checks."""
        try:
            # Check for any security checks or CAPTCHAs
            current_url = self.driver.current_url
            if "security" in current_url.lower() or "captcha" in current_url.lower():
                logger.warning("Security check detected. Please handle manually.")
                time.sleep(5)
        except Exception as e:
            logger.error(f"Error handling security checks: {e}")
