"""Job Search Agents using LangChain with actual job automation."""

import asyncio
import os
import yaml
from pathlib import Path
from typing import Optional

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from pydantic import SecretStr

from .job_automation import get_job_automation_manager, cleanup_job_automation_manager
from .data_models import Job, JobApplicationProfile, WorkPreferences


class JobSearchAgent:
    """Base class for job search agents with automation capabilities."""

    def __init__(self, job_request: str, role: str, model_name: str = "gpt-4o", api_key: str = None, api_base: str = None):
        """Initialize job search agent with job request, role, and model."""
        self.job_request = job_request
        self.role = role
        self.model_name = model_name

        # Use provided API key and base
        if api_key:
            self.model = ChatOpenAI(
                model_name=model_name,
                openai_api_key=SecretStr(api_key),
                openai_api_base=api_base,
                temperature=0,
            )
        else:
            raise ValueError("No API key provided.")

        self.prompt_template = self._create_prompt_template()
        self.chain = self.prompt_template | self.model | StrOutputParser()

    def _create_prompt_template(self) -> PromptTemplate:
        """Create role-specific prompt template."""
        templates = {
            "Job Search Specialist": """
                You are a job search automation specialist with deep expertise in Indian tech ecosystems.
                You will receive a job search request from a user.
                Task: Analyze the job search request and provide a comprehensive, location-specific plan.
                Focus: 
                - Identify search strategy for the specific role and location
                - Recognize Indian tech hubs and their characteristics:
                  * Bangalore: India's Silicon Valley, startups, MNCs, product companies
                  * Mumbai: Finance tech, enterprise, consulting firms
                  * Delhi/NCR: Startups, service companies, government tech
                  * Hyderabad: Pharma tech, enterprise, Microsoft/Google campus
                  * Pune: Manufacturing tech, automotive, education
                - Suggest local job boards, companies, and tech communities
                - Provide targeted application timing and cultural considerations
                Recommendation: 
                - For Bangalore: Mention Whitefield, Electronic City, Koramangala tech hubs
                - Include local tech communities: Bangalore Python User Group, meetups
                - Suggest Bangalore-specific companies: Swiggy, Flipkart, Ola, Myntra, etc.
                - Mention local salary ranges and cost of living considerations
                Please provide a detailed, location-specific job search plan with actual local details.

                Job Search Request: {job_request}
            """,
            "Application Specialist": """
                You are a job application automation specialist with expertise in Indian tech ecosystems.
                You will receive job application details.
                Task: Analyze job requirements and provide location-specific application strategy.
                Focus: 
                - Resume tailoring for specific Indian tech hubs
                - Cover letter customization for local company culture
                - Form completion for Indian job portals
                - Application timing for local hiring cycles
                Recommendation: 
                - For Bangalore: Emphasize startup experience, scalability projects, cloud skills
                - Highlight experience with high-growth tech environments
                - Mention willingness to work in fast-paced startup culture
                - For Bangalore MNCs: Emphasize structured processes, enterprise experience
                - Include Bangalore salary expectations: 8-25 LPA for Python developers
                - Suggest mentioning Bangalore commute preferences (Whitefield, Koramangala, etc.)
                Please provide a detailed, location-specific application plan with actual local details.

                Job Details: {job_request}
            """,
            "Resume Optimization Expert": """
                You are a resume optimization specialist.
                You will receive resume content and job descriptions.
                Task: Optimize resume for specific job applications.
                Focus: Keyword optimization, achievement highlighting, and format improvement.
                Recommendation: Suggest specific improvements for ATS systems and recruiter preferences.
                Please provide a detailed resume optimization plan.

                Resume and Job Info: {job_request}
            """,
        }

        return PromptTemplate.from_template(templates[self.role])

    async def run(self) -> str:
        """Run agent analysis."""
        print(f"{self.role} is running...")
        try:
            response = await self.chain.ainvoke({"job_request": self.job_request})
            return response
        except Exception as e:
            print(f"Error occurred in {self.role}: {e}")
            return f"Error: {e!s}"


