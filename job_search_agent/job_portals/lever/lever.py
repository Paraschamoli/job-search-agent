# |---------------------------------------------------------|
# |                                                         |
# |                 Give Feedback / Get Help                |
# | https://github.com/getbindu/Bindu/issues/new/choose    |
# |                                                         |
# |---------------------------------------------------------|
#
#  Thank you users! We ❤️ you! - 🌻

"""Lever Job Portal Main Class."""

from typing import Dict, Any
from .authenticator import LeverAuthenticator
from .jobs_page import SearchLeverJobs
from .application_page import LeverApplicationPage
from .job_page import LeverJobPage
from ..base_job_portal import BaseJobPortal


class Lever(BaseJobPortal):
    """Lever job portal implementation."""

    def __init__(self, driver, work_preferences, config: Dict[str, Any] = None):
        """Initialize Lever portal."""
        super().__init__(driver, work_preferences, config)
        self._authenticator = LeverAuthenticator(driver)
        self._jobs_page = SearchLeverJobs(driver, work_preferences, config)
        self._application_page = LeverApplicationPage(driver, work_preferences, config)
        self._job_page = LeverJobPage(driver, work_preferences, config)
    
    @property
    def jobs_page(self):
        """Get jobs page."""
        return self._jobs_page

    @property
    def job_page(self):
        """Get job page."""
        return self._job_page

    @property
    def authenticator(self):
        """Get authenticator."""
        return self._authenticator

    @property
    def application_page(self):
        """Get application page."""
        return self._application_page
