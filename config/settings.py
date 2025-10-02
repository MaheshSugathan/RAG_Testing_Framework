"""
Configuration Settings for RAG Testing Framework
"""

import os
from typing import Dict, Optional, Any
from pydantic import BaseModel, Field
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class TestConfig(BaseModel):
    """Configuration model for RAG testing framework"""
    
    # LLM Configuration
    llm_provider: str = Field(default="openai", description="LLM provider: openai or bedrock")
    openai_api_key: str = Field(default_factory=lambda: os.getenv("OPENAI_API_KEY", ""))
    openai_model: str = Field(default="gpt-4", description="OpenAI model name")
    
    # AWS Bedrock Configuration
    aws_region: str = Field(default="us-east-1", description="AWS region")
    bedrock_model_id: str = Field(default="anthropic.claude-3-sonnet-20240229-v1:0")
    aws_access_key_id: Optional[str] = Field(default_factory=lambda: os.getenv("AWS_ACCESS_KEY_ID"))
    aws_secret_access_key: Optional[str] = Field(default_factory=lambda: os.getenv("AWS_SECRET_ACCESS_KEY"))
    
    # RAG System Configuration
    rag_system_url: str = Field(default="http://localhost:8000", description="RAG system endpoint")
    rag_system_api_key: Optional[str] = Field(default_factory=lambda: os.getenv("RAG_SYSTEM_API_KEY"))
    rag_timeout: int = Field(default=300, description="Timeout for RAG queries in seconds")
    
    # Test Configuration
    test_timeout: int = Field(default=300, description="Test timeout in seconds")
    default_thresholds: Dict[str, float] = Field(
        default_factory=lambda: {
            "faithfulness": 0.7,
            "answer_relevancy": 0.7,
            "context_precision": 0.7,
            "context_recall": 0.7,
            "answer_correctness": 0.7,
            "answer_similarity": 0.7,
            "overall_score": 0.7
        }
    )
    
    # Report Configuration
    report_output_dir: str = Field(default="./reports", description="Directory for test reports")
    report_format: str = Field(default="html", description="Report format: html, json, or both")
    include_visualizations: bool = Field(default=True, description="Include charts in reports")
    
    # Test Case Configuration
    test_case_dir: str = Field(default="./test_cases", description="Directory for test cases")
    test_data_dir: str = Field(default="./test_data", description="Directory for test data")
    
    # Logging Configuration
    log_level: str = Field(default="INFO", description="Logging level")
    log_file: str = Field(default="./logs/rag_testing.log", description="Log file path")
    
    # Performance Configuration
    temperature: float = Field(default=0.0, description="LLM temperature for evaluation")
    max_concurrent_tests: int = Field(default=5, description="Maximum concurrent test executions")
    
    class Config:
        env_prefix = ""
        case_sensitive = False
    
    @classmethod
    def from_env(cls):
        """Create configuration from environment variables"""
        return cls(
            llm_provider=os.getenv("LLM_PROVIDER", "openai"),
            openai_api_key=os.getenv("OPENAI_API_KEY", ""),
            openai_model=os.getenv("OPENAI_MODEL", "gpt-4"),
            aws_region=os.getenv("AWS_REGION", "us-east-1"),
            bedrock_model_id=os.getenv("BEDROCK_MODEL_ID", "anthropic.claude-3-sonnet-20240229-v1:0"),
            rag_system_url=os.getenv("RAG_SYSTEM_URL", "http://localhost:8000"),
            rag_system_api_key=os.getenv("RAG_SYSTEM_API_KEY"),
            test_timeout=int(os.getenv("TEST_TIMEOUT", "300")),
            report_output_dir=os.getenv("REPORT_OUTPUT_DIR", "./reports"),
            log_level=os.getenv("LOG_LEVEL", "INFO")
        )
    
    def validate_config(self) -> bool:
        """Validate the configuration"""
        if self.llm_provider == "openai" and not self.openai_api_key:
            raise ValueError("OpenAI API key is required when using OpenAI as LLM provider")
        
        if self.llm_provider == "bedrock" and (not self.aws_access_key_id or not self.aws_secret_access_key):
            raise ValueError("AWS credentials are required when using Bedrock as LLM provider")
        
        return True
