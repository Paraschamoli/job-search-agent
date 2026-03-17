# |---------------------------------------------------------|
# |                                                         |
# |                 Give Feedback / Get Help                |
# | https://github.com/getbindu/Bindu/issues/new/choose    |
# |                                                         |
# |---------------------------------------------------------|
#
#  Thank you users! We ❤️ you! - 🌻

"""Lever Job Page."""

from typing import Dict, Any
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import logging

from ..base_job_portal import BaseJobPage
from ...data_models import Job, JobContext
from ...utils import TimeUtils

logger = logging.getLogger(__name__)


class LeverJobPage(BaseJobPage):
    """Lever individual job page."""

    def __init__(self, driver):
        """Initialize job page."""
        super().__init__(driver)

    def goto_job_page(self, job: Job):
        """Navigate to specific job page."""
        logger.debug(f"Navigating to job page: {job.link}")
        try:
            self.driver.get(job.link)
            # Wait for page to load
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "h1, .job-title, .posting-title"))
            )
            TimeUtils.medium_sleep()
        except Exception as e:
            logger.error(f"Error navigating to job page: {e}")

    def get_apply_button(self, job_context: JobContext):
        """Get apply button element."""
        try:
            # Look for apply button with various selectors
            apply_button = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "button[data-qa='apply'], .apply-button, .apply, button:contains('Apply')"))
            )
            return apply_button
        except TimeoutException:
            try:
                # Fallback selectors
                apply_button = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Apply') or contains(@class, 'apply')]")
                return apply_button
            except NoSuchElementException:
                logger.error("Apply button not found")
                return None

    def get_job_description(self, job: Job) -> str:
        """Get job description."""
        try:
            # Look for job description with various selectors
            description_element = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, ".description, .job-description, .posting-description, section[data-qa='job-description']"))
            )
            description = description_element.text.strip()
            logger.debug(f"Found job description: {description[:100]}...")
            return description
        except TimeoutException:
            logger.warning("Job description not found")
            return ""

    def get_recruiter_link(self) -> str:
        """Get recruiter link."""
        try:
            # Look for recruiter information
            recruiter_element = self.driver.find_element(By.CSS_SELECTOR, ".recruiter, .hiring-manager, [data-qa='recruiter']")
            recruiter_link = recruiter_element.get_attribute("href") or ""
            logger.debug(f"Found recruiter link: {recruiter_link}")
            return recruiter_link
        except NoSuchElementException:
            logger.debug("No recruiter link found")
            return ""

    def click_apply_button(self, job_context: JobContext) -> None:
        """Click apply button."""
        try:
            apply_button = self.get_apply_button(job_context)
            if apply_button:
                apply_button.click()
                TimeUtils.short_sleep()
                logger.debug("Apply button clicked")
            else:
                raise Exception("Apply button not found")
        except Exception as e:
            logger.error(f"Error clicking apply button: {e}")
            raise

    def get_location(self) -> str:
        """Get job location."""
        try:
            location_element = self.driver.find_element(By.CSS_SELECTOR, ".location, .job-location, .posting-location")
            location = location_element.text.strip()
            logger.debug(f"Found location: {location}")
            return location
        except NoSuchElementException:
            logger.debug("Location not found")
            return ""

    def get_job_categories(self) -> dict:
        """Get job categories."""
        categories = {}
        try:
            # Look for job categories, departments, etc.
            category_elements = self.driver.find_elements(By.CSS_SELECTOR, ".category, .department, .job-type")
            for element in category_elements:
                category_text = element.text.strip()
                if category_text:
                    categories['category'] = category_text
                    break
        except Exception as e:
            logger.debug(f"Error getting job categories: {e}")
        
        return categories
