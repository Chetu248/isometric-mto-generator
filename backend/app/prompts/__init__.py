"""Prompts package — houses all LLM prompt text, isolated from service logic."""

from app.prompts.extraction_prompt import build_extraction_prompt

__all__ = ["build_extraction_prompt"]