class JobAutomationAgent:
    """Agent that performs actual job automation."""

    def __init__(self, model_name: str = "gpt-4o", api_key: str = None, api_base: str = None):
        """Initialize job automation agent."""
        self.model_name = model_name
        self.api_key = api_key
        self.api_base = api_base
        self.automation_manager = None

    async def initialize_automation(self):
        """Initialize job automation components."""
        try:
            # Load configuration
            config = self._load_config()
            
            # Get automation manager
            self.automation_manager = get_job_automation_manager(config)
            
            print("✅ Job automation initialized")
            
        except Exception as e:
            print(f"❌ Failed to initialize automation: {e}")
            raise

    def _load_config(self) -> dict:
        """Load job search configuration."""
        try:
            # Load work preferences
            work_preferences_file = Path("data_folder/work_preferences.yaml")
            if work_preferences_file.exists():
                with open(work_preferences_file) as f:
                    work_preferences = yaml.safe_load(f)
            else:
                work_preferences = {
                    "remote": True,
                    "hybrid": True,
                    "onsite": True,
                    "experience_level": {"entry": True, "associate": True, "mid_senior_level": True},
                    "job_types": {"full_time": True, "contract": True},
                    "date": {"all_time": True},
                    "positions": ["Software Engineer"],
                    "locations": ["us"],
                    "distance": 100,
                    "company_blacklist": [],
                    "title_blacklist": [],
                    "location_blacklist": [],
                    "keywords_whitelist": []
                }
            
            # Load secrets
            secrets_file = Path("data_folder/secrets.yaml")
            if secrets_file.exists():
                with open(secrets_file) as f:
                    secrets = yaml.safe_load(f)
                llm_api_key = secrets.get('llm_api_key', '')
            else:
                llm_api_key = self.api_key or os.getenv("OPENAI_API_KEY", "")
            
            # Build configuration
            config = {
                "work_preferences": work_preferences,
                "llm_api_key": llm_api_key,
                "model_name": self.model_name,
                "job_suitability_score": 7,
                "output_directory": "data_folder/output",
                "collect_mode": False,
                "portal_type": "lever"
            }
            
            return config
            
        except Exception as e:
            print(f"Error loading configuration: {e}")
            raise

    async def search_jobs(self, positions: str, locations: str) -> str:
        """Search for jobs using actual automation."""
        try:
            if not self.automation_manager:
                await self.initialize_automation()
            
            positions_list = [p.strip() for p in positions.split(",")]
            locations_list = [l.strip() for l in locations.split(",")]
            
            print(f"🔍 Searching for jobs: {positions_list} in {locations_list}")
            
            # Perform actual job search
            jobs = await self.automation_manager.search_jobs(positions_list, locations_list)
            
            result = f"✅ Found {len(jobs)} jobs:\n\n"
            for i, job in enumerate(jobs[:5]):  # Show first 5 jobs
                result += f"{i+1}. {job.title} at {job.company} in {job.location}\n"
                result += f"   Link: {job.link}\n\n"
            
            if len(jobs) > 5:
                result += f"... and {len(jobs) - 5} more jobs found."
            
            return result
            
        except Exception as e:
            error_msg = f"Error searching for jobs: {e!s}"
            print(f"❌ {error_msg}")
            return error_msg

    async def apply_to_jobs(self, positions: str, locations: str) -> str:
        """Apply to jobs using actual automation."""
        try:
            if not self.automation_manager:
                await self.initialize_automation()
            
            positions_list = [p.strip() for p in positions.split(",")]
            locations_list = [l.strip() for l in locations.split(",")]
            
            print(f"🚀 Applying to jobs: {positions_list} in {locations_list}")
            
            # Perform actual job applications
            results = await self.automation_manager.apply_to_jobs(positions_list, locations_list, max_applications=5)
            
            result = f"✅ Job Application Results:\n\n"
            result += f"Total jobs processed: {results['total']}\n"
            result += f"Successfully applied: {results['applied']}\n"
            result += f"Failed applications: {results['failed']}\n"
            result += f"Skipped jobs: {results['skipped']}\n\n"
            
            result += "Applications completed! Check data_folder/output/ for detailed results."
            
            return result
            
        except Exception as e:
            error_msg = f"Error applying to jobs: {e!s}"
            print(f"❌ {error_msg}")
            return error_msg

    async def get_job_search_status(self) -> str:
        """Get current job search status."""
        try:
            if not self.automation_manager:
                return "Job automation not initialized. Run search or apply first."
            
            status = self.automation_manager.get_application_status()
            
            result = "📊 Job Search Status:\n\n"
            result += f"Total jobs found: {status.get('data', 0)}\n"
            result += f"Applications submitted: {status.get('success', 0)}\n"
            result += f"Failed applications: {status.get('failed', 0)}\n"
            result += f"Skipped applications: {status.get('skipped', 0)}\n"
            
            return result
            
        except Exception as e:
            error_msg = f"Error getting status: {e!s}"
            print(f"❌ {error_msg}")
            return error_msg

    def cleanup(self):
        """Clean up automation resources."""
        try:
            cleanup_job_automation_manager()
            print("🧹 Job automation cleaned up")
        except Exception as e:
            print(f"Error during cleanup: {e}")


