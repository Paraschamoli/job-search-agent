# |---------------------------------------------------------|
# |                                                         |
# |                 Give Feedback / Get Help                |
# | https://github.com/getbindu/Bindu/issues/new/choose    |
# |                                                         |
# |---------------------------------------------------------|
#
#  Thank you users! We ❤️ you! - 🌻

"""Application Form Elements."""

from dataclasses import dataclass
from enum import Enum
from typing import List


class TextBoxQuestionType(Enum):
    """Text box question types."""
    TEXT = "text"
    NUMERIC = "numeric"
    EMAIL = "email"


@dataclass
class SelectQuestion:
    """Select question data model."""
    question: str
    options: List[str]


@dataclass
class TextBoxQuestion:
    """Text box question data model."""
    question: str
    type: TextBoxQuestionType
