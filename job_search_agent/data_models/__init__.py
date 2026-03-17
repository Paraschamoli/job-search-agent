# |---------------------------------------------------------|
# |                                                         |
# |                 Give Feedback / Get Help                |
# | https://github.com/getbindu/Bindu/issues/new/choose    |
# |                                                         |
# |---------------------------------------------------------|
#
#  Thank you users! We ❤️ you! - 🌻

"""Data Models for Job Search Agent."""

from dataclasses import dataclass
from enum import Enum
from typing import List, Optional, Dict, Any
import yaml
from pathlib import Path


class JobState(Enum):
    """Job application states."""
    PENDING = "pending"
    APPLIED = "applied"
    FAILED = "failed"
    SKIPPED = "skipped"
    CONTINUE = "continue"


@dataclass
class Job:
    """Job data model."""
    title: str
    company: str
    location: str
    link: str
    description: str = ""
    job_state: str = JobState.PENDING.value
    recruiter_link: str = ""
    categories: Dict[str, Any] = None
    resume_path: str = ""
    cover_letter_path: str = ""
    summarize_job_description: str = ""
    
    def __post_init__(self):
        if self.categories is None:
            self.categories = {}
    
    def set_job_description(self, description: str):
        """Set job description."""
        self.description = description
    
    def set_summarize_job_description(self, summary: str):
        """Set summarized job description."""
        self.summarize_job_description = summary
    
    def set_recruiter_link(self, link: str):
        """Set recruiter link."""
        self.recruiter_link = link


@dataclass
class SelfIdentification:
    """Self identification data."""
    gender: str
    pronouns: str
    veteran: str
    disability: str
    ethnicity: str


@dataclass
class LegalAuthorization:
    """Legal authorization data."""
    eu_work_authorization: str
    us_work_authorization: str
    requires_us_visa: str
    legally_allowed_to_work_in_us: str
    requires_us_sponsorship: str
    requires_eu_visa: str
    legally_allowed_to_work_in_eu: str
    requires_eu_sponsorship: str
    canada_work_authorization: str
    requires_canada_visa: str
    legally_allowed_to_work_in_canada: str
    requires_canada_sponsorship: str
    uk_work_authorization: str
    requires_uk_visa: str
    legally_allowed_to_work_in_uk: str
    requires_uk_sponsorship: str


@dataclass
class WorkPreferences:
    """Work preferences data."""
    remote_work: str
    in_person_work: str
    open_to_relocation: str
    willing_to_complete_assessments: str
    willing_to_undergo_drug_tests: str
    willing_to_undergo_background_checks: str


@dataclass
class Availability:
    """Availability data."""
    notice_period: str


@dataclass
class SalaryExpectations:
    """Salary expectations data."""
    salary_range_usd: str


class JobApplicationProfile:
    """Job application profile data model."""
    
    def __init__(self, yaml_str: str):
        """Initialize from YAML string."""
        try:
            data = yaml.safe_load(yaml_str)
        except yaml.YAMLError as e:
            raise ValueError("Error parsing YAML file.") from e
        
        if not isinstance(data, dict):
            raise TypeError("YAML data must be a dictionary.")
        
        # Process self_identification
        self.self_identification = SelfIdentification(**data['self_identification'])
        
        # Process legal_authorization
        self.legal_authorization = LegalAuthorization(**data['legal_authorization'])
        
        # Process work_preferences
        self.work_preferences = WorkPreferences(**data['work_preferences'])
        
        # Process availability
        self.availability = Availability(**data['availability'])
        
        # Process salary_expectations
        self.salary_expectations = SalaryExpectations(**data['salary_expectations'])
    
    def __str__(self):
        """String representation of the profile."""
        def format_dataclass(obj):
            return "\n".join(f"{field.name}: {getattr(obj, field.name)}" for field in obj.__dataclass_fields__.values())
        
        return (f"Self Identification:\n{format_dataclass(self.self_identification)}\n\n"
                f"Legal Authorization:\n{format_dataclass(self.legal_authorization)}\n\n"
                f"Work Preferences:\n{format_dataclass(self.work_preferences)}\n\n"
                f"Availability: {self.availability.notice_period}\n\n"
                f"Salary Expectations: {self.salary_expectations.salary_range_usd}\n\n")


@dataclass
class JobApplication:
    """Job application data model."""
    job: Job
    application_data: List[Dict[str, Any]] = None
    resume_path: str = ""
    cover_letter_path: str = ""
    
    def __post_init__(self):
        if self.application_data is None:
            self.application_data = []
    
    def add_question_to_form(self, question: str):
        """Add question to form data."""
        self.application_data.append({"question": question, "answer": ""})
    
    def save_application_data(self, data: Dict[str, Any]):
        """Save application data."""
        self.application_data.append(data)


@dataclass
class JobContext:
    """Job context for application process."""
    job: Job = None
    job_application: JobApplication = None
    
    def __post_init__(self):
        if self.job_application is None and self.job is not None:
            self.job_application = JobApplication(self.job)


class Resume:
    """Resume data model."""
    
    def __init__(self, plain_text_resume: str):
        """Initialize resume from plain text."""
        data = yaml.safe_load(plain_text_resume)
        
        # Personal information
        self.personal_information = data.get('personal_information', {})
        
        # Education details
        self.education_details = data.get('education_details', [])
        
        # Experience details
        self.experience_details = data.get('experience_details', [])
        
        # Projects
        self.projects = data.get('projects', [])
        
        # Achievements
        self.achievements = data.get('achievements', [])
        
        # Certifications
        self.certifications = data.get('certifications', [])
        
        # Languages
        self.languages = data.get('languages', [])
        
        # Interests
        self.interests = data.get('interests', [])
        
        # Availability
        self.availability = data.get('availability', {})
        
        # Salary expectations
        self.salary_expectations = data.get('salary_expectations', {})
        
        # Self identification
        self.self_identification = data.get('self_identification', {})
        
        # Legal authorization
        self.legal_authorization = data.get('legal_authorization', {})
        
        # Work preferences
        self.work_preferences = data.get('work_preferences', {})


# Constants
SECRETS_YAML = "secrets.yaml"
WORK_PREFERENCES_YAML = "work_preferences.yaml"
PLAIN_TEXT_RESUME_YAML = "plain_text_resume.yaml"

COLLECT_MODE = "collectMode"
WORK_PREFERENCES = "work_preferences"
UPLOADS = "uploads"
OUTPUT_FILE_DIRECTORY = "outputFileDirectory"

LINKEDIN = "linkedin"
LEVER = "lever"
BRAVE = "brave"

TRACE = "TRACE"
DEBUG = "DEBUG"
INFO = "INFO"
SUCCESS = "SUCCESS"
WARNING = "WARNING"
ERROR = "ERROR"
CRITICAL = "CRITICAL"
