# |---------------------------------------------------------|
# |                                                         |
# |                 Give Feedback / Get Help                |
# | https://github.com/getbindu/Bindu/issues/new/choose    |
# |                                                         |
# |---------------------------------------------------------|
#
#  Thank you users! We ❤️ you - 🌻

"""Lever Jobs Page - Matches original agent functionality."""

import time
import random
from typing import List, Optional, Dict, Any
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import logging

from ..base_job_portal import BaseJobsPage
from ...data_models import Job, JobState
from ...services.web_search_engine import SearchQueryBuilder, SearchResult, WebSearchEngineFactory
from ...utils import TimeUtils

logger = logging.getLogger(__name__)


class SearchLeverJobs(BaseJobsPage):
    """
    Searches for job postings on Lever-hosted pages by querying a web
    search engine (e.g., Google, Bing, Brave) using advanced site-based
    queries. Collects relevant links and converts them into Job objects.
    """

    def __init__(self, driver, work_preferences, config: Dict[str, Any] = None):
        """
        :param driver: A webdriver instance (if needed for further scraping).
        :param work_preferences: A dictionary containing filters such as
                                 remote/hybrid/onsite, experience levels,
                                 job type, etc.
        :param config: Configuration dictionary with API keys
        """
        super().__init__(driver, work_preferences)
        self.config = config
        self.search_engine = WebSearchEngineFactory.get_search_engine("auto", config)
        self.search_offset = 0
        self.search_limit = self.search_engine.DEFAULT_SEARCH_LIMIT 
        self.jobs = []
        self.current_query = None

    def next_job_page(self, position: str, location: str, page_number: int) -> None:
        """
        Moves to the next 'page' of search results by using offset-based pagination.
        
        :param position: The role or title to search for (e.g., "Software Engineer").
        :param location: The location to search in (e.g., "Germany").
        :param page_number: The page number being requested.
        """
        
        # Update pagination offset
        self.search_offset = page_number * self.search_limit

        # Build a unified query using SearchQueryBuilder
        query_builder = SearchQueryBuilder.create()
        
        # Add position and location to keywords
        query_builder.add_to_keywords("site:jobs.lever.co")
        query_builder.add_to_keywords("inurl:/apply")
        query_builder.add_to_keywords(position)
        
        if location:
            query_builder.add_to_keywords(location)
        
        # Add work preference filters
        if self.work_preferences.get("remote"):
            query_builder.add_to_keywords("remote")
        if self.work_preferences.get("onsite"):
            query_builder.add_to_keywords("onsite")
        if self.work_preferences.get("hybrid"):
            query_builder.add_to_keywords("hybrid")
        
        # Build final query
        self.current_query = query_builder.build_query()
        
        logger.info(f"Searching for: {self.current_query} (page {page_number})")
        
        # Perform web search
        try:
            search_results = self.search_engine.search(self.current_query, self.search_limit)
            
            # Convert search results to Job objects
            self.jobs = []
            for result in search_results:
                job = Job(
                    title=result.title,
                    company=self._extract_company_from_url(result.url),
                    location=location or "Remote",
                    link=result.url,
                    description=result.description
                )
                self.jobs.append(job)
            
            logger.info(f"Found {len(self.jobs)} jobs on page {page_number}")
            
        except Exception as e:
            logger.error(f"Error during web search: {e}")
            self.jobs = []
        
        # Add random delay to avoid rate limiting
        delay = random.uniform(2, 5)
        time.sleep(delay)

    def _extract_company_from_url(self, url: str) -> str:
        """Extract company name from Lever URL."""
        try:
            # Lever URLs are typically: https://jobs.lever.co/company-name/position-name
            parts = url.split('/')
            if len(parts) >= 4 and parts[2] == "jobs.lever.co":
                return parts[3].replace('-', ' ').title()
        except Exception:
            pass
        return "Unknown Company"

    def get_jobs_from_page(self, scroll=False) -> List[Job]:
        """
        Get jobs from the current page.
        
        :param scroll: Whether to scroll the page (not used in web search implementation).
        :return: List of Job objects.
        """
        return self.jobs

    def job_tile_to_job(self, job_tile) -> Job:
        """
        Convert job tile to job object.
        
        :param job_tile: Job tile element.
        :return: Job object.
        """
        # In web search implementation, we already have Job objects
        return job_tile

    def set_positions(self, positions: List[str]):
        """Set positions to search for."""
        # This would be used in direct navigation mode
        pass

    def set_locations(self, locations: List[str]):
        """Set locations to search for."""
        # This would be used in direct navigation mode
        pass

    def get_job_listings(self) -> List[dict]:
        """Get job listings as dictionaries."""
        job_listings = []
        for job in self.jobs:
            job_listings.append({
                'title': job.title,
                'company': job.company,
                'location': job.location,
                'link': job.link,
                'description': job.description,
                'categories': job.categories
            })
        return job_listings

    def get_jobs_page(self) -> 'SearchLeverJobs':
        """Get jobs page instance."""
        return self

    def navigate(self):
        """Navigate to jobs page."""
        # In web search implementation, we don't need to navigate
        pass
