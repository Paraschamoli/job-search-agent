# |---------------------------------------------------------|
# |                                                         |
# |                 Give Feedback / Get Help                |
# | https://github.com/getbindu/Bindu/issues/new/choose    |
# |                                                         |
# |---------------------------------------------------------|
#
#  Thank you users! We ❤️ you - 🌻

"""Application Saver - Matches original agent functionality."""

import json
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any

from ..data_models import JobApplication

logger = logging.getLogger(__name__)


class ApplicationSaver:
    """Saves job applications like the original agent."""
    
    ANSWERS_CACHE_FILE = Path("data_folder/output/answers_cache.json")
    
    @staticmethod
    def save(job_application: JobApplication):
        """Save job application like the original agent."""
        try:
            # Create application data
            application_data = {
                'job_title': job_application.job.title,
                'company': job_application.job.company,
                'location': job_application.job.location,
                'link': job_application.job.link,
                'application_data': job_application.application_data,
                'timestamp': datetime.now().isoformat(),
                'status': 'submitted'
            }
            
            # Save to applications file
            applications_file = Path("data_folder/output/applications.json")
            applications_file.parent.mkdir(parents=True, exist_ok=True)
            
            # Load existing applications
            applications = []
            if applications_file.exists():
                with open(applications_file, 'r') as f:
                    applications = json.load(f)
            
            # Add new application
            applications.append(application_data)
            
            # Save applications
            with open(applications_file, 'w') as f:
                json.dump(applications, f, indent=2)
            
            logger.info(f"Application saved for {job_application.job.title} at {job_application.job.company}")
            
        except Exception as e:
            logger.error(f"Error saving application: {e}")
    
    @staticmethod
    def load_answers_from_json() -> List[Dict[str, Any]]:
        """Load answers from JSON cache like the original agent."""
        try:
            if ApplicationSaver.ANSWERS_CACHE_FILE.exists():
                with open(ApplicationSaver.ANSWERS_CACHE_FILE, 'r') as f:
                    data = json.load(f)
                    if not isinstance(data, list):
                        logger.warning("JSON file format is incorrect. Expected a list of questions.")
                        return []
                    logger.debug("Questions loaded successfully from JSON")
                    return data
            else:
                logger.warning("Answers cache file not found, returning empty list")
                return []
        except Exception as e:
            logger.error(f"Error loading answers from JSON: {e}")
            return []
    
    @staticmethod
    def save_answer_to_cache(question: str, answer: str, context: str = ""):
        """Save answer to cache like the original agent."""
        try:
            answers = ApplicationSaver.load_answers_from_json()
            
            # Check if answer already exists
            for item in answers:
                if item.get("question") == question:
                    logger.debug(f"Answer already exists for question: {question}")
                    return
            
            # Add new answer
            new_answer = {
                "question": question,
                "answer": answer,
                "context": context,
                "timestamp": datetime.now().isoformat()
            }
            
            answers.append(new_answer)
            
            # Save to cache
            ApplicationSaver.ANSWERS_CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
            with open(ApplicationSaver.ANSWERS_CACHE_FILE, 'w') as f:
                json.dump(answers, f, indent=2)
            
            logger.debug(f"Answer saved to cache for question: {question}")
            
        except Exception as e:
            logger.error(f"Error saving answer to cache: {e}")
    
    @staticmethod
    def get_cached_answer(question: str) -> str:
        """Get cached answer for a question."""
        try:
            answers = ApplicationSaver.load_answers_from_json()
            
            for item in answers:
                if item.get("question") == question:
                    logger.debug(f"Found cached answer for question: {question}")
                    return item.get("answer", "")
            
            return ""
            
        except Exception as e:
            logger.error(f"Error getting cached answer: {e}")
            return ""
