"""agent-diff — PR reviewer for AI-generated code."""
from agent_diff.parser import parse_diff
from agent_diff.detectors import detect
from agent_diff.reporter import Reporter
__version__ = "1.0.0"
__all__ = ["parse_diff", "detect", "Reporter"]
