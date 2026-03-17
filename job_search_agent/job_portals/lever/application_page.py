# |---------------------------------------------------------|
# |                                                         |
# |                 Give Feedback / Get Help                |
# | https://github.com/getbindu/Bindu/issues/new/choose    |
# |                                                         |
# |---------------------------------------------------------|
#
#  Thank you users! We ❤️ you - 🌻

"""Lever Application Page - Matches original agent functionality."""

import time
from typing import Dict, Any
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from selenium.webdriver.remote.webelement import WebElement
import logging

from ..base_job_portal import BaseApplicationPage
from ...data_models import JobContext, JobApplication
from ...utils import TimeUtils
from ..application_form_elements import SelectQuestion, TextBoxQuestion, TextBoxQuestionType

logger = logging.getLogger(__name__)


class LeverApplicationPage(BaseApplicationPage):
    """Lever application page with full functionality."""

    def __init__(self, driver):
        """Initialize application page."""
        super().__init__(driver)

    def navigate_to_application(self):
        """Navigate to application page from job page."""
        try:
            # Look for "Apply" button on job page
            apply_button = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "a:contains('Apply'), .apply-button, [data-qa='apply']"))
            )
            apply_button.click()
            
            # Wait for application page to load
            TimeUtils.medium_sleep()
            
            logger.info("Navigated to application page")
            
        except TimeoutException:
            logger.warning("Apply button not found on job page")
            raise Exception("Apply button not found")

    def wait_until_ready(self):
        """Wait until page is ready."""
        try:
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "form, .application-form, .posting-apply"))
            )
        except TimeoutException:
            logger.warning("Application form not found within timeout")

    def has_next_button(self) -> bool:
        """Check if next button exists."""
        try:
            next_button = self.driver.find_element(By.CSS_SELECTOR, "button:contains('Next'), .next-button, [data-qa='next']")
            return next_button.is_displayed() and next_button.is_enabled()
        except NoSuchElementException:
            return False

    def has_submit_button(self) -> bool:
        """Check if submit button exists."""
        try:
            submit_button = self.driver.find_element(By.CSS_SELECTOR, "button:contains('Submit'), .submit-button, [data-qa='submit']")
            return submit_button.is_displayed() and submit_button.is_enabled()
        except NoSuchElementException:
            return False

    def click_next_button(self):
        """Click next button."""
        try:
            next_button = self.driver.find_element(By.CSS_SELECTOR, "button:contains('Next'), .next-button, [data-qa='next']")
            next_button.click()
            TimeUtils.short_sleep()
            self.handle_errors()
        except Exception as e:
            logger.error(f"Error clicking next button: {e}")
            raise

    def click_submit_button(self):
        """Click submit button and handle real submission."""
        try:
            submit_button = self.driver.find_element(By.CSS_SELECTOR, "button:contains('Submit'), .submit-button, [data-qa='submit'], button[type='submit']")
            submit_button.click()
            TimeUtils.short_sleep()
            
            # Wait for submission confirmation
            self._wait_for_submission_confirmation()
            
        except Exception as e:
            logger.error(f"Error clicking submit button: {e}")
            raise

    def _wait_for_submission_confirmation(self):
        """Wait for real submission confirmation."""
        try:
            # Look for various confirmation indicators
            confirmation_selectors = [
                ".application-success",
                ".application-confirmed", 
                ".success-message",
                ".confirmation",
                "[data-qa='application-success']",
                ".thank-you-message"
            ]
            
            for selector in confirmation_selectors:
                try:
                    WebDriverWait(self.driver, 10).until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                    )
                    logger.info(f"Application submission confirmed: {selector}")
                    return True
                except TimeoutException:
                    continue
            
            # Check for URL change as confirmation
            current_url = self.driver.current_url
            if "application" not in current_url.lower() or "thank" in current_url.lower():
                logger.info("Application submission confirmed by URL change")
                return True
                
            logger.warning("No clear submission confirmation found")
            return False
            
        except Exception as e:
            logger.error(f"Error waiting for submission confirmation: {e}")
            return False

    def handle_errors(self):
        """Handle page errors."""
        try:
            # Check for common error messages
            error_elements = self.driver.find_elements(By.CSS_SELECTOR, ".error-message, .alert, .notification")
            for error in error_elements:
                logger.warning(f"Page error: {error.text}")
        except Exception:
            pass

    def application_submission_confirmation(self) -> bool:
        """Check if application was submitted successfully."""
        try:
            # Look for success message or confirmation
            success_elements = self.driver.find_elements(By.CSS_SELECTOR, ".success-message, .confirmation, .application-confirmed")
            return len(success_elements) > 0
        except Exception:
            return False

    def get_form_elements(self) -> list:
        """Get all form elements for filling."""
        form_elements = []
        
        try:
            # Find all input elements
            inputs = self.driver.find_elements(By.CSS_SELECTOR("input, textarea, select"))
            
            for element in inputs:
                try:
                    element_data = {
                        'selector': self._get_element_selector(element),
                        'type': self._get_element_type(element),
                        'question': self._get_element_question(element),
                        'options': self._get_element_options(element) if element.tag_name.lower() == 'select' else None
                    }
                    form_elements.append(element_data)
                except Exception as e:
                    logger.error(f"Error processing form element: {e}")
                    continue
        
        except Exception as e:
            logger.error(f"Error getting form elements: {e}")
        
        return form_elements

    def _get_element_selector(self, element: WebElement) -> str:
        """Get CSS selector for element."""
        try:
            # Try to get a unique identifier
            element_id = element.get_attribute('id')
            if element_id:
                return f"#{element_id}"
            
            element_name = element.get_attribute('name')
            if element_name:
                return f"[name='{element_name}']"
            
            # Use CSS path as fallback
            element_class = element.get_attribute('class')
            if element_class:
                classes = element_class.split()
                return f".{classes[0]}"
            
            return "input"
        except:
            return "input"

    def _get_element_type(self, element: WebElement) -> str:
        """Get element type."""
        tag = element.tag_name.lower()
        
        if tag == 'select':
            return 'select'
        elif tag == 'textarea':
            return 'textarea'
        elif tag == 'input':
            input_type = element.get_attribute('type', 'text')
            if input_type in ['email', 'password', 'number', 'tel']:
                return input_type
            return 'text'
        
        return 'text'

    def _get_element_question(self, element: WebElement) -> str:
        """Get question text for element."""
        try:
            # Look for associated label
            element_id = element.get_attribute('id')
            if element_id:
                label = self.driver.find_element(By.CSS_SELECTOR(f"label[for='{element_id}']"))
                return label.text.strip()
            
            # Look for nearby text or placeholder
            placeholder = element.get_attribute('placeholder')
            if placeholder:
                return placeholder.strip()
            
            # Look for aria-label
            aria_label = element.get_attribute('aria-label')
            if aria_label:
                return aria_label.strip()
            
            return element.get_attribute('name', '').strip()
        except:
            return ""

    def _get_element_options(self, element: WebElement) -> list:
        """Get options for select element."""
        try:
            options = element.find_elements(By.TAG_NAME, 'option')
            return [option.text.strip() for option in options if option.text.strip()]
        except:
            return []

    def fill_text_field(self, selector: str, text: str):
        """Fill text field with given text."""
        try:
            element = self.driver.find_element(By.CSS_SELECTOR, selector)
            element.clear()
            element.send_keys(text)
            TimeUtils.tiny_sleep()
        except Exception as e:
            logger.error(f"Error filling text field {selector}: {e}")
            raise

    def select_option(self, selector: str, value: str):
        """Select option in dropdown."""
        try:
            element = self.driver.find_element(By.CSS_SELECTOR, selector)
            from selenium.webdriver.support.ui import Select
            select = Select(element)
            select.select_by_visible_text(value)
            TimeUtils.tiny_sleep()
        except Exception as e:
            logger.error(f"Error selecting option {selector}: {e}")
            raise

    def upload_file(self, selector: str, file_path: str):
        """Upload file."""
        try:
            element = self.driver.find_element(By.CSS_SELECTOR, selector)
            element.send_keys(file_path)
            TimeUtils.short_sleep()
        except Exception as e:
            logger.error(f"Error uploading file {selector}: {e}")
            raise

    def click_next_button(self) -> None:
        """Click next button."""
        try:
            next_button = self.driver.find_element(By.CSS_SELECTOR, "button:contains('Next'), .next-button, [data-qa='next']")
            next_button.click()
            TimeUtils.short_sleep()
        except NoSuchElementException:
            logger.warning("Next button not found")

    def has_submit_button(self) -> bool:
        """Check if submit button exists."""
        try:
            submit_button = self.driver.find_element(By.CSS_SELECTOR, "button:contains('Submit'), .submit-button, [data-qa='submit'], button[type='submit']")
            return submit_button.is_displayed() and submit_button.is_enabled()
        except NoSuchElementException:
            return False

    def click_submit_button(self) -> None:
        """Click submit button."""
        try:
            submit_button = self.driver.find_element(By.CSS_SELECTOR, "button:contains('Submit'), .submit-button, [data-qa='submit'], button[type='submit']")
            submit_button.click()
            TimeUtils.short_sleep()
        except NoSuchElementException:
            logger.error("Submit button not found")
            raise

    def application_submission_confirmation(self) -> bool:
        """Check for application submission confirmation."""
        try:
            # Look for success message
            success_element = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, ".success, .confirmation, .thank-you, [data-qa='success']"))
            )
            return "success" in success_element.text.lower() or "thank" in success_element.text.lower()
        except TimeoutException:
            return False

    def has_errors(self) -> None:
        """Check for errors."""
        self.check_for_errors()

    def handle_errors(self) -> None:
        """Handle errors on the page."""
        self.check_for_errors()

    def check_for_errors(self) -> None:
        """Check for errors on the page."""
        try:
            error_elements = self.driver.find_elements(By.CSS_SELECTOR, ".error, .error-message, .validation-error, [data-qa='error']")
            if error_elements:
                error_messages = [elem.text for elem in error_elements if elem.text.strip()]
                if error_messages:
                    logger.warning(f"Form errors found: {error_messages}")
        except Exception as e:
            logger.error(f"Error checking for form errors: {e}")

    def get_input_elements(self, form_section: WebElement) -> list[WebElement]:
        """Get input elements from form section."""
        try:
            # Find all input elements within the form section
            input_elements = form_section.find_elements(By.CSS_SELECTOR, 
                "input, select, textarea, .radio-group, .checkbox-group, .file-upload")
            return input_elements
        except Exception as e:
            logger.error(f"Error getting input elements: {e}")
            return []

    def is_upload_field(self, element: WebElement) -> bool:
        """Check if element is upload field."""
        try:
            input_type = element.get_attribute("type")
            element_class = element.get_attribute("class") or ""
            element_id = element.get_attribute("id") or ""
            
            return (input_type == "file" or 
                   "upload" in element_class.lower() or 
                   "upload" in element_id.lower() or
                   "resume" in element_class.lower() or
                   "resume" in element_id.lower())
        except:
            return False

    def get_file_upload_elements(self) -> list[WebElement]:
        """Get file upload elements (deprecated)."""
        try:
            upload_elements = self.driver.find_elements(By.CSS_SELECTOR, "input[type='file'], .file-upload")
            return upload_elements
        except Exception as e:
            logger.error(f"Error getting file upload elements: {e}")
            return []

    def get_upload_element_heading(self, element: WebElement) -> str:
        """Get upload element heading."""
        try:
            # Look for associated label or heading
            parent = element.find_element(By.XPATH, "..")
            heading = parent.find_element(By.CSS_SELECTOR, "label, .field-label, .upload-label")
            return heading.text.strip()
        except NoSuchElementException:
            # Fallback to element's placeholder or name
            return element.get_attribute("placeholder") or element.get_attribute("name") or "Upload"

    def upload_file(self, element: WebElement, file_path: str) -> None:
        """Upload file."""
        try:
            element.send_keys(file_path)
            TimeUtils.short_sleep()
            logger.debug(f"File uploaded: {file_path}")
        except Exception as e:
            logger.error(f"Error uploading file: {e}")
            raise

    def get_form_sections(self) -> list[WebElement]:
        """Get form sections."""
        try:
            # Look for form sections
            sections = self.driver.find_elements(By.CSS_SELECTOR, 
                ".form-section, .field-group, .application-section, .question-group")
            if not sections:
                # Fallback: treat the whole form as one section
                form = self.driver.find_element(By.CSS_SELECTOR, "form, .application-form")
                sections = [form]
            return sections
        except NoSuchElementException:
            logger.warning("No form sections found")
            return []

    def is_terms_of_service(self, element: WebElement) -> bool:
        """Check if element is terms of service."""
        try:
            element_text = element.text.lower()
            element_class = element.get_attribute("class") or ""
            
            return ("terms" in element_text or 
                   "agreement" in element_text or
                   "consent" in element_text or
                   "terms" in element_class.lower())
        except:
            return False

    def accept_terms_of_service(self, element: WebElement) -> None:
        """Accept terms of service."""
        try:
            if element.tag_name == "input" and element.get_attribute("type") == "checkbox":
                if not element.is_selected():
                    element.click()
            else:
                # Look for checkbox within the element
                checkbox = element.find_element(By.CSS_SELECTOR, "input[type='checkbox']")
                if not checkbox.is_selected():
                    checkbox.click()
            TimeUtils.tiny_sleep()
        except Exception as e:
            logger.error(f"Error accepting terms of service: {e}")

    def is_radio_question(self, element: WebElement) -> bool:
        """Check if element is radio question."""
        try:
            input_type = element.get_attribute("type")
            element_class = element.get_attribute("class") or ""
            
            return (input_type == "radio" or 
                   "radio" in element_class.lower() or
                   element.find_elements(By.CSS_SELECTOR, "input[type='radio']"))
        except:
            return False

    def web_element_to_radio_question(self, element: WebElement) -> SelectQuestion:
        """Convert web element to radio question."""
        try:
            # Get question text
            question_text = element.text.strip()
            
            # Get options
            radio_inputs = element.find_elements(By.CSS_SELECTOR, "input[type='radio']")
            options = []
            for radio_input in radio_inputs:
                label = radio_input.find_element(By.XPATH, "./following-sibling::label | ./parent::label")
                option_text = label.text.strip()
                if option_text:
                    options.append(option_text)
            
            return SelectQuestion(question=question_text, options=options)
        except Exception as e:
            logger.error(f"Error converting radio question: {e}")
            return SelectQuestion(question="", options=[])

    def select_radio_option(self, radio_question_web_element: WebElement, answer: str) -> None:
        """Select radio option."""
        try:
            radio_inputs = radio_question_web_element.find_elements(By.CSS_SELECTOR, "input[type='radio']")
            for radio_input in radio_inputs:
                label = radio_input.find_element(By.XPATH, "./following-sibling::label | ./parent::label")
                if answer.lower() in label.text.lower():
                    radio_input.click()
                    TimeUtils.tiny_sleep()
                    break
        except Exception as e:
            logger.error(f"Error selecting radio option: {e}")

    def is_textbox_question(self, element: WebElement) -> bool:
        """Check if element is textbox question."""
        try:
            tag_name = element.tag_name.lower()
            input_type = element.get_attribute("type")
            
            return (tag_name in ["input", "textarea"] and 
                   input_type in ["text", "email", "number", "tel", None] or
                   "textbox" in element.get_attribute("class").lower())
        except:
            return False

    def web_element_to_textbox_question(self, element: WebElement) -> TextBoxQuestion:
        """Convert web element to textbox question."""
        try:
            # Get question text from label or placeholder
            question_text = ""
            try:
                label = element.find_element(By.XPATH, "./preceding-sibling::label | ./parent::label | ./ancestor::div[@class='field-group']/label")
                question_text = label.text.strip()
            except NoSuchElementException:
                question_text = element.get_attribute("placeholder") or element.get_attribute("name") or ""
            
            # Determine question type
            input_type = element.get_attribute("type")
            if input_type == "number":
                question_type = TextBoxQuestionType.NUMERIC
            elif input_type == "email":
                question_type = TextBoxQuestionType.EMAIL
            else:
                question_type = TextBoxQuestionType.TEXT
            
            return TextBoxQuestion(question=question_text, type=question_type)
        except Exception as e:
            logger.error(f"Error converting textbox question: {e}")
            return TextBoxQuestion(question="", type=TextBoxQuestionType.TEXT)

    def fill_textbox_question(self, element: WebElement, answer: str) -> None:
        """Fill textbox question."""
        try:
            element.clear()
            element.send_keys(answer)
            TimeUtils.tiny_sleep()
        except Exception as e:
            logger.error(f"Error filling textbox question: {e}")

    def is_dropdown_question(self, element: WebElement) -> bool:
        """Check if element is dropdown question."""
        try:
            return (element.tag_name.lower() == "select" or 
                   element.find_elements(By.CSS_SELECTOR, "select"))
        except:
            return False

    def web_element_to_dropdown_question(self, element: WebElement) -> SelectQuestion:
        """Convert web element to dropdown question."""
        try:
            # Get question text
            question_text = ""
            try:
                label = element.find_element(By.XPATH, "./preceding-sibling::label | ./parent::label | ./ancestor::div[@class='field-group']/label")
                question_text = label.text.strip()
            except NoSuchElementException:
                question_text = element.get_attribute("name") or ""
            
            # Get options
            if element.tag_name.lower() == "select":
                options = [option.text.strip() for option in element.find_elements(By.CSS_SELECTOR, "option") if option.text.strip()]
            else:
                select_element = element.find_element(By.CSS_SELECTOR, "select")
                options = [option.text.strip() for option in select_element.find_elements(By.CSS_SELECTOR, "option") if option.text.strip()]
            
            return SelectQuestion(question=question_text, options=options)
        except Exception as e:
            logger.error(f"Error converting dropdown question: {e}")
            return SelectQuestion(question="", options=[])

    def select_dropdown_option(self, element: WebElement, answer: str) -> None:
        """Select dropdown option."""
        try:
            if element.tag_name.lower() == "select":
                from selenium.webdriver.support.ui import Select
                select = Select(element)
                select.select_by_visible_text(answer)
            else:
                select_element = element.find_element(By.CSS_SELECTOR, "select")
                from selenium.webdriver.support.ui import Select
                select = Select(select_element)
                select.select_by_visible_text(answer)
            TimeUtils.tiny_sleep()
        except Exception as e:
            logger.error(f"Error selecting dropdown option: {e}")

    def discard(self) -> None:
        """Discard application."""
        try:
            # Look for cancel/discard button
            discard_button = self.driver.find_element(By.CSS_SELECTOR, "button:contains('Cancel'), .cancel-button, .discard-button")
            discard_button.click()
        except NoSuchElementException:
            logger.debug("No discard button found")

    def has_save_button(self) -> bool:
        """Check if save button exists."""
        try:
            save_button = self.driver.find_element(By.CSS_SELECTOR, "button:contains('Save'), .save-button, [data-qa='save']")
            return save_button.is_displayed() and save_button.is_enabled()
        except NoSuchElementException:
            return False

    def save(self) -> None:
        """Save application."""
        try:
            save_button = self.driver.find_element(By.CSS_SELECTOR, "button:contains('Save'), .save-button, [data-qa='save']")
            save_button.click()
            TimeUtils.short_sleep()
        except NoSuchElementException:
            logger.debug("No save button found")
