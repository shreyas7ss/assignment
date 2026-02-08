"""LLM package for COREP generation."""

from .prompts import SYSTEM_PROMPT, get_calculation_prompt, get_field_definitions
from .generator import COREPGenerator, process_scenario

__all__ = [
    "SYSTEM_PROMPT",
    "get_calculation_prompt",
    "get_field_definitions",
    "COREPGenerator",
    "process_scenario"
]
