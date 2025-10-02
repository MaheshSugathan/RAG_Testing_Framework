"""
RAG Testing Framework
A comprehensive testing framework for multi-agent RAG systems using RAGAS evaluation.
"""

__version__ = "1.0.0"
__author__ = "RAG Testing Framework Team"

from .agents.testing_agent import RAGTestingAgent
from .config.settings import TestConfig
from .utils.report_generator import ReportGenerator

__all__ = [
    "RAGTestingAgent",
    "TestConfig", 
    "ReportGenerator"
]