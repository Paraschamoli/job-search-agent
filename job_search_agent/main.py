# |---------------------------------------------------------|
# |                                                         |
# |                 Give Feedback / Get Help                |
# | https://github.com/getbindu/Bindu/issues/new/choose    |
# |                                                         |
# |---------------------------------------------------------|
#
#  Thank you users! We ❤️ you! - 🌻

"""Job Search Agent - A Bindu AI Agent for Automated Job Applications."""

import argparse
import asyncio
import json
import logging
import os
import sys
import traceback
from pathlib import Path
from typing import Any, cast, Optional, Dict

from bindu.penguin.bindufy import bindufy
from dotenv import load_dotenv

from .agents import run_job_search, get_automation_agent
from .job_automation import get_job_automation_manager
from .config import load_config_from_data_folder

# Load environment variables from .env file
load_dotenv()

# Global agent instance
agent: Any = None
_initialized = False
_init_lock = asyncio.Lock()

# Setup logging
_logger = logging.getLogger(__name__)


def load_config() -> dict[str, Any]:
    """Load agent config from `agent_config.json` or return defaults."""
    config_path = Path(__file__).parent / "agent_config.json"

    if config_path.exists():
        try:
            with open(config_path) as f:
                return cast(dict[str, Any], json.load(f))
        except (OSError, json.JSONDecodeError) as exc:
            _logger.warning("Failed to load config from %s", config_path, exc_info=exc)

    return {
        "author": "paras@getbindu.com",
        "name": "job-search-agent",
        "description": "A Bindu AI agent for automated job search and applications",
        "version": "1.0.0",
        "recreate_keys": false,
        "skills": [
            "skills/job_search"
        ],
        "capabilities": {},
        "agent_trust": "low",
        "debug_mode": true,
        "debug_level": 2,
        "deployment": {
            "url": "http://0.0.0.0:3773",
            "expose": true,
            "protocol_version": "1.0.0",
            "proxy_urls": [
                "0.0.0.0"
            ],
            "cors_origins": [
                "*"
            ]
        },
        "num_history_sessions": 5,
        "environment_variables": [
            {
                "key": "OPENROUTER_API_KEY",
                "description": "OpenRouter API key for all models",
                "required": true
            },
            {
                "key": "MODEL_NAME",
                "description": "Model name to use (default: gpt-4o)",
                "required": false,
                "default": "gpt-4o"
            }
        ]
    }


async def initialize_agent() -> None:
    """Initialize job search agent with proper model."""
    global agent

    # Get API key and model from environment
    model_name = os.getenv("MODEL_NAME", "gpt-4o")

    # Get API key from environment (supports OpenRouter or OpenAI)
    openrouter_api_key = os.getenv("OPENROUTER_API_KEY")
    openai_api_key = os.getenv("OPENAI_API_KEY")

    if openrouter_api_key or openai_api_key:
        agent = JobSearchAgent(model_name)
        print(f"✅ Using model: {model_name}")
    else:
        error_msg = (
            "No API key provided. Set OPENROUTER_API_KEY or OPENAI_API_KEY environment variable.\n"
            "Get your key from: https://openrouter.ai/keys or https://platform.openai.com/api-keys"
        )
        raise ValueError(error_msg)

    print("✅ Job Search Agent initialized")


async def run_agent(messages: list[dict[str, str]]) -> Any:
    """Run agent with given messages - matches spatial-agent pattern."""
    global agent
    if not agent:
        error_msg = "Agent not initialized"
        raise RuntimeError(error_msg)

    # Run agent and get response - matches spatial-agent pattern
    return await agent.arun(messages)


async def handler(messages: list[dict[str, str]]) -> Any:
    """Handle incoming agent messages with lazy initialization - matches spatial-agent pattern."""
    global _initialized

    # Lazy initialization on first call
    async with _init_lock:
        if not _initialized:
            print("🔧 Initializing Job Search Agent...")
            await initialize_agent()
            _initialized = True

    # Run async agent
    result = await run_agent(messages)
    return result


