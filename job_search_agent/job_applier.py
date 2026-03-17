# |---------------------------------------------------------|
# |                                                         |
# |                 Give Feedback / Get Help                |
# | https://github.com/getbindu/Bindu/issues/new/choose    |
# |                                                         |
# |---------------------------------------------------------|
#
#  Thank you users! We ❤️ you! - 🌻

"""Job Applier - Handles individual job applications."""

import base64
import json
import os
import random
import re
import time
import traceback
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Tuple
import logging

from selenium.webdriver.remote.webelement import WebElement
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.pdfbase.pdfmetrics import stringWidth

from .data_models import Job, JobApplicationProfile, JobContext, JobApplication
from .job_portals.base_job_portal import BaseJobPortal
from .llm.ai_answerer import AiAnswerer
from .utils import TimeUtils, BrowserUtils, RegexUtils

logger = logging.getLogger(__name__)


class JobApplier:
    """Handles job applications."""
    
    def __init__(
        self,
        job_portal: BaseJobPortal,
        resume_path: Optional[str],
        ai_answerer: AiAnswerer,
        work_preferences: dict,
        output_directory: Path
    ):
        """Initialize job applier."""
        logger.debug("Initializing JobApplier")
        self.job_page = job_portal.job_page
        self.job_application_page = job_portal.application_page
        self.job_portal = job_portal
        self.resume_path = resume_path
        self.ai_answerer = ai_answerer
        self.work_preferences = work_preferences
        self.output_directory = output_directory
        self.keywords_whitelist = work_preferences.get("keywords_whitelist", [])
        self.current_job: Optional[Job] = None
        logger.debug("JobApplier initialized successfully")

    def apply_to_job(self, job: Job) -> None:
        """Apply to a job."""
        logger.debug(f"Applying to job: {job}")
        try:
            self.job_apply(job)
            logger.info(f"Successfully applied to job: {job.title}")
        except Exception as e:
            logger.error(f"Failed to apply to job: {job.title}, error: {str(e)}")
            raise

    def job_apply(self, job: Job):
        """Apply to a specific job."""
        self.job_page.goto_job_page(job)
        
        logger.debug(f"Starting job application for job: {job}")
        job_context = JobContext()
        job_context.job = job
        job_context.job_application = JobApplication(job)
        TimeUtils.short_sleep()
        
        try:
            # Get job information
            job_description = self.job_page.get_job_description(job)
            logger.debug(f"Job description set: {job_description[:100]}")
            job.set_job_description(job_description)
            
            recruiter_link = self.job_page.get_recruiter_link()
            job.set_recruiter_link(recruiter_link)
            
            job.location = self.job_page.get_location()
            job.categories = self.job_page.get_job_categories()
            
            self.current_job = job
            
            # Set job information for AI answerer
            logger.debug("Passing job information to AI Answerer")
            self.ai_answerer.set_job(job)
            
            # Check keywords whitelist
            keywords_whitelist_check, _ = self._check_keywords_whitelist(job)
            
            # Check work preferences match
            if not self.ai_answerer.is_work_preferences_match(job, self.work_preferences):
                logger.debug(f"Work preferences didn't match for {job.title} at {job.company}")
                raise Exception(f"Work preferences didn't match, job: {job.title} at {job.company}")
            
            if not keywords_whitelist_check:
                logger.debug(f"Job description keywords not found for {job.title} at {job.company}")
                raise Exception(f"Keywords whitelist didn't pass, keywords:{self.keywords_whitelist}")
            
            # Check job suitability
            is_suitable, score, reasoning = self.ai_answerer.is_job_suitable(self.work_preferences)
            if not is_suitable:
                raise Exception(f"Job is not suitable, got score {score}, reasoning: {reasoning}")
            
            # Start application process
            self.job_page.click_apply_button(job_context)
            TimeUtils.short_sleep()
            
            logger.debug("Filling out application form")
            self._fill_application_form(job_context)
            logger.debug(f"Job application process completed successfully for job: {job}")
            
        except Exception as e:
            logger.error(f"Failed to apply to job: {job}, error: {str(e)}")
            
            # Try to save progress if possible
            if self.job_application_page.has_save_button():
                logger.debug("Saving application progress")
                self.job_application_page.save()
            
            raise e

    def _check_keywords_whitelist(self, job: Job) -> Tuple[bool, Optional[str]]:
        """Check if job description contains keywords."""
        logger.debug(f"Checking job description for keywords: {self.keywords_whitelist}")
        try:
            description_text = job.description.lower()
            
            if not self.keywords_whitelist:
                logger.debug("No keywords specified for job description check")
                return True, None
            
            for keyword in self.keywords_whitelist:
                if keyword.lower() in description_text:
                    logger.debug(f"Found keyword '{keyword}' in job description")
                    return True, None
            
            logger.debug("No matching keywords found in job description")
            return False, "No matching keywords found in job description"
            
        except Exception as e:
            logger.error(f"Error checking job description keywords: {e}")
            return True, None

    def _fill_application_form(self, job_context: JobContext):
        """Fill out the application form."""
        job = job_context.job
        logger.debug(f"Filling out application form for job: {job}")
        
        while True:
            self.fill_up(job_context)
            BrowserUtils.handle_security_checks()
            
            if self.job_application_page.has_next_button():
                self.job_application_page.click_next_button()
                self.job_application_page.handle_errors()
                TimeUtils.short_sleep()
            
            elif self.job_application_page.has_submit_button():
                self.job_application_page.click_submit_button()
                
                # Save application data
                self._save_application_data(job_context.job_application)
                BrowserUtils.handle_security_checks()
                logger.debug("Application form submitted")
                
                TimeUtils.short_sleep()
                
                if not self.job_application_page.application_submission_confirmation():
                    raise Exception(f"Application submission confirmation is missing for job: {job}")
                
                logger.debug("Application submission confirmed")
                return
            
            else:
                logger.warning(f"Submit button not found, discarding application {job}")
                raise Exception(f"No next or submit button found, discarding application {job}")

    def fill_up(self, job_context: JobContext) -> None:
        """Fill up form sections."""
        job = job_context.job
        logger.debug(f"Filling up form sections for job: {job}")
        
        form_sections = self.job_application_page.get_form_sections()
        
        try:
            for form_section in form_sections:
                self._process_form_section(form_section=form_section, job_context=job_context)
        
        except Exception as e:
            logger.error(f"Failed to fill up form sections: {e}")
            raise e

    def _process_form_section(self, job_context: JobContext, form_section: WebElement) -> None:
        """Process a form section."""
        logger.debug("Processing form section")
        form_elements = self.job_application_page.get_input_elements(form_section=form_section)
        
        for form_element in form_elements:
            logger.debug(f"Processing form element with text: {form_element.text}")
            job_context.job_application.add_question_to_form(form_element.text)
            self._process_form_element(job_context, form_element)

    def _process_form_element(self, job_context: JobContext, form_element: WebElement) -> None:
        """Process individual form element."""
        logger.debug("Processing form element")
        
        BrowserUtils.handle_security_checks()
        TimeUtils.tiny_sleep()
        
        self.job_application_page.wait_until_ready()
        
        if self.job_application_page.is_upload_field(form_element):
            self._handle_upload_fields(form_element, job_context)
            return
        
        if self.job_application_page.is_terms_of_service(form_element):
            logger.debug("Handling terms of service")
            self.job_application_page.accept_terms_of_service(form_element)
            return
        
        if self.job_application_page.is_radio_question(form_element):
            self._handle_radio_question(job_context, form_element)
            logger.debug("Handled radio button")
            return
        
        if self.job_application_page.is_textbox_question(form_element):
            self._handle_textbox_question(job_context, form_element)
            logger.debug("Handled textbox question")
            return
        
        if self.job_application_page.is_dropdown_question(form_element):
            self._handle_dropdown_question(job_context, form_element)
            logger.debug("Handled dropdown question")
            return
        
        logger.warning("No matching form element found")

    def _handle_upload_fields(self, element: WebElement, job_context: JobContext):
        """Handle file upload fields."""
        logger.debug("Handling upload field")
        
        file_upload_element_heading = self.job_application_page.get_upload_element_heading(element)
        logger.debug(f"File upload element heading: {file_upload_element_heading}")
        
        output = self.ai_answerer.determine_resume_or_cover(file_upload_element_heading)
        logger.debug(f"Output from LLM: {output}")
        
        if "resume" in output:
            logger.debug("Uploading resume")
            if self.resume_path and os.path.isfile(self.resume_path):
                resume_file_path = os.path.abspath(self.resume_path)
                self.job_application_page.upload_file(element, resume_file_path)
                job_context.job.resume_path = resume_file_path
                job_context.job_application.resume_path = resume_file_path
                job_context.job_application.save_application_data({
                    "type": "resume",
                    "question": "Resume",
                    "answer": resume_file_path
                })
                logger.debug(f"Resume uploaded from path: {resume_file_path}")
            else:
                logger.debug("Resume path not found or invalid, generating new resume")
                self._create_and_upload_resume(element, job_context)
        
        elif "cover" in output:
            logger.debug("Uploading cover letter")
            self._create_and_upload_cover_letter(element, job_context)
        
        logger.debug("Finished handling upload field")

    def _create_and_upload_resume(self, element, job_context: JobContext):
        """Create and upload a resume."""
        logger.debug("Creating and uploading resume (placeholder)")
        # This would integrate with a resume generation service
        # For now, create a placeholder
        folder_path = "generated_cv"
        os.makedirs(folder_path, exist_ok=True)
        
        timestamp = int(time.time())
        file_path_pdf = os.path.join(folder_path, f"CV_{timestamp}.pdf")
        
        # Create a simple placeholder PDF
        c = canvas.Canvas(file_path_pdf, pagesize=A4)
        c.drawString(100, 750, f"Resume for {job_context.job.title} at {job_context.job.company}")
        c.save()
        
        self.job_application_page.upload_file(element, file_path_pdf)
        logger.debug(f"Placeholder resume created and uploaded: {file_path_pdf}")

    def _create_and_upload_cover_letter(self, element: WebElement, job_context: JobContext):
        """Create and upload a cover letter."""
        logger.debug("Creating and uploading cover letter")
        
        cover_letter_text = self.ai_answerer.answer_question_textual_wide_range("Write a cover letter")
        
        folder_path = "generated_cv"
        os.makedirs(folder_path, exist_ok=True)
        
        timestamp = int(time.time())
        file_path_pdf = os.path.join(folder_path, f"Cover_Letter_{timestamp}.pdf")
        
        c = canvas.Canvas(file_path_pdf, pagesize=A4)
        page_width, page_height = A4
        text_object = c.beginText(50, page_height - 50)
        text_object.setFont("Helvetica", 12)
        
        max_width = page_width - 100
        bottom_margin = 50
        
        def split_text_by_width(text, font, font_size, max_width):
            wrapped_lines = []
            for line in text.splitlines():
                if stringWidth(line, font, font_size) > max_width:
                    words = line.split()
                    new_line = ""
                    for word in words:
                        if stringWidth(new_line + word + " ", font, font_size) <= max_width:
                            new_line += word + " "
                        else:
                            wrapped_lines.append(new_line.strip())
                            new_line = word + " "
                    wrapped_lines.append(new_line.strip())
                else:
                    wrapped_lines.append(line)
            return wrapped_lines
        
        lines = split_text_by_width(cover_letter_text, "Helvetica", 12, max_width)
        
        for line in lines:
            text_height = text_object.getY()
            if text_height > bottom_margin:
                text_object.textLine(line)
            else:
                c.drawText(text_object)
                c.showPage()
                text_object = c.beginText(50, page_height - 50)
                text_object.setFont("Helvetica", 12)
                text_object.textLine(line)
        
        c.drawText(text_object)
        c.save()
        
        self.job_application_page.upload_file(element, file_path_pdf)
        job_context.job.cover_letter_path = file_path_pdf
        job_context.job_application.cover_letter_path = file_path_pdf
        logger.debug(f"Cover letter created and uploaded: {file_path_pdf}")

    def _handle_radio_question(self, job_context: JobContext, form_element: WebElement):
        """Handle radio button questions."""
        from .job_portals.application_form_elements import SelectQuestion
        
        radio_question = self.job_application_page.web_element_to_radio_question(form_element)
        question_text = radio_question.question
        options = radio_question.options
        
        answer = self.ai_answerer.answer_question_from_options(question_text, options)
        self.job_application_page.select_radio_option(form_element, answer)
        
        job_context.job_application.save_application_data({
            "type": "radio",
            "question": question_text,
            "answer": answer
        })
        logger.debug("Selected radio answer")

    def _handle_textbox_question(self, job_context: JobContext, form_element: WebElement):
        """Handle textbox questions."""
        from .job_portals.application_form_elements import TextBoxQuestion, TextBoxQuestionType
        
        textbox_question = self.job_application_page.web_element_to_textbox_question(form_element)
        question_text = textbox_question.question
        question_type = textbox_question.type
        is_cover_letter = "cover letter" in question_text.lower()
        is_numeric = question_type is TextBoxQuestionType.NUMERIC
        
        if is_numeric:
            answer = self.ai_answerer.answer_question_numeric(question_text)
            logger.debug(f"Generated numeric answer: {answer}")
        else:
            answer = self.ai_answerer.answer_question_textual_wide_range(question_text)
            logger.debug(f"Generated textual answer: {answer}")
        
        self.job_application_page.fill_textbox_question(form_element, answer)
        logger.debug("Entered answer into textbox")
        
        job_context.job_application.save_application_data({
            "type": question_type.value,
            "question": question_text,
            "answer": answer
        })

    def _handle_dropdown_question(self, job_context: JobContext, form_element: WebElement):
        """Handle dropdown questions."""
        dropdown = self.job_application_page.web_element_to_dropdown_question(form_element)
        question_text = dropdown.question
        options = dropdown.options
        
        answer = self.ai_answerer.answer_question_from_options(question_text, options)
        self.job_application_page.select_dropdown_option(form_element, answer)
        
        job_context.job_application.save_application_data({
            "type": "dropdown",
            "question": question_text,
            "answer": answer,
        })
        logger.debug(f"Selected dropdown answer: {answer}")

    def _save_application_data(self, job_application: JobApplication):
        """Save application data to file."""
        try:
            file_path = self.output_directory / f"application_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            
            data = {
                "job": job_application.job.__dict__,
                "application_data": job_application.application_data,
                "resume_path": job_application.resume_path,
                "cover_letter_path": job_application.cover_letter_path,
                "timestamp": datetime.now().isoformat()
            }
            
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=4, default=str)
            
            logger.debug(f"Application data saved to: {file_path}")
        except Exception as e:
            logger.error(f"Error saving application data: {e}")
