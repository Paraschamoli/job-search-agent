# |---------------------------------------------------------|
# |                                                         |
# |                 Give Feedback / Get Help                |
# | https://github.com/getbindu/Bindu/issues/new/choose    |
# |                                                         |
# |---------------------------------------------------------|
#
#  Thank you users! We ❤️ you! - 🌻

"""AI Answerer for Job Search Agent."""

from pydantic import BaseModel, Field
import textwrap
import re
import traceback
from copy import deepcopy
from typing import Optional, Tuple
from langchain_core.output_parsers import JsonOutputParser, StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from Levenshtein import distance
import logging

from .llm_manager import AIAdapter, TensorZeroChatModelWrapper
from .prompts import *
from ..data_models import Job, JobApplicationProfile

logger = logging.getLogger(__name__)


class WorkPreferenceMatch(BaseModel):
    """Work preference match model."""
    match: bool = Field(description="Whether work preferences match the job")
    reason: str = Field(description="Reason for mismatch if applicable")


class AiAnswerer:
    """AI-powered answerer for job application questions."""

    def __init__(self, config: dict, llm_api_key: str):
        """Initialize AI answerer."""
        self.ai_adapter = AIAdapter(config, llm_api_key)
        self.llm_cheap = TensorZeroChatModelWrapper(self.ai_adapter.model)
        
        # Configuration
        self.job_suitability_score = config.get('job_suitability_score', 7)

    @property
    def job_description(self):
        """Get job description."""
        return self.job.description

    @staticmethod
    def find_best_match(text: str, options: list[str]) -> str:
        """Find best matching option from list."""
        logger.debug(f"Finding best match for text: '{text}' in options: {options}")
        distances = [
            (option, distance(text.lower(), option.lower())) for option in options
        ]
        best_option = min(distances, key=lambda x: x[1])[0]
        logger.debug(f"Best match found: {best_option}")
        return best_option

    @staticmethod
    def _remove_placeholders(text: str) -> str:
        """Remove placeholders from text."""
        text = text.replace("PLACEHOLDER", "")
        return text.strip()

    @staticmethod
    def _preprocess_template_string(template: str) -> str:
        """Preprocess template string."""
        return textwrap.dedent(template)

    def set_resume(self, resume):
        """Set resume data."""
        logger.debug(f"Setting resume: {resume}")
        self.resume = resume

    def set_job(self, job: Job):
        """Set job data."""
        logger.debug(f"Setting job: {job}")
        self.job = job
        self.job.set_summarize_job_description(
            self.summarize_job_description(self.job.description)
        )

    def set_job_application_profile(self, job_application_profile: JobApplicationProfile):
        """Set job application profile."""
        logger.debug(f"Setting job application profile: {job_application_profile}")
        self.job_application_profile = job_application_profile

    def _clean_llm_output(self, output: str) -> str:
        """Clean LLM output."""
        return output.replace("*", "").replace("#", "").strip()

    def summarize_job_description(self, text: str) -> str:
        """Summarize job description."""
        logger.debug(f"Summarizing job description: {text}")
        prompts.summarize_prompt_template = self._preprocess_template_string(
            summarize_prompt_template
        )
        prompt = ChatPromptTemplate.from_template(prompts.summarize_prompt_template)
        chain = prompt | self.llm_cheap | StrOutputParser()
        raw_output = chain.invoke({"text": text})
        output = self._clean_llm_output(raw_output)
        logger.debug(f"Summary generated: {output}")
        return output

    def _create_chain(self, template: str):
        """Create processing chain."""
        logger.debug(f"Creating chain with template: {template}")
        prompt = ChatPromptTemplate.from_template(template)
        return prompt | self.llm_cheap | StrOutputParser()

    def answer_question_textual_wide_range(self, question: str) -> str:
        """Answer textual question from wide range of topics."""
        logger.debug(f"Answering textual question: {question}")
        chains = {
            "personal_information": self._create_chain(
                personal_information_template
            ),
            "self_identification": self._create_chain(
                self_identification_template
            ),
            "legal_authorization": self._create_chain(
                legal_authorization_template
            ),
            "work_preferences": self._create_chain(
                work_preferences_template
            ),
            "education_details": self._create_chain(
                education_details_template
            ),
            "experience_details": self._create_chain(
                experience_details_template
            ),
            "projects": self._create_chain(projects_template),
            "availability": self._create_chain(availability_template),
            "salary_expectations": self._create_chain(
                salary_expectations_template
            ),
            "certifications": self._create_chain(
                certifications_template
            ),
            "languages": self._create_chain(languages_template),
            "interests": self._create_chain(interests_template),
            "cover_letter": self._create_chain(coverletter_template),
        }

        prompt = ChatPromptTemplate.from_template(determine_section_template)
        chain = prompt | self.llm_cheap | StrOutputParser()
        raw_output = chain.invoke({"question": question})
        output = self._clean_llm_output(raw_output)

        match = re.search(
            r"(Personal information|Self Identification|Legal Authorization|Work Preferences|Education "
            r"Details|Experience Details|Projects|Availability|Salary "
            r"Expectations|Certifications|Languages|Interests|Cover letter)",
            output,
            re.IGNORECASE,
        )
        if not match:
            raise ValueError("Could not extract section name from the response.")

        section_name = match.group(1).lower().replace(" ", "_")

        if section_name == "cover_letter":
            chain = chains.get(section_name)
            raw_output = chain.invoke(
                {
                    "resume": self.resume,
                    "job_description": self.job_description,
                    "company": self.job.company,
                }
            )
            output = self._clean_llm_output(raw_output)
            logger.debug(f"Cover letter generated: {output}")
            return output
            
        resume_section = getattr(self.resume, section_name, None) or getattr(
            self.job_application_profile, section_name, None
        )
        if resume_section is None:
            logger.error(
                f"Section '{section_name}' not found in either resume or job_application_profile."
            )
            raise ValueError(
                f"Section '{section_name}' not found in either resume or job_application_profile."
            )
        chain = chains.get(section_name)
        if chain is None:
            logger.error(f"Chain not defined for section '{section_name}'")
            raise ValueError(f"Chain not defined for section '{section_name}'")
        raw_output = chain.invoke(
            {"resume_section": resume_section, "question": question}
        )
        output = self._clean_llm_output(raw_output)
        logger.debug(f"Question answered: {output}")
        return output

    def answer_question_numeric(
        self, question: str, default_experience: str = "3"
    ) -> str:
        """Answer numeric question."""
        logger.debug(f"Answering numeric question: {question}")
        func_template = self._preprocess_template_string(
            numeric_question_template
        )
        prompt = ChatPromptTemplate.from_template(func_template)
        chain = prompt | self.llm_cheap | StrOutputParser()
        raw_output_str = chain.invoke(
            {
                "resume_educations": self.resume.education_details,
                "resume_jobs": self.resume.experience_details,
                "resume_projects": self.resume.projects,
                "question": question,
            }
        )
        output_str = self._clean_llm_output(raw_output_str)
        logger.debug(f"Raw output for numeric question: {output_str}")
        try:
            output = self._extract_number_from_string(output_str)
            logger.debug(f"Extracted number: {output}")
        except ValueError:
            logger.warning(
                f"Failed to extract number, using default experience: {default_experience}"
            )
            output = default_experience
        return output

    def _extract_number_from_string(self, output_str):
        """Extract number from string."""
        logger.debug(f"Extracting number from string: {output_str}")
        numbers = re.findall(r"\d+", output_str)
        if numbers:
            logger.debug(f"Numbers found: {numbers}")
            return str(numbers[0])
        else:
            logger.error("No numbers found in the string")
            raise ValueError("No numbers found in the string")

    def answer_question_from_options(self, question: str, options: list[str]) -> str:
        """Answer question from multiple choice options."""
        logger.debug(f"Answering question from options: {question}")
        func_template = self._preprocess_template_string(options_template)
        prompt = ChatPromptTemplate.from_template(func_template)
        chain = prompt | self.llm_cheap | StrOutputParser()
        raw_output_str = chain.invoke(
            {
                "resume": self.resume,
                "job_application_profile": self.job_application_profile,
                "question": question,
                "options": options,
            }
        )
        output_str = self._clean_llm_output(raw_output_str)
        logger.debug(f"Raw output for options question: {output_str}")
        best_option = self.find_best_match(output_str, options)
        logger.debug(f"Best option determined: {best_option}")
        return best_option

    def determine_resume_or_cover(self, phrase: str) -> str:
        """Determine if phrase refers to resume or cover letter."""
        logger.debug(
            f"Determining if phrase refers to resume or cover letter: {phrase}"
        )
        prompt = ChatPromptTemplate.from_template(
            resume_or_cover_letter_template
        )
        chain = prompt | self.llm_cheap | StrOutputParser()
        raw_response = chain.invoke({"phrase": phrase})
        response = self._clean_llm_output(raw_response)
        logger.debug(f"Response for resume_or_cover: {response}")
        if "resume" in response:
            return "resume"
        elif "cover" in response:
            return "cover"
        else:
            return "resume"

    def is_work_preferences_match(self, job: Job, work_preferences: dict) -> bool:
        """Determine if work preferences match the job."""
        logger.debug("Checking if work preferences match")

        # Create proper JSON parser with the expected schema
        parser = JsonOutputParser(pydantic_object=WorkPreferenceMatch)

        # Get format instructions for the parser
        format_instructions = parser.get_format_instructions()

        # Update the prompt to include parser instructions
        prompt = ChatPromptTemplate.from_template(
            is_work_preferences_match_template + "\n{format_instructions}"
        )

        # Build the chain with the parser
        chain = prompt | self.llm_cheap | parser

        # Create a copy of work_preferences to avoid modifying the input
        combined_preferences = work_preferences.copy()
        combined_preferences.update(self.job_application_profile.work_preferences.__dict__)

        # Copy job object to avoid modifying the input, saving input tokens
        job_copy = deepcopy(job)
        job_copy.description = ""
        job_copy.summarize_job_description = ""

        try:
            # Execute the chain with the format instructions
            output = chain.invoke(
                {
                    "work_preferences": combined_preferences,
                    "job": job_copy,
                    "format_instructions": format_instructions
                }
            )

            logger.debug(f"Work preferences match output: {output}")

            work_preferences_match = WorkPreferenceMatch(**output)

            return work_preferences_match.match
        except Exception as e:
            logger.error(f"Error in work preferences matching: {e} {traceback.format_exc()} ")
            return True

    def is_job_suitable(self, work_preferences: dict) -> Tuple[bool, Optional[int], Optional[str]]:
        """Determine if job is suitable based on score and reasoning."""
        logger.info("Checking if job is suitable")

        # Create the prompt and process it through the chain
        prompt = ChatPromptTemplate.from_template(is_relavant_position_template)
        chain = prompt | self.llm_cheap | StrOutputParser()

        # Invoke the chain with resume and job description
        raw_output = chain.invoke(
            {
                "resume": self.resume,
                "job_description": self.job_description,
                "work_preferences": work_preferences
            }
        )

        # Clean and process LLM output
        output = self._clean_llm_output(raw_output)
        logger.debug(f"Job suitability output: {output}")

        try:
            # Extract score and reasoning using regex
            score_match = re.search(r"Score:\s*(\d+)", output, re.IGNORECASE)
            reasoning_match = re.search(r"Reasoning:\s*(.+)", output, re.IGNORECASE | re.DOTALL)

            score = int(score_match.group(1)) if score_match else None
            reasoning = reasoning_match.group(1).strip() if reasoning_match else None
        except AttributeError:
            logger.warning(
                "Failed to extract score or reasoning from LLM. "
                "Proceeding with application, but job may or may not be suitable."
            )
            return True, None, None

        logger.info(f"Job suitability score: {score}")

        # Determine suitability based on the score
        is_suitable = score is not None and score >= self.job_suitability_score

        if not is_suitable:
            logger.debug(f"Job is not suitable: {reasoning}")

        return is_suitable, score, reasoning