async def cleanup() -> None:
    """Clean up any resources."""
    print("🧹 Cleaning up Job Search Agent resources...")
    try:
        # Clean up automation agent
        if agent and hasattr(agent, 'automation_agent'):
            agent.automation_agent.cleanup()
    except Exception as e:
        print(f"Error during automation cleanup: {e}")


def main():
    """Run main entry point for Job Search Agent with CLI support like original."""
    parser = argparse.ArgumentParser(description="Bindu Job Search Agent")
    parser.add_argument(
        "--openrouter-api-key",
        type=str,
        default=os.getenv("OPENROUTER_API_KEY"),
        help="OpenRouter API key (env: OPENROUTER_API_KEY)",
    )
    parser.add_argument(
        "--openai-api-key",
        type=str,
        default=os.getenv("OPENAI_API_KEY"),
        help="OpenAI API key (env: OPENAI_API_KEY)",
    )
    parser.add_argument(
        "--model",
        type=str,
        default=os.getenv("MODEL_NAME", "gpt-4o"),
        help="Model name (env: MODEL_NAME)",
    )
    parser.add_argument(
        "--collect",
        action="store_true",
        help="Only collect job data (like original agent --collect flag)",
    )
    parser.add_argument(
        "--resume",
        type=str,
        help="Path to resume file (like original agent --resume flag)",
    )
    parser.add_argument(
        "--bindufy",
        action="store_true",
        help="Run Bindu server (default behavior)",
    )
    
    args = parser.parse_args()

    # Set environment variables
    if args.openrouter_api_key:
        os.environ["OPENROUTER_API_KEY"] = args.openrouter_api_key
    if args.openai_api_key:
        os.environ["OPENAI_API_KEY"] = args.openai_api_key
    if args.model:
        os.environ["MODEL_NAME"] = args.model

    # Handle CLI mode like original agent
    if args.collect or args.resume:
        return run_cli_mode(args.collect, args.resume)
    
    # Default: run Bindu server
    return run_bindufy_mode()


def run_cli_mode(collect_mode: bool, resume_path: Optional[str]):
    """Run CLI mode like original agent."""
    print("🚀 Running Job Search Agent CLI Mode (like original agent)")
    
    try:
        # Initialize automation like original agent
        config = _load_cli_config(resume_path)
        
        # Create automation manager
        automation_manager = get_job_automation_manager(config)
        
        if collect_mode:
            print("🔍 Collecting job data...")
            # Use original agent's data collection methodology
            positions = config.get('work_preferences', {}).get('positions', ['Software Engineer'])
            locations = config.get('work_preferences', {}).get('locations', ['Remote'])
            
            # Run data collection
            jobs = asyncio.run(automation_manager.search_jobs(positions, locations))
            print(f"✅ Collected {len(jobs)} jobs")
            
        else:
            print("🤖 Starting job applications...")
            # Use original agent's application methodology
            positions = config.get('work_preferences', {}).get('positions', ['Software Engineer'])
            locations = config.get('work_preferences', {}).get('locations', ['Remote'])
            
            # Run applications
            results = asyncio.run(automation_manager.apply_to_jobs(positions, locations))
            print(f"✅ Applications completed: {results}")
        
        # Cleanup
        automation_manager.cleanup()
        
    except Exception as e:
        print(f"❌ Error in CLI mode: {e}")
        return 1
    
    return 0


def _load_cli_config(resume_path: Optional[str]) -> Dict[str, Any]:
    """Load CLI configuration using original agent's validation."""
    try:
        from pathlib import Path
        from .config import load_config_from_data_folder
        
        # Use original agent's data folder validation
        data_folder = Path("data_folder")
        config = load_config_from_data_folder(data_folder)

        # Override resume if provided
        if resume_path:
            config['resume_path'] = resume_path

        return config

    except Exception as e:
        logger.error(f"Failed to load CLI configuration: {e}")
        # Fallback to environment variables
        return {
            'work_preferences': {
                'positions': ['Software Engineer'],
                'locations': ['Remote'],
                'remote': True,
                'onsite': True,
                'hybrid': True
            },
            'llm_api_key': os.getenv("OPENROUTER_API_KEY"),
            'resume_path': resume_path or "",
            'output_folder': 'data_folder/output'
        }


