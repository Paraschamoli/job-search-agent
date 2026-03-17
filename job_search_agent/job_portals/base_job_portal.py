# |---------------------------------------------------------|
# |                                                         |
# |                 Give Feedback / Get Help                |
# | https://github.com/getbindu/Bindu/issues/new/choose    |
# |                                                         |
# |---------------------------------------------------------|
#
#  Thank you users! We ❤️ you! - 🌻

"""Base Job Portal Classes."""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, TypeVar, Optional
from selenium.webdriver.remote.webelement import WebElement

# Generic type
T = TypeVar('T')


class WebPage(ABC):
    """Base web page class."""
    def __init__(self, driver):
        self.driver = driver


class BaseJobsPage(WebPage):
    """Base jobs page class."""
    def __init__(self, driver, work_preferences, config: Dict[str, Any] = None):
        """Initialize job portal with config."""
        super().__init__(driver)
        self.work_preferences = work_preferences
        self.config = config
        self.jobs_page = self.get_jobs_page(driver, work_preferences, config)
        self.job_page = self.get_job_page(driver, work_preferences, config)
        self.application_page = self.get_application_page(driver, work_preferences, config)

    @abstractmethod
    def next_job_page(self, position, location, page_number) -> None:
        """Navigate to next job page."""
        raise NotImplementedError

    @abstractmethod
    def job_tile_to_job(self, job_tile: T):
        """Convert job tile to job object."""
        raise NotImplementedError

    @abstractmethod
    def get_jobs_from_page(self, scroll=False) -> List[T]:
        """Get jobs from current page."""
        raise NotImplementedError


class BaseJobPage(WebPage):
    """Base job page class."""
    def __init__(self, driver, work_preferences, config: Dict[str, Any] = None):
        super().__init__(driver)
        self.work_preferences = work_preferences
        self.config = config

    @abstractmethod
    def goto_job_page(self, job):
        """Navigate to specific job page."""
        raise NotImplementedError

    @abstractmethod
    def get_apply_button(self, job_context) -> WebElement:
        """Get apply button element."""
        raise NotImplementedError

    @abstractmethod
    def get_job_description(self, job) -> str:
        """Get job description."""
        raise NotImplementedError

    @abstractmethod
    def get_recruiter_link(self) -> str:
        """Get recruiter link."""
        raise NotImplementedError

    @abstractmethod
    def click_apply_button(self, job_context) -> None:
        """Click apply button."""
        raise NotImplementedError
    
    @abstractmethod
    def get_location(self) -> str:
        """Get job location."""
        raise NotImplementedError
    
    @abstractmethod
    def get_job_categories(self) -> dict:
        """Get job categories."""
        raise NotImplementedError


