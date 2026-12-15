"""
Base class for all Gherkin linter checks.
"""

import logging
from abc import ABC, abstractmethod


class GherkinCheckBase(ABC):
    """Base class for all Gherkin linter check implementations."""

    def __init__(self, logger: logging.Logger | None = None):
        self.logger = logger or logging.getLogger(__name__)

    @abstractmethod
    def check(self, line: str, line_num: int, file_path: str, context: dict) -> list[dict]:
        """
        Check a line for linting errors.

        Args:
            line: The line to check
            line_num: The line number (1-indexed)
            file_path: The file path for error reporting
            context: Additional context information

        Returns:
            List of error dictionaries
        """

    @property
    @abstractmethod
    def check_name(self) -> str:
        """Return the name of this check."""

    @property
    @abstractmethod
    def check_description(self) -> str:
        """Return a description of what this check validates."""
