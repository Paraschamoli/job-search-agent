# |---------------------------------------------------------|
# |                                                         |
# |                 Give Feedback / Get Help                |
# | https://github.com/getbindu/Bindu/issues/new/choose    |
# |                                                         |
# |---------------------------------------------------------|
#
#  Thank you users! We ❤️ you! - 🌻

"""Utility functions for Job Search Agent."""

import time
import random
from typing import Optional
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager
import logging

logger = logging.getLogger(__name__)


class ChromeUtils:
    """Chrome browser utilities."""
    
    @staticmethod
    def chrome_browser_options() -> Options:
        """Get Chrome browser options."""
        options = Options()
        options.add_argument("--start-maximized")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        return options
    
    @staticmethod
    def init_browser() -> webdriver.Chrome:
        """Initialize Chrome browser."""
        try:
            options = ChromeUtils.chrome_browser_options()
            service = ChromeService(ChromeDriverManager().install())
            return webdriver.Chrome(service=service, options=options)
        except Exception as e:
            raise RuntimeError(f"Failed to initialize browser: {str(e)}")


class BrowserUtils:
    """Browser utility functions."""
    
    _driver: Optional[webdriver.Chrome] = None
    
    @classmethod
    def set_default_driver(cls, driver: webdriver.Chrome):
        """Set default driver instance."""
        cls._driver = driver
    
    @classmethod
    def get_driver(cls) -> Optional[webdriver.Chrome]:
        """Get default driver instance."""
        return cls._driver
    
    @classmethod
    def handle_security_checks(cls):
        """Handle security checks and CAPTCHAs."""
        if cls._driver:
            try:
                # Check for security checks
                current_url = cls._driver.current_url
                if "security" in current_url.lower() or "captcha" in current_url.lower():
                    logger.warning("Security check detected. Please handle manually.")
                    time.sleep(5)
            except Exception as e:
                logger.error(f"Error handling security checks: {e}")


class TimeUtils:
    """Time utility functions."""
    
    @staticmethod
    def tiny_sleep() -> None:
        """Tiny sleep for very short delays."""
        time.sleep(0.5)
    
    @staticmethod
    def short_sleep() -> None:
        """Short sleep for brief delays."""
        time.sleep(1)
    
    @staticmethod
    def medium_sleep() -> None:
        """Medium sleep for moderate delays."""
        time.sleep(2)
    
    @staticmethod
    def long_sleep() -> None:
        """Long sleep for extended delays."""
        time.sleep(5)
    
    @staticmethod
    def random_sleep(min_seconds: float = 1.0, max_seconds: float = 3.0) -> None:
        """Random sleep between min and max seconds."""
        sleep_time = random.uniform(min_seconds, max_seconds)
        time.sleep(sleep_time)


class FileUtils:
    """File utility functions."""
    
    @staticmethod
    def ensure_directory(path: str) -> None:
        """Ensure directory exists."""
        from pathlib import Path
        Path(path).mkdir(parents=True, exist_ok=True)
    
    @staticmethod
    def read_yaml_file(file_path: str) -> dict:
        """Read YAML file and return as dictionary."""
        import yaml
        try:
            with open(file_path, "r", encoding="utf-8") as file:
                return yaml.safe_load(file)
        except Exception as e:
            raise FileNotFoundError(f"Error reading YAML file {file_path}: {e}")
    
    @staticmethod
    def write_yaml_file(file_path: str, data: dict) -> None:
        """Write dictionary to YAML file."""
        import yaml
        FileUtils.ensure_directory(str(Path(file_path).parent))
        try:
            with open(file_path, "w", encoding="utf-8") as file:
                yaml.dump(data, file, default_flow_style=False)
        except Exception as e:
            raise IOError(f"Error writing YAML file {file_path}: {e}")


class ValidationUtils:
    """Validation utility functions."""
    
    @staticmethod
    def validate_email(email: str) -> bool:
        """Validate email format."""
        import re
        return (
            re.match(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", email)
            is not None
        )
    
    @staticmethod
    def validate_yaml_file(yaml_path: str) -> dict:
        """Validate and read YAML file."""
        return FileUtils.read_yaml_file(yaml_path)
    
    @staticmethod
    def validate_work_preferences(work_preferences: dict) -> dict:
        """Validate work preferences data."""
        required_keys = {
            "remote": bool,
            "experience_level": dict,
            "job_types": dict,
            "date": dict,
            "positions": list,
            "locations": list,
            "location_blacklist": list,
            "distance": int,
            "company_blacklist": list,
            "title_blacklist": list,
            "keywords_whitelist": list,
        }
        
        for key, expected_type in required_keys.items():
            if key not in work_preferences:
                if key in ["company_blacklist", "title_blacklist", "location_blacklist"]:
                    work_preferences[key] = []
                else:
                    raise ValueError(f"Missing key '{key}' in work preferences")
            elif not isinstance(work_preferences[key], expected_type):
                if key in ["company_blacklist", "title_blacklist", "location_blacklist"] and work_preferences[key] is None:
                    work_preferences[key] = []
                else:
                    raise ValueError(f"Invalid type for key '{key}'. Expected {expected_type}")
        
        return work_preferences
    
    @staticmethod
    def validate_secrets(secrets_yaml_path: str) -> str:
        """Validate secrets file and return API key."""
        secrets = ValidationUtils.validate_yaml_file(secrets_yaml_path)
        mandatory_secrets = ["llm_api_key"]
        
        for secret in mandatory_secrets:
            if secret not in secrets:
                raise ValueError(f"Missing secret '{secret}' in file {secrets_yaml_path}")
        
        if not secrets["llm_api_key"]:
            raise ValueError(f"llm_api_key cannot be empty in secrets file {secrets_yaml_path}")
        
        return secrets["llm_api_key"]


class RegexUtils:
    """Regex utility functions."""
    
    @staticmethod
    def look_ahead_patterns(strings: list[str]) -> list[str]:
        """Generate lookahead patterns from strings."""
        patterns = []
        for string in strings:
            if string.strip():
                pattern = f"(?=.*{re.escape(string.strip())})"
                patterns.append(pattern)
        return patterns
    
    @staticmethod
    def extract_number_from_string(text: str) -> str:
        """Extract first number from string."""
        import re
        numbers = re.findall(r"\d+", text)
        if numbers:
            return str(numbers[0])
        else:
            raise ValueError("No numbers found in the string")
    
    @staticmethod
    def sanitize_text(text: str) -> str:
        """Sanitize text for storage."""
        import re
        sanitized_text = text.lower().strip().replace('"', "").replace("\\", "")
        sanitized_text = (
            re.sub(r"[\x00-\x1F\x7F]", "", sanitized_text)
            .replace("\n", " ")
            .replace("\r", "")
            .rstrip(",")
        )
        return sanitized_text


# Import re for regex utilities
import re