class BaseApplicationPage(WebPage):
    """Base application page class."""
    def __init__(self, driver, work_preferences, config: Dict[str, Any] = None):
        super().__init__(driver)
        self.work_preferences = work_preferences
        self.config = config
    
    @abstractmethod
    def wait_until_ready(self):
        """Wait until page is ready."""
        raise NotImplementedError

    @abstractmethod
    def has_next_button(self) -> bool:
        """Check if next button exists."""
        raise NotImplementedError

    @abstractmethod
    def click_next_button(self) -> None:
        """Click next button."""
        raise NotImplementedError

    @abstractmethod
    def has_submit_button(self) -> bool:
        """Check if submit button exists."""
        raise NotImplementedError

    @abstractmethod
    def click_submit_button(self) -> None:
        """Click submit button."""
        raise NotImplementedError
    
    @abstractmethod
    def application_submission_confirmation(self) -> bool:
        """Check for application submission confirmation."""
        raise NotImplementedError

    @abstractmethod
    def has_errors(self) -> None:
        """Check for errors."""
        raise NotImplementedError

    @abstractmethod
    def handle_errors(self) -> None:
        """Handle errors on the page."""
        raise NotImplementedError

    @abstractmethod
    def check_for_errors(self) -> None:
        """Check for errors on the page."""
        raise NotImplementedError

    @abstractmethod
    def get_input_elements(self, form_section: WebElement) -> List[WebElement]:
        """Get input elements from form section."""
        raise NotImplementedError

    @abstractmethod
    def is_upload_field(self, element: WebElement) -> bool:
        """Check if element is upload field."""
        raise NotImplementedError

    @abstractmethod
    def get_file_upload_elements(self) -> List[WebElement]:
        """Get file upload elements (deprecated)."""
        raise NotImplementedError

    @abstractmethod
    def get_upload_element_heading(self, element: WebElement) -> str:
        """Get upload element heading."""
        raise NotImplementedError

    @abstractmethod
    def upload_file(self, element: WebElement, file_path: str) -> None:
        """Upload file."""
        raise NotImplementedError

    @abstractmethod
    def get_form_sections(self) -> List[WebElement]:
        """Get form sections."""
        raise NotImplementedError

    @abstractmethod
    def is_terms_of_service(self, element: WebElement) -> bool:
        """Check if element is terms of service."""
        raise NotImplementedError

    @abstractmethod
    def accept_terms_of_service(self, element: WebElement) -> None:
        """Accept terms of service."""
        raise NotImplementedError

    @abstractmethod
    def is_radio_question(self, element: WebElement) -> bool:
        """Check if element is radio question."""
        raise NotImplementedError

    @abstractmethod
    def web_element_to_radio_question(self, element: WebElement):
        """Convert web element to radio question."""
        raise NotImplementedError

    @abstractmethod
    def select_radio_option(
        self, radio_question_web_element: WebElement, answer: str
    ) -> None:
        """Select radio option."""
        raise NotImplementedError

    @abstractmethod
    def is_textbox_question(self, element: WebElement) -> bool:
        """Check if element is textbox question."""
        raise NotImplementedError

    @abstractmethod
    def web_element_to_textbox_question(self, element: WebElement):
        """Convert web element to textbox question."""
        raise NotImplementedError

    @abstractmethod
    def fill_textbox_question(self, element: WebElement, answer: str) -> None:
        """Fill textbox question."""
        raise NotImplementedError

    @abstractmethod
    def is_dropdown_question(self, element: WebElement) -> bool:
        """Check if element is dropdown question."""
        raise NotImplementedError

    @abstractmethod
    def web_element_to_dropdown_question(self, element: WebElement):
        """Convert web element to dropdown question."""
        raise NotImplementedError

    @abstractmethod
    def select_dropdown_option(self, element: WebElement, answer: str) -> None:
        """Select dropdown option."""
        raise NotImplementedError

    @abstractmethod
    def discard(self) -> None:
        """Discard application."""
        raise NotImplementedError
    
    @abstractmethod
    def has_save_button(self) -> bool:
        """Check if save button exists."""
        raise NotImplementedError

    @abstractmethod
    def save(self) -> None:
        """Save application."""
        raise NotImplementedError


class BaseJobPortal(ABC):
    """Base job portal class."""
    def __init__(self, driver, work_preferences, config: Dict[str, Any] = None):
        self.driver = driver
        self.work_preferences = work_preferences
        self.config = config

    @property
    @abstractmethod
    def jobs_page(self) -> BaseJobsPage:
        """Get jobs page."""
        raise NotImplementedError

    @property
    @abstractmethod
    def job_page(self) -> BaseJobPage:
        """Get job page."""
        raise NotImplementedError

    @property
    @abstractmethod
    def authenticator(self):
        """Get authenticator."""
        raise NotImplementedError

    @property
    @abstractmethod
    def application_page(self) -> BaseApplicationPage:
        """Get application page."""
        raise NotImplementedError


def get_job_portal(portal_type, driver, work_preferences, config: Dict[str, Any] = None):
    """Factory function to get job portal."""
    from .lever.lever import Lever
    from ..data_models import LEVER, BRAVE

    if portal_type == LEVER:
        return Lever(driver, work_preferences, config)
    elif portal_type == BRAVE:
        return Lever(driver, work_preferences, config)  # Use Lever for Brave too for now
    else:
        raise ValueError(f"Unknown job portal: {portal_type}")