def run_bindufy_mode():
    """Run Bindu server mode."""
    print("🔧 Starting Bindu Job Search Agent Server...")
    
    # Initialize agent
    asyncio.run(initialize_agent())
    
    # Run bindufy server
    config = load_config()
    bindufy(config, handler)


class JobSearchAgent:
    """Job Search Agent wrapper following spatial-agent pattern with actual automation."""

    def __init__(self, model_name: str = "gpt-4o"):
        """Initialize job search agent with model name."""
        self.model_name = model_name

        # Get API key from environment (supports OpenRouter or OpenAI)
        openrouter_api_key = os.getenv("OPENROUTER_API_KEY")
        openai_api_key = os.getenv("OPENAI_API_KEY")

        if openrouter_api_key:
            print(f"✅ Using OpenRouter model: {model_name}")
            self.api_key = openrouter_api_key
            self.api_base = "https://openrouter.ai/api/v1"
        elif openai_api_key:
            print(f"✅ Using OpenAI model: {model_name}")
            self.api_key = openai_api_key
            self.api_base = None
        else:
            error_msg = (
                "No API key provided. Set OPENROUTER_API_KEY or OPENAI_API_KEY environment variable.\n"
                "Get your key from: https://openrouter.ai/keys or https://platform.openai.com/api-keys"
            )
            raise ValueError(error_msg)

        # Initialize automation agent
        self.automation_agent = get_automation_agent(model_name, self.api_key, self.api_base)

    async def arun(self, messages: list[dict[str, str]]) -> str:
        """Run agent with given messages - matches spatial-agent pattern."""
        # Extract job search request from messages
        job_request = ""
        for message in messages:
            if message.get("role") == "user":
                job_request = message.get("content", "")
                break

        if not job_request:
            return "Error: No job search request provided in user message."

        try:
            # Check if this is an automation command
            if any(keyword in job_request.lower() for keyword in ["search jobs", "apply to jobs", "job status"]):
                return await self._handle_automation_request(job_request)
            else:
                # Run job search pipeline for planning
                final_result = await run_job_search(job_request, self.model_name, self.api_key, self.api_base)

                # Format response
                response = f"""### Job Search Analysis:

{final_result}

---
*Analysis performed by AI Job Search Agent*
*Specialist: Job Search Automation Expert*
*Model: {self.model_name}*
"""

                return response

        except Exception as e:
            error_msg = f"Error during job search: {e!s}"
            print(f"❌ {error_msg}")
            traceback.print_exc()
            return error_msg

    async def _handle_automation_request(self, job_request: str) -> str:
        """Handle actual job automation requests."""
        try:
            # Parse request
            request_lower = job_request.lower()
            
            # Handle combined "find and apply" queries
            if "find and apply" in request_lower:
                return await self._handle_find_and_apply_request(job_request)
            
            # Handle "apply to" queries
            elif "apply to" in request_lower:
                return await self._handle_apply_request(job_request)
            
            # Handle "find" or "search" queries
            elif any(keyword in request_lower for keyword in ["search jobs", "find jobs", "search", "find"]):
                return await self._handle_search_request(job_request)
            
            # Handle status queries
            elif "job status" in request_lower or "status" in request_lower:
                return await self.automation_agent.get_job_search_status()
            
            else:
                return "I can help with: 'find jobs', 'apply to jobs', 'find and apply to jobs', or 'job status'. Please specify your request clearly."
        
        except Exception as e:
            error_msg = f"Error handling automation request: {e!s}"
            print(f"❌ {error_msg}")
            return error_msg

    async def _handle_find_and_apply_request(self, job_request: str) -> str:
        """Handle combined find and apply requests."""
        try:
            # Extract positions, locations, and additional criteria
            positions = self._extract_positions(job_request)
            locations = self._extract_locations(job_request)
            num_jobs = self._extract_number(job_request)
            salary_range = self._extract_salary_range(job_request)
            
            if positions and locations:
                # First search for jobs
                search_result = await self.automation_agent.search_jobs(positions, locations)
                
                # Then apply to found jobs
                if num_jobs and len(search_result) > 0:
                    jobs_to_apply = search_result[:num_jobs]
                    apply_result = await self.automation_agent.apply_to_jobs_specific(jobs_to_apply, salary_range)
                    
                    return f"""✅ Found {len(search_result)} jobs and applied to {len(jobs_to_apply)} positions with salary > {salary_range}

Search Results: {len(search_result)} jobs found
Applications Submitted: {len(jobs_to_apply)} applications completed
Salary Filter: > {salary_range} LPA
"""
                else:
                    return await self._handle_search_request(job_request)
            else:
                return "Please specify positions and locations for job search. Example: 'find and apply to 5 machine learning jobs in Bangalore with salary > 15 LPA'"
        
        except Exception as e:
            error_msg = f"Error handling find and apply request: {e!s}"
            print(f"❌ {error_msg}")
            return error_msg

    async def _handle_apply_request(self, job_request: str) -> str:
        """Handle apply to jobs requests."""
        try:
            # Extract positions, locations, and additional criteria
            positions = self._extract_positions(job_request)
            locations = self._extract_locations(job_request)
            salary_range = self._extract_salary_range(job_request)
            
            if positions and locations:
                # First search for jobs
                search_result = await self.automation_agent.search_jobs(positions, locations)
                
                # Then apply to found jobs
                apply_result = await self.automation_agent.apply_to_jobs_specific(search_result, salary_range)
                
                return f"""✅ Applied to {len(search_result)} positions with salary > {salary_range}

Applications Submitted: {len(search_result)} applications completed
Salary Filter: > {salary_range} LPA
"""
            else:
                return "Please specify positions and locations for job applications. Example: 'apply to 5 machine learning jobs in Bangalore with salary > 15 LPA'"
        
        except Exception as e:
            error_msg = f"Error handling apply request: {e!s}"
            print(f"❌ {error_msg}")
            return error_msg

    async def _handle_search_request(self, job_request: str) -> str:
        """Handle search requests."""
        try:
            # Extract positions and locations
            positions = self._extract_positions(job_request)
            locations = self._extract_locations(job_request)
            
            if positions and locations:
                # Search for jobs
                jobs = await self.automation_agent.search_jobs(positions, locations)
                return f"""✅ Found {len(jobs)} jobs for {positions} in {locations}

Top Results:
{chr(10).join([f"• {job.title} at {job.company}" for job in jobs[:5]])}
"""
            else:
                return "Please specify positions and locations for job search. Example: 'search jobs for Python Developer in Bangalore'"
        
        except Exception as e:
            error_msg = f"Error handling search request: {e!s}"
            print(f"❌ {error_msg}")
            return error_msg

    def _extract_number(self, text: str) -> int:
        """Extract number from text."""
        import re
        match = re.search(r'(\d+)', text)
        return int(match.group(1)) if match else None

    def _extract_salary_range(self, text: str) -> str:
        """Extract salary range from text."""
        import re
        match = re.search(r'salary\s*>\s*([\d,]+)\s*lpa', text, re.IGNORECASE)
        return match.group(1) if match else "0"

    def _extract_positions(self, text: str) -> str:
        """Extract job positions from text."""
        # Simple extraction - can be enhanced with NLP
        import re
        
        # Look for patterns like "Python Developer", "Software Engineer", etc.
        patterns = [
            r'(?:for|position|role|as a?)\s+([A-Za-z\s]+(?:developer|engineer|manager|analyst|specialist))',
            r'([A-Za-z\s]+(?:developer|engineer|manager|analyst|specialist))\s+(?:jobs?|positions?|roles?)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        # Default fallback
        return "Software Engineer"

    def _extract_locations(self, text: str) -> str:
        """Extract locations from text."""
        import re
        
        # Look for city names
        cities = ["bangalore", "mumbai", "delhi", "hyderabad", "pune", "chennai", "kolkata", "dehradun"]
        
        for city in cities:
            if city.lower() in text.lower():
                return city.title()
        
        # Default fallback
        return "Remote"


# Bindufy and start agent server
if __name__ == "__main__":
    main()
