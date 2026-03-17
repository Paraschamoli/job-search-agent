# |---------------------------------------------------------|
# |                                                         |
# |                 Give Feedback / Get Help                |
# | https://github.com/getbindu/Bindu/issues/new/choose    |
# |                                                         |
# |---------------------------------------------------------|
#
#  Thank you users! We ❤️ you - 🌻

"""Job Automation Integration - Combines spatial-agent pattern with original job automation."""

import asyncio
import json
import logging
import random
import time
import os
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional

from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.common.exceptions import WebDriverException
from webdriver_manager.chrome import ChromeDriverManager  # Original agent browser

from .data_models import Job, JobApplicationProfile, WorkPreferences, JobContext, JobApplication
from .job_portals.base_job_portal import get_job_portal
from .llm.ai_answerer import AiAnswerer
from .utils import TimeUtils, BrowserUtils, ValidationUtils, RegexUtils
from .utils.application_saver import ApplicationSaver

logger = logging.getLogger(__name__)


class JobAutomationManager:
    """Manages actual job automation following spatial-agent pattern."""

    def __init__(self, config: Dict[str, Any]):
        """Initialize job automation manager."""
        self.config = config
        self.driver = None
        self.ai_answerer = None
        self.job_portal = None
        self.working_directory = Path(config.get('output_directory', 'data_folder/output'))
        self.working_directory.mkdir(parents=True, exist_ok=True)
        
        # Initialize browser
        self._init_browser()
        
        # Initialize AI answerer
        self._init_ai_answerer()
        
        # Initialize job portal
        self._init_job_portal()

    def _init_browser(self):
        """Initialize browser with webdriver-manager like original agent"""
        try:
            chrome_options = webdriver.ChromeOptions()
            chrome_options.add_argument("--headless")
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-blink-features=AutomationControlled")
            
            service = ChromeService(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            logger.info("Browser initialized with webdriver-manager")
        except Exception as e:
            logger.error(f"Failed to initialize browser: {e}")
            raise

    def _init_ai_answerer(self):
        """Initialize AI answerer for form filling."""
        try:
            api_key = self.config.get('llm_api_key')
            if not api_key:
                raise ValueError("LLM API key required for automation")
            
            self.ai_answerer = AiAnswerer(self.config, api_key)
            
            # Set resume if available
            if 'resume' in self.config:
                self.ai_answerer.set_resume(self.config['resume'])
                
            logger.info("AI answerer initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize AI answerer: {e}")
            raise

    def _init_job_portal(self):
        """Initialize job portal."""
        try:
            work_preferences = self.config.get('work_preferences', {})
            portal_type = self.config.get('portal_type', 'lever')
            
            # Initialize job portal with config
            self.job_portal = get_job_portal(
                portal_type, 
                self.driver, 
                self.config.get('work_preferences', {}), 
                self.config
            )
            logger.info(f"Job portal initialized: {portal_type}")
        except Exception as e:
            logger.error(f"Failed to initialize job portal: {e}")
            raise

    async def search_jobs(self, positions: List[str], locations: List[str]) -> List[Job]:
        """Search for jobs based on positions and locations - matches original agent exactly."""
        try:
            logger.info(f"Searching for jobs: {positions} in {locations}")
            
            # Use the original agent's search methodology exactly
            from itertools import product
            searches = list(product(positions, locations))
            random.shuffle(searches)
            
            all_jobs = []
            page_sleep = 0
            minimum_time = 60 * 5  # 5 minutes minimum wait like original
            minimum_page_time = time.time() + minimum_time
            
            for position, location in searches:
                location_url = f"&location={location}"
                job_page_number = -1
                
                logger.info(f"Collecting data for {position} in {location}.")
                
                try:
                    # Limit to 3 pages to avoid infinite loop for testing
                    max_pages = 3
                    while job_page_number < max_pages:
                        page_sleep += 1
                        job_page_number += 1
                        logger.info(f"Going to job page {job_page_number}")
                        
                        # Use the original agent's next_job_page method exactly
                        self.job_portal.jobs_page.next_job_page(
                            position, location_url, job_page_number
                        )
                        
                        TimeUtils.medium_sleep()
                        logger.info("Starting the collecting process for this page")
                        
                        # Get jobs from page using original method exactly
                        page_jobs = self.job_portal.jobs_page.get_jobs_from_page()
                        
                        if not page_jobs:
                            logger.info("No more jobs found on this page. Breaking loop.")
                            break
                            
                        all_jobs.extend(page_jobs)
                        
                        logger.info("Collecting data on this page has been completed!")
                        
                        # Add original agent's timing exactly (reduced for testing)
                        time_left = minimum_page_time - time.time()
                        if time_left > 0:
                            logger.info(f"Sleeping for {time_left} seconds.")
                            time.sleep(min(time_left, 10))  # Cap at 10 seconds for testing
                            minimum_page_time = time.time() + minimum_time
                        if page_sleep % 5 == 0:
                            sleep_time = random.randint(1, 3)  # Reduced for testing
                            logger.info(f"Sleeping for {sleep_time} minutes.")
                            time.sleep(sleep_time * 60)
                            page_sleep += 1
                            
                except Exception as e:
                    logger.error(f"Error collecting jobs for {position} in {location}: {e}")
                    continue
            
            # Save all jobs to file like original agent
            self._save_jobs(all_jobs, 'data.json')
            
            logger.info(f"Found {len(all_jobs)} total jobs")
            return all_jobs
            
        except Exception as e:
            logger.error(f"Error searching for jobs: {e}")
            raise

    async def apply_to_jobs_specific(self, jobs: List[Job], salary_range: str = "0") -> Dict[str, Any]:
        """Apply to specific jobs with salary filter."""
        results = {
            'applied': 0,
            'skipped': 0,
            'total': 0,
            'applications': []
        }
        
        for job in jobs:
            try:
                # Check if job meets salary requirements
                if self._meets_salary_requirement(job, salary_range):
                    # Create job context like original agent
                    job_context = self._create_job_context(job)
                    
                    # Check if job is suitable
                    if self._is_job_suitable(job):
                        # Apply to job like original agent
                        application_result = await self._apply_to_single_job(job, job_context)
                        results['applications'].append({
                            'job': job.to_dict(),
                            'result': application_result,
                            'context': job_context.to_dict()
                        })
                        results['applied'] += 1
                    else:
                        results['skipped'] += 1
                        self._save_job_result(job, 'skipped', 'Job not suitable')
                    
                    results['total'] += 1
                    
                    # Add delay between applications
                    TimeUtils.medium_sleep()
                    
                else:
                    results['skipped'] += 1
                    self._save_job_result(job, 'skipped', f'Salary below {salary_range} LPA')
                    
            except Exception as e:
                logger.error(f"Error applying to job {job.title}: {e}")
                results['skipped'] += 1
                
        return results

    def _meets_salary_requirement(self, job: Job, salary_range: str) -> bool:
        """Check if job meets salary requirement."""
        if salary_range == "0":
            return True  # No salary filter
        
        try:
            # Extract salary from job description or use default
            job_salary = self._extract_job_salary(job)
            if job_salary:
                return float(job_salary) > float(salary_range)
        except:
            return True  # Default to apply if salary can't be determined
        
        return False

    def _extract_job_salary(self, job: Job) -> Optional[str]:
        """Extract salary from job description."""
        # Simple salary extraction - can be enhanced
        import re
        
        # Look for salary patterns
        salary_patterns = [
            r'(\d+(?:,\d{3})*\s*lpa)',
            r'salary:\s*(\d+(?:,\d{3})*)',
            r'(\d+(?:,\d{3})*)\s*per annum'
        ]
        
        for pattern in salary_patterns:
            match = re.search(pattern, job.description.lower())
            if match:
                return match.group(1)
        
        return None

    async def apply_to_jobs(self, positions: List[str], locations: List[str], max_applications: int = 5) -> Dict[str, Any]:
        """Apply to jobs automatically - matches original agent exactly."""
        try:
            logger.info(f"Starting job application process")
            
            # Use the original agent's methodology exactly
            from itertools import product
            searches = list(product(positions, locations))
            random.shuffle(searches)
            
            page_sleep = 0
            minimum_time = 30  # Original agent uses config.MINIMUM_WAIT_TIME_IN_SECONDS
            minimum_page_time = time.time() + minimum_time
            
            results = {
                'applied': 0,
                'failed': 0,
                'skipped': 0,
                'total': 0
            }
            
            for position, location in searches:
                job_page_number = -1
                logger.info(f"Starting the search for {position} in {location}.")
                
                try:
                    while True:
                        page_sleep += 1
                        job_page_number += 1
                        logger.info(f"Going to job page {job_page_number}")
                        
                        # Use the original agent's next_job_page method exactly
                        self.job_portal.jobs_page.next_job_page(
                            position, location, job_page_number
                        )
                        
                        TimeUtils.medium_sleep()
                        logger.info("Starting the application process for this page...")
                        
                        try:
                            jobs = self.job_portal.jobs_page.get_jobs_from_page(scroll=True)
                            if not jobs:
                                logger.info("No more jobs found on this page. Exiting loop.")
                                break
                        except Exception as e:
                            logger.error(f"Failed to retrieve jobs: {e}")
                            break
                        
                        try:
                            # Apply to jobs on this page like original agent
                            for job in jobs[:max_applications]:
                                results['total'] += 1
                                
                                # Check if we've reached max applications
                                if results['applied'] >= max_applications:
                                    logger.info(f"Reached maximum applications: {max_applications}")
                                    break
                                
                                # Create job context like original agent
                                job_context = self._create_job_context(job)
                                
                                # Check if job is suitable
                                if not self._is_job_suitable(job):
                                    results['skipped'] += 1
                                    self._save_job_result(job, 'skipped', 'Job not suitable')
                                    continue
                                
                                # Apply to job using original agent's methodology
                                success = await self._apply_to_single_job_original(job_context)
                                
                                if success:
                                    results['applied'] += 1
                                    self._save_job_result(job, 'success', 'Applied successfully')
                                else:
                                    results['failed'] += 1
                                    self._save_job_result(job, 'failed', 'Application failed')
                                
                                # Random delay between applications (30-120 seconds like original)
                                delay = random.uniform(30, 120)
                                await asyncio.sleep(delay)
                                
                                # Add timing delays like original agent
                                time_left = minimum_page_time - time.time()
                                if time_left > 0:
                                    logger.info(f"Sleeping for {time_left} seconds.")
                                    time.sleep(time_left)
                                    minimum_page_time = time.time() + minimum_time
                                if page_sleep % 5 == 0:
                                    sleep_time = random.randint(1, 5)
                                    logger.info(f"Sleeping for {sleep_time} minutes.")
                                    time.sleep(sleep_time)
                                    page_sleep += 1
                            
                            if results['applied'] >= max_applications:
                                break
                                
                        except Exception as e:
                            logger.error(f"Error during job application: {e}")
                            results['failed'] += 1
                            
                except Exception as e:
                    logger.error(f"Error processing {position} in {location}: {e}")
                    continue
            
            logger.info(f"Application results: {results}")
            return results
            
        except Exception as e:
            logger.error(f"Error in apply_to_jobs: {e}")
            raise

    def _create_job_context(self, job: Job):
        """Create job context like original agent."""
        from .data_models import JobApplication, JobContext
        
        # Create job application
        job_application = JobApplication(job=job)
        
        # Create job context
        job_context = JobContext(
            job=job,
            job_application=job_application
        )
        
        return job_context

    async def _apply_to_single_job_original(self, job_context) -> bool:
        """Apply to a single job using original agent's methodology."""
        try:
            job = job_context.job
            
            # Navigate to job page
            self.job_portal.job_page.navigate_to_job(job.link)
            
            # Get job details
            job_description = self.job_portal.job_page.get_job_description()
            job.set_job_description(job_description)
            
            # Check if we should apply
            if not self._should_apply_to_job(job):
                return False
            
            # Navigate to application page
            self.job_portal.application_page.navigate_to_application()
            
            # Fill application form using original agent's methodology
            await self._fill_application_form_original(job_context)
            
            # Submit application
            self.job_portal.application_page.click_submit_button()
            
            # Check for confirmation
            if not self.job_portal.application_page.application_submission_confirmation():
                raise Exception(f"Application submission confirmation is missing for job: {job}")
            
            # Save application
            self._save_application(job_context.job_application)
            
            return True
            
        except Exception as e:
            logger.error(f"Error applying to job {job.title}: {e}")
            return False

    def _save_application(self, job_application):
        """Save application like original agent using ApplicationSaver."""
        try:
            # Use ApplicationSaver like the original agent
            ApplicationSaver.save(job_application)
            logger.info(f"Application saved using ApplicationSaver for {job_application.job.title}")
                
        except Exception as e:
            logger.error(f"Error saving application: {e}")

    async def _fill_application_form_original(self, job_context):
        """Fill application form using original agent's methodology."""
        try:
            job = job_context.job
            
            # Handle multi-step forms like original agent
            while True:
                self._fill_up(job_context)
                
                # Handle security checks
                self._handle_security_checks()
                
                if self.job_portal.application_page.has_next_button():
                    self.job_portal.application_page.click_next_button()
                    self.job_portal.application_page.handle_errors()
                    TimeUtils.short_sleep()
                    
                elif self.job_portal.application_page.has_submit_button():
                    self.job_portal.application_page.click_submit_button()
                    TimeUtils.short_sleep()
                    return
                    
                else:
                    raise Exception(f"No next or submit button found, discarding application {job}")
                    
        except Exception as e:
            logger.error(f"Error filling application form: {e}")
            raise

    def _fill_up(self, job_context):
        """Fill up form elements like original agent."""
        try:
            # Get form elements
            form_elements = self.job_portal.application_page.get_form_elements()
            
            # Fill each element
            for element in form_elements:
                try:
                    if element['type'] == 'text' or element['type'] in ['email', 'password', 'number', 'tel', 'textarea']:
                        answer = self._get_ai_answer(element['question'], job_context.job)
                        self.job_portal.application_page.fill_text_field(element['selector'], answer)
                    elif element['type'] == 'select':
                        options = element['options']
                        answer = self._get_ai_answer(element['question'], job_context.job, options)
                        self.job_portal.application_page.select_option(element['selector'], answer)
                    elif element['type'] == 'file':
                        # Upload resume
                        resume_path = self.config.get('resume_path')
                        if resume_path:
                            self.job_portal.application_page.upload_file(element['selector'], resume_path)
                    
                    # Small delay between field fills
                    TimeUtils.tiny_sleep()
                    
                except Exception as e:
                    logger.error(f"Error filling form element {element.get('selector', 'unknown')}: {e}")
                    continue
                    
        except Exception as e:
            logger.error(f"Error in fill_up: {e}")

    def _handle_security_checks(self):
        """Handle security checks like original agent."""
        try:
            # Check for security checks and CAPTCHAs
            current_url = self.driver.current_url
            if "security" in current_url.lower() or "captcha" in current_url.lower():
                logger.warning("Security check detected. Please handle manually.")
                TimeUtils.short_sleep()
        except Exception:
            pass

    async def _apply_to_single_job(self, job: Job) -> bool:
        """Apply to a single job."""
        try:
            # Navigate to job page
            self.job_portal.job_page.navigate_to_job(job.link)
            
            # Get job details
            job_description = self.job_portal.job_page.get_job_description()
            job.set_job_description(job_description)
            
            # Check if we should apply
            if not self._should_apply_to_job(job):
                return False
            
            # Navigate to application page
            self.job_portal.application_page.navigate_to_application()
            
            # Fill application form
            await self._fill_application_form(job)
            
            # Submit application
            self.job_portal.application_page.submit_application()
            
            return True
            
        except Exception as e:
            logger.error(f"Error applying to job {job.title}: {e}")
            return False

    async def _fill_application_form(self, job: Job):
        """Fill application form with AI assistance."""
        try:
            # Get form elements
            form_elements = self.job_portal.application_page.get_form_elements()
            
            # Fill each element
            for element in form_elements:
                try:
                    if element['type'] == 'text':
                        answer = await self._get_ai_answer(element['question'], job)
                        self.job_portal.application_page.fill_text_field(element['selector'], answer)
                    elif element['type'] == 'select':
                        options = element['options']
                        answer = await self._get_ai_answer(element['question'], job, options)
                        self.job_portal.application_page.select_option(element['selector'], answer)
                    elif element['type'] == 'file':
                        # Upload resume
                        resume_path = self.config.get('resume_path')
                        if resume_path:
                            self.job_portal.application_page.upload_file(element['selector'], resume_path)
                    
                    # Small delay between field fills
                    await asyncio.sleep(random.uniform(1, 3))
                    
                except Exception as e:
                    logger.error(f"Error filling form element {element.get('selector', 'unknown')}: {e}")
                    continue
            
        except Exception as e:
            logger.error(f"Error filling application form: {e}")
            raise

    async def _get_ai_answer(self, question: str, job: Job, options: Optional[List[str]] = None) -> str:
        """Get AI answer for application question with caching."""
        try:
            # Check cache first like original agent
            cached_answer = ApplicationSaver.get_cached_answer(question)
            if cached_answer:
                logger.debug(f"Using cached answer for question: {question}")
                return cached_answer
            
            # Set current job for AI context
            self.ai_answerer.set_job(job)
            
            # Get answer from AI
            if options:
                answer = self.ai_answerer.answer_question_with_options(question, options)
            else:
                answer = self.ai_answerer.answer_question(question)
            
            # Cache the answer like original agent
            ApplicationSaver.save_answer_to_cache(question, answer, f"Job: {job.title} at {job.company}")
            
            return answer
            
        except Exception as e:
            logger.error(f"Error getting AI answer: {e}")
            return ""

    def _is_job_suitable(self, job: Job) -> bool:
        """Check if job is suitable based on preferences."""
        try:
            work_preferences = self.config.get('work_preferences', {})
            
            # Check location preferences
            if 'locations' in work_preferences:
                if not any(loc.lower() in job.location.lower() for loc in work_preferences['locations']):
                    return False
            
            # Check company blacklist
            if 'company_blacklist' in work_preferences:
                if job.company.lower() in [c.lower() for c in work_preferences['company_blacklist']]:
                    return False
            
            # Check title blacklist
            if 'title_blacklist' in work_preferences:
                if any(blacklisted.lower() in job.title.lower() for blacklisted in work_preferences['title_blacklist']):
                    return False
            
            # Check keywords whitelist
            if 'keywords_whitelist' in work_preferences and work_preferences['keywords_whitelist']:
                if not any(keyword.lower() in job.description.lower() for keyword in work_preferences['keywords_whitelist']):
                    return False
            
            return True
            
        except Exception as e:
            logger.error(f"Error checking job suitability: {e}")
            return True  # Default to suitable if error

    def _should_apply_to_job(self, job: Job) -> bool:
        """Check if we should apply to this job."""
        try:
            # Use AI to determine job suitability
            if self.ai_answerer:
                return self.ai_answerer.is_job_suitable(job)
            return True
        except Exception as e:
            logger.error(f"Error checking if should apply: {e}")
            return True

    def _save_jobs(self, jobs: List[Job], filename: str):
        """Save jobs to file."""
        try:
            jobs_data = []
            for job in jobs:
                jobs_data.append({
                    'title': job.title,
                    'company': job.company,
                    'location': job.location,
                    'link': job.link,
                    'description': job.description,
                    'categories': job.categories
                })
            
            with open(self.working_directory / filename, 'w') as f:
                json.dump(jobs_data, f, indent=2)
                
        except Exception as e:
            logger.error(f"Error saving jobs: {e}")

    def _save_job_result(self, job: Job, status: str, message: str):
        """Save job application result."""
        try:
            result = {
                'title': job.title,
                'company': job.company,
                'location': job.location,
                'link': job.link,
                'status': status,
                'message': message,
                'timestamp': datetime.now().isoformat()
            }
            
            filename = f"{status}.json"
            results_file = self.working_directory / filename
            
            # Load existing results
            results = []
            if results_file.exists():
                with open(results_file, 'r') as f:
                    results = json.load(f)
            
            # Add new result
            results.append(result)
            
            # Save results
            with open(results_file, 'w') as f:
                json.dump(results, f, indent=2)
                
        except Exception as e:
            logger.error(f"Error saving job result: {e}")

    def get_application_status(self) -> Dict[str, Any]:
        """Get current application status."""
        try:
            status = {
                'total_jobs': 0,
                'applied': 0,
                'failed': 0,
                'skipped': 0
            }
            
            # Count results from files
            for status_type in ['data', 'success', 'failed', 'skipped']:
                file_path = self.working_directory / f"{status_type}.json"
                if file_path.exists():
                    with open(file_path, 'r') as f:
                        data = json.load(f)
                        status[status_type] = len(data)
                        if status_type != 'data':
                            status['total_jobs'] += len(data)
            
            return status
            
        except Exception as e:
            logger.error(f"Error getting application status: {e}")
            return {'error': str(e)}

    def cleanup(self):
        """Clean up resources."""
        try:
            if self.driver:
                self.driver.quit()
                logger.info("Browser closed")
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")


# Global automation manager instance
_job_automation_manager: Optional[JobAutomationManager] = None


def get_job_automation_manager(config: Dict[str, Any]) -> JobAutomationManager:
    """Get job automation manager with config."""
    return JobAutomationManager(config)


def cleanup_job_automation_manager():
    """Clean up job automation manager."""
    global _job_automation_manager
    if _job_automation_manager:
        _job_automation_manager.cleanup()
        _job_automation_manager = None
