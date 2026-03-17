# |---------------------------------------------------------|
# |                                                         |
# |                 Give Feedback / Get Help                |
# | https://github.com/getbindu/Bindu/issues/new/choose    |
# |                                                         |
# |---------------------------------------------------------|
#
#  Thank you users! We ❤️ you! - 🌻

"""LLM Manager for Job Search Agent."""

from typing import List, Union
from dotenv import load_dotenv
from langchain_core.messages import BaseMessage, AIMessage
from langchain_openai import ChatOpenAI
import logging

logger = logging.getLogger(__name__)

load_dotenv()


class AIAdapter:
    """
    Adapter to interact with the LLM via the TensorZero gateway's
    OpenAI-compatible endpoint.
    """
    def __init__(self, config: dict, api_key: str):
        """Initialize AI adapter."""
        # For Bindu compatibility, we'll use OpenAI directly
        # Can be configured to use TensorZero if needed
        model_name = config.get('model_name', 'gpt-4o-mini')
        base_url = config.get('base_url', None)
        
        logger.info(f"Initializing AIAdapter with model: {model_name}")
        
        self.model = ChatOpenAI(
            api_key=api_key,
            model=model_name,
            base_url=base_url,
            temperature=0.4
        )
        logger.info("ChatOpenAI model initialized.")

    def invoke(self, prompt: Union[str, List[BaseMessage]]) -> BaseMessage:
        """Invoke the LLM."""
        logger.debug(f"Invoking LLM with prompt type: {type(prompt)}")
        try:
            response = self.model.invoke(prompt)
            logger.debug("Received response from LLM.")
            return response
        except Exception as e:
            logger.error(f"Error invoking LLM: {e}")
            raise


class TensorZeroChatModelWrapper:
    """
    A simplified wrapper around the ChatOpenAI model.
    Removes custom retry and logging logic.
    """
    def __init__(self, llm: ChatOpenAI):
        """Initialize wrapper."""
        self.llm = llm
        logger.debug(f"TensorZeroChatModelWrapper initialized with LLM: {llm}")

    def __call__(self, messages: List[BaseMessage]) -> BaseMessage:
        """Invoke the underlying LLM."""
        logger.debug(f"Wrapper invoking LLM with {len(messages)} messages.")
        try:
            reply = self.llm.invoke(messages)

            # Basic check for expected return type
            if not isinstance(reply, AIMessage):
                 logger.warning(f"Unexpected reply type from LLM: {type(reply)}. Expected AIMessage.")
                 # Attempt basic conversion if possible
                 if isinstance(reply, str):
                     return AIMessage(content=reply)
                 else:
                     raise TypeError(f"Cannot handle LLM reply type: {type(reply)}")

            return reply

        except Exception as e:
            logger.error(f"Error during LLM invocation within wrapper: {str(e)}")
            raise
