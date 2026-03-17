# |---------------------------------------------------------|
# |                                                         |
# |                 Give Feedback / Get Help                |
# | https://github.com/getbindu/Bindu/issues/new/choose    |
# |                                                         |
# |---------------------------------------------------------|
#
#  Thank you users! We ❤️ you! - 🌻

"""Job Search Manager - Core functionality for job search automation."""

import json
import os
import random
import re
import time
import traceback
from datetime import datetime
from itertools import product
from pathlib import Path
from typing import List, Optional, Tuple
import logging

from .data_models import (
    Job, JobApplicationProfile, WorkPreferences, JobContext, 
    JobApplication, LEVER, WORK_PREFERENCES, COLLECT_MODE
)
from .job_portals.base_job_portal import get_job_portal
from .llm.ai_answerer import AiAnswerer
from .utils import (
    TimeUtils, FileUtils, ValidationUtils, RegexUtils, BrowserUtils
)

logger = logging.getLogger(__name__)


class EnvironmentKeys:
    """Environment configuration."""
    def __init__(self):
        logger.info("Initializing EnvironmentKeys")
        self.skip_apply = os.getenv("SKIP_APPLY", "False") == "True"
        self.disable_description_filter = os.getenv("DISABLE_DESCRIPTION_FILTER", "False") == "True"
        logger.info(
            f"EnvironmentKeys initialized: skip_apply={self.skip_apply}, disable_description_filter={self.disable_description_filter}"
        )