class JobSearchOrchestrator:
    """Agent that coordinates multiple job search specialists."""

    def __init__(
        self, 
        search_report: str, 
        application_report: str, 
        resume_report: str, 
        model_name: str = "gpt-4o",
        api_key: str = None,
        api_base: str = None
    ):
        """Initialize orchestrator with specialist reports."""
        self.search_report = search_report
        self.application_report = application_report
        self.resume_report = resume_report
        self.model_name = model_name
        self.api_key = api_key
        self.api_base = api_base

        # Create synthesis prompt
        synthesis_prompt = f"""
            You are a multidisciplinary team of job search experts.
            You will receive analysis from a Job Search Specialist, Application Specialist, and Resume Optimization Expert.
            Task: Review the three specialist reports and create a comprehensive job search action plan.
            Focus: Integrate recommendations into a cohesive workflow that addresses all aspects of job searching.
            Please provide a detailed, integrated action plan with specific steps and timelines.

            Job Search Specialist Report: {search_report}

            Application Specialist Report: {application_report}

            Resume Optimization Expert Report: {resume_report}
        """

        # Create the model using same pattern as specialist agents
        if api_key:
            self.model = ChatOpenAI(
                model_name=model_name,
                openai_api_key=SecretStr(api_key),
                openai_api_base=api_base,
                temperature=0,
            )
        else:
            raise ValueError("No API key provided.")

        # Create synthesis chain
        self.chain = PromptTemplate.from_template(synthesis_prompt) | self.model | StrOutputParser()

    async def run(self) -> str:
        """Run the multidisciplinary analysis."""
        print("JobSearchOrchestrator is running...")
        try:
            response = await self.chain.ainvoke({})
            return response
        except Exception as e:
            print(f"Error occurred in JobSearchOrchestrator: {e}")
            return f"Error: {e!s}"


class JobSearchSpecialist(JobSearchAgent):
    """Job search specialist agent."""

    def __init__(self, job_request: str, model_name: str = "gpt-4o", api_key: str = None, api_base: str = None):
        """Initialize job search specialist agent with job request and model."""
        super().__init__(job_request, "Job Search Specialist", model_name, api_key, api_base)


class ApplicationSpecialist(JobSearchAgent):
    """Application specialist agent."""

    def __init__(self, job_request: str, model_name: str = "gpt-4o", api_key: str = None, api_base: str = None):
        """Initialize application specialist agent with job request and model."""
        super().__init__(job_request, "Application Specialist", model_name, api_key, api_base)


class ResumeOptimizationExpert(JobSearchAgent):
    """Resume optimization expert agent."""

    def __init__(self, job_request: str, model_name: str = "gpt-4o", api_key: str = None, api_base: str = None):
        """Initialize resume optimization expert agent with job request and model."""
        super().__init__(job_request, "Resume Optimization Expert", model_name, api_key, api_base)


# Global automation agent instance
_automation_agent: Optional[JobAutomationAgent] = None


def get_automation_agent(model_name: str = "gpt-4o", api_key: str = None, api_base: str = None) -> JobAutomationAgent:
    """Get or create automation agent."""
    global _automation_agent
    if _automation_agent is None:
        _automation_agent = JobAutomationAgent(model_name, api_key, api_base)
    return _automation_agent


async def run_job_search(job_request: str, model_name: str = "gpt-4o", api_key: str = None, api_base: str = None) -> str:
    """Run the complete job search pipeline with automation capabilities.

    Args:
        job_request: Description of job search requirements
        model_name: The name of the model to use
        api_key: API key for LLM
        api_base: API base URL (for OpenRouter)

    Returns:
        Final integrated action plan from the orchestrator
    """
    # Create specialist agents with their own model instances
    agents = {
        "Job Search Specialist": JobSearchSpecialist(job_request, model_name, api_key, api_base),
        "Application Specialist": ApplicationSpecialist(job_request, model_name, api_key, api_base),
        "Resume Optimization Expert": ResumeOptimizationExpert(job_request, model_name, api_key, api_base),
    }

    # Run all agents concurrently
    tasks = [agent.run() for agent in agents.values()]
    responses = await asyncio.gather(*tasks)

    # Map responses back to agent names
    agent_names = list(agents.keys())
    specialist_reports = dict(zip(agent_names, responses, strict=False))

    # Create and run orchestrator
    orchestrator = JobSearchOrchestrator(
        search_report=specialist_reports["Job Search Specialist"],
        application_report=specialist_reports["Application Specialist"],
        resume_report=specialist_reports["Resume Optimization Expert"],
        model_name=model_name,
        api_key=api_key,
        api_base=api_base,
    )

    # Run the orchestrator and get final action plan
    final_plan = await orchestrator.run()
    return final_plan
