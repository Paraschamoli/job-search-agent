# |---------------------------------------------------------|
# |                                                         |
# |                 Give Feedback / Get Help                |
# | https://github.com/getbindu/Bindu/issues/new/choose    |
# |                                                         |
# |---------------------------------------------------------|
#
#  Thank you users! We ❤️ you - 🌻

"""Configuration validation - Matches original agent's file validation."""

import os
import yaml
from pathlib import Path
from typing import Dict, Any, Optional, Tuple
import logging

logger = logging.getLogger(__name__)


class ConfigError(Exception):
    """Configuration error like original agent."""
    pass


class FileManager:
    """File manager like original agent."""
    
    @staticmethod
    def validate_data_folder(data_folder: Path) -> Tuple[Path, Path, Path, Path]:
        """Validate data folder like original agent."""
        try:
            if not data_folder.exists():
                raise ConfigError(f"Data folder {data_folder} does not exist")
            
            # Check for required files
            secrets_file = data_folder / "secrets.yaml"
            work_preferences_file = data_folder / "work_preferences.yaml"
            plain_text_resume_file = data_folder / "plain_text_resume.yaml"
            
            # Create output folder
            output_folder = data_folder / "output"
            output_folder.mkdir(exist_ok=True)
            
            # Validate files exist
            if not secrets_file.exists():
                raise ConfigError(f"secrets.yaml not found in {data_folder}")
            
            if not work_preferences_file.exists():
                raise ConfigError(f"work_preferences.yaml not found in {data_folder}")
            
            if not plain_text_resume_file.exists():
                raise ConfigError(f"plain_text_resume.yaml not found in {data_folder}")
            
            logger.info(f"Data folder validated: {data_folder}")
            return secrets_file, work_preferences_file, plain_text_resume_file, output_folder
            
        except Exception as e:
            raise ConfigError(f"Failed to validate data folder: {e}")


class ConfigValidator:
    """Configuration validator like original agent."""
    
    @staticmethod
    def validate_secrets(secrets_file: Path) -> Dict[str, str]:
        """Validate secrets file like original agent."""
        try:
            with open(secrets_file, 'r') as f:
                secrets = yaml.safe_load(f)
            
            # Check for required API keys
            api_keys = {}
            api_keys['llm_api_key'] = secrets.get('llm_api_key') or os.getenv("OPENROUTER_API_KEY")
            api_keys['google_api_key'] = secrets.get('google_api_key') or os.getenv("GOOGLE_API_KEY")
            api_keys['google_search_engine_id'] = secrets.get('google_search_engine_id') or os.getenv("GOOGLE_SEARCH_ENGINE_ID")
            api_keys['bing_api_key'] = secrets.get('bing_api_key') or os.getenv("BING_API_KEY")
            api_keys['brave_api_key'] = secrets.get('brave_api_key') or os.getenv("BRAVE_API_KEY")
            
            if not api_keys['llm_api_key']:
                raise ConfigError("llm_api_key not found in secrets.yaml or OPENROUTER_API_KEY environment variable")
            
            logger.info("Secrets validated successfully")
            return api_keys
            
        except Exception as e:
            raise ConfigError(f"Failed to validate secrets: {e}")
    
    @staticmethod
    def validate_work_preferences(work_preferences_file: Path) -> Dict[str, Any]:
        """Validate work preferences like original agent."""
        try:
            with open(work_preferences_file, 'r') as f:
                work_preferences = yaml.safe_load(f)
            
            # Validate required fields
            if not work_preferences:
                raise ConfigError("Work preferences file is empty")
            
            # Set defaults
            if 'positions' not in work_preferences:
                work_preferences['positions'] = ['Software Engineer']
            
            if 'locations' not in work_preferences:
                work_preferences['locations'] = ['Remote']
            
            logger.info("Work preferences validated successfully")
            return work_preferences
            
        except Exception as e:
            raise ConfigError(f"Failed to validate work preferences: {e}")


def load_config_from_data_folder(data_folder: Path = Path("data_folder")) -> Dict[str, Any]:
    """Load configuration from data folder like original agent."""
    try:
        secrets_file, work_preferences_file, plain_text_resume_file, output_folder = (
            FileManager.validate_data_folder(data_folder)
        )
        
        # Load configurations
        work_preferences = ConfigValidator.validate_work_preferences(work_preferences_file)
        api_keys = ConfigValidator.validate_secrets(secrets_file)
        
        # Build configuration like original agent
        config = {
            'work_preferences': work_preferences,
            'api_keys': api_keys,
            'llm_api_key': api_keys['llm_api_key'],
            'google_api_key': api_keys['google_api_key'],
            'google_search_engine_id': api_keys['google_search_engine_id'],
            'bing_api_key': api_keys['bing_api_key'],
            'brave_api_key': api_keys['brave_api_key'],
            'resume_path': str(plain_text_resume_file),
            'output_folder': str(output_folder),
            'data_folder': str(data_folder)
        }
        
        logger.info("Configuration loaded successfully")
        return config
        
    except Exception as e:
        logger.error(f"Failed to load configuration: {e}")
        raise