class JobSearchManager:
    """Main job search manager."""
    
    def __init__(self, driver, config: dict):
        """Initialize job search manager."""
        logger.info("Initializing JobSearchManager")
        self.driver = driver
        self.config = config
        
        # Initialize components
        self.seen_jobs = []
        self.env_config = EnvironmentKeys()
        
        # Set up job portal
        self.work_preferences = config.get(WORK_PREFERENCES, {})
        self.job_portal = get_job_portal(LEVER, driver, self.work_preferences)
        
        # Initialize filters
        self.company_blacklist = self.work_preferences.get("company_blacklist", []) or []
        self.title_blacklist = self.work_preferences.get("title_blacklist", []) or []
        self.location_blacklist = self.work_preferences.get("location_blacklist", []) or []
        self.positions = self.work_preferences.get("positions", [])
        self.locations = self.work_preferences.get("locations", [])
        self.keywords_whitelist = self.work_preferences.get("keywords_whitelist", []) or []
        
        # Generate regex patterns
        self.title_blacklist_patterns = RegexUtils.look_ahead_patterns(self.title_blacklist)
        self.company_blacklist_patterns = RegexUtils.look_ahead_patterns(self.company_blacklist)
        self.location_blacklist_patterns = RegexUtils.look_ahead_patterns(self.location_blacklist)
        
        # Output directory
        self.output_file_directory = Path(config.get("outputFileDirectory", "data_folder/output"))
        self.output_file_directory.mkdir(parents=True, exist_ok=True)
        
        logger.info("JobSearchManager initialized successfully")

    def set_ai_answerer(self, ai_answerer: AiAnswerer):
        """Set AI answerer."""
        logger.info("Setting AI answerer")
        self.ai_answerer = ai_answerer

    def start_collecting_data(self):
        """Start collecting job data."""
        logger.info("Starting job data collection")
        searches = list(product(self.positions, self.locations))
        random.shuffle(searches)
        
        for position, location in searches:
            location_url = f"&location={location}"
            job_page_number = -1
            logger.info(f"Collecting data for {position} in {location}")
            
            try:
                while True:
                    job_page_number += 1
                    logger.info(f"Going to job page {job_page_number}")
                    self.job_portal.jobs_page.next_job_page(position, location_url, job_page_number)
                    TimeUtils.medium_sleep()
                    
                    logger.info("Starting data collection for this page")
                    self.read_jobs()
                    logger.info("Data collection completed for this page")
                    
                    # Add delay between pages
                    TimeUtils.long_sleep()
                    
            except Exception as e:
                logger.error(f"Error in data collection: {e}")
                continue

    def start_applying(self):
        """Start job application process."""
        logger.info("Starting job application process")
        searches = list(product(self.positions, self.locations))
        random.shuffle(searches)
        
        for position, location in searches:
            job_page_number = -1
            logger.info(f"Starting search for {position} in {location}")
            
            try:
                while True:
                    job_page_number += 1
                    logger.info(f"Going to job page {job_page_number}")
                    self.job_portal.jobs_page.next_job_page(position, location, job_page_number)
                    TimeUtils.medium_sleep()
                    
                    logger.info("Starting application process for this page")
                    
                    try:
                        jobs = self.job_portal.jobs_page.get_jobs_from_page(scroll=True)
                        if not jobs:
                            logger.info("No more jobs found on this page")
                            break
                    except Exception as e:
                        logger.error(f"Failed to retrieve jobs: {e}")
                        break
                    
                    try:
                        self.apply_jobs()
                    except Exception as e:
                        logger.error(f"Error during job application: {e}")
                        continue
                    
                    logger.info("Job applications completed for this page")
                    TimeUtils.long_sleep()
                    
            except Exception as e:
                logger.error(f"Unexpected error during job search: {e}")
                continue

    def read_jobs(self):
        """Read jobs from current page."""
        job_element_list = self.job_portal.jobs_page.get_jobs_from_page()
        job_list = [
            self.job_portal.jobs_page.job_tile_to_job(job_element)
            for job_element in job_element_list
        ]
        
        for job in job_list:
            if job and self.is_blacklisted(job.title, job.company, job.link, job.location):
                logger.info(f"Blacklisted {job.title} at {job.company} in {job.location}, skipping...")
                self.write_to_file(job, "skipped")
                continue
            
            try:
                self.write_to_file(job, "data")
            except Exception as e:
                self.write_to_file(job, "failed")
                continue

    def apply_jobs(self):
        """Apply to jobs on current page."""
        job_element_list = self.job_portal.jobs_page.get_jobs_from_page()
        
        job_list = [
            self.job_portal.jobs_page.job_tile_to_job(job_element)
            for job_element in job_element_list
        ]
        
        for job in job_list:
            if not job:
                continue
                
            logger.info(f"Starting application for job: {job.title} at {job.company}")
            
            if self.is_previously_failed_to_apply(job.link):
                logger.info(f"Previously failed to apply for {job.title} at {job.company}, skipping...")
                continue
            
            if self.is_blacklisted(job.title, job.company, job.link, job.location):
                logger.info(f"Job blacklisted: {job.title} at {job.company} in {job.location}")
                self.write_to_file(job, "skipped", "Job blacklisted")
                continue
            
            if self.is_already_applied_to_job(job.title, job.company, job.link):
                self.write_to_file(job, "skipped", "Already applied to this job")
                continue
            
            try:
                self.job_apply(job)
                self.write_to_file(job, "success")
                logger.info(f"Applied to job: {job.title} at {job.company}")
                
            except Exception as e:
                logger.error(f"Failed to apply for {job.title} at {job.company}: {str(e)}")
                self.write_to_file(job, "failed", f"Application error: {str(e)}")
                continue

    def job_apply(self, job: Job):
        """Apply to a specific job."""
        from .job_applier import JobApplier
        
        # Create job applier
        applier = JobApplier(
            job_portal=self.job_portal,
            resume_path=self.config.get("uploads", {}).get("resume"),
            ai_answerer=self.ai_answerer,
            work_preferences=self.work_preferences,
            output_directory=self.output_file_directory
        )
        
        # Apply to job
        applier.apply_to_job(job)

    def write_to_file(self, job: Job, file_name: str, reason: Optional[str] = None):
        """Write job application result to file."""
        logger.info(f"Writing job application result to file: {file_name}")
        
        data = job.__dict__.copy()
        data["timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        if reason:
            data["reason"] = reason
        
        file_path = self.output_file_directory / f"{file_name}.json"
        
        if not file_path.exists():
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump([data], f, indent=4)
        else:
            with open(file_path, "r+", encoding="utf-8") as f:
                try:
                    existing_data = json.load(f)
                except json.JSONDecodeError:
                    existing_data = []
                existing_data.append(data)
                f.seek(0)
                json.dump(existing_data, f, indent=4)
                f.truncate()

    def is_blacklisted(self, job_title: str, company: str, link: str, job_location: str) -> bool:
        """Check if job is blacklisted."""
        if not all([job_title, company, link, job_location]):
            logger.warning("One or more input parameters are empty")
        
        title_blacklisted = any(
            re.search(pattern, job_title, re.IGNORECASE)
            for pattern in self.title_blacklist_patterns
        )
        company_blacklisted = any(
            re.search(pattern, company, re.IGNORECASE)
            for pattern in self.company_blacklist_patterns
        )
        location_blacklisted = any(
            re.search(pattern, job_location, re.IGNORECASE)
            for pattern in self.location_blacklist_patterns
        )
        
        is_blacklisted = title_blacklisted or company_blacklisted or location_blacklisted
        logger.debug(f"Job blacklisted status: {is_blacklisted}")
        
        return is_blacklisted

    def is_already_applied_to_job(self, job_title: str, company: str, link: str) -> bool:
        """Check if already applied to job."""
        link_seen = link in self.seen_jobs
        if link_seen:
            logger.info(f"Already applied to job: {job_title} at {company}, skipping...")
        return link_seen

    def is_previously_failed_to_apply(self, link: str) -> bool:
        """Check if previously failed to apply to job."""
        file_path = self.output_file_directory / "failed.json"
        
        if not file_path.exists():
            return False
        
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                existing_data = json.load(f)
            
            for data in existing_data:
                if data.get("link") == link:
                    return True
        except (json.JSONDecodeError, FileNotFoundError):
            pass
        
        return False
