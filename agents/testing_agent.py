"""
RAG Testing Agent
Main testing agent that orchestrates the evaluation of RAG systems using RAGAS.
"""

import asyncio
import json
import logging
from datetime import datetime
from typing import Dict, List, Optional, Any, Union
from pathlib import Path

import pandas as pd
from pydantic import BaseModel, Field
from langchain.schema import BaseMessage
from langchain_community.llms import OpenAI
from langchain_aws import BedrockLLM

from ragas import evaluate
from ragas.metrics import (
    faithfulness,
    answer_relevancy,
    context_precision,
    context_recall,
    answer_correctness,
    answer_similarity
)


class TestResult(BaseModel):
    """Model for storing individual test results"""
    test_id: str
    test_name: str
    status: str  # PASSED, FAILED, ERROR
    score: float
    metrics: Dict[str, float]
    execution_time: float
    timestamp: datetime
    error_message: Optional[str] = None
    details: Dict[str, Any] = Field(default_factory=dict)


class RAGTestingAgent:
    """
    Main testing agent for evaluating RAG systems using RAGAS metrics.
    
    This agent:
    - Connects to the RAG system orchestration agent
    - Executes test cases with specified numbering
    - Evaluates responses using RAGAS metrics
    - Supports both AWS Bedrock and OpenAI as LLM judges
    - Generates custom test reports
    """
    
    def __init__(self, config):
        """
        Initialize the RAG Testing Agent
        
        Args:
            config: TestConfig object with configuration settings
        """
        self.config = config
        self.logger = self._setup_logging()
        self.test_results: List[TestResult] = []
        
        # Initialize components (will be imported from other modules)
        self.report_generator = None  # ReportGenerator(config)
        self.test_case_manager = None  # TestCaseManager(config)
        self.rag_integration = None  # RAGSystemIntegration(config)
        
        # Initialize LLM for evaluation
        self._setup_llm()
    
    def _setup_logging(self):
        """Setup logging configuration"""
        logger = logging.getLogger(__name__)
        logger.setLevel(getattr(logging, self.config.log_level))
        
        # Create logs directory if it doesn't exist
        log_dir = Path(self.config.log_file).parent
        log_dir.mkdir(parents=True, exist_ok=True)
        
        # File handler
        fh = logging.FileHandler(self.config.log_file)
        fh.setLevel(getattr(logging, self.config.log_level))
        
        # Console handler
        ch = logging.StreamHandler()
        ch.setLevel(getattr(logging, self.config.log_level))
        
        # Formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        fh.setFormatter(formatter)
        ch.setFormatter(formatter)
        
        logger.addHandler(fh)
        logger.addHandler(ch)
        
        return logger
        
    def _setup_llm(self):
        """Setup the LLM for evaluation based on configuration"""
        try:
            if self.config.llm_provider == "openai":
                self.llm = OpenAI(
                    model_name=self.config.openai_model,
                    temperature=self.config.temperature,
                    api_key=self.config.openai_api_key
                )
                self.logger.info(f"Initialized OpenAI LLM: {self.config.openai_model}")
                
            elif self.config.llm_provider == "bedrock":
                import boto3
                
                # Create Bedrock runtime client
                bedrock_runtime = boto3.client(
                    'bedrock-runtime',
                    region_name=self.config.aws_region,
                    aws_access_key_id=self.config.aws_access_key_id,
                    aws_secret_access_key=self.config.aws_secret_access_key
                )
                
                self.llm = BedrockLLM(
                    model_id=self.config.bedrock_model_id,
                    client=bedrock_runtime,
                    model_kwargs={
                        "temperature": self.config.temperature,
                        "max_tokens": 4096
                    }
                )
                self.logger.info(f"Initialized Bedrock LLM: {self.config.bedrock_model_id}")
            else:
                raise ValueError(f"Unsupported LLM provider: {self.config.llm_provider}")
                
        except Exception as e:
            self.logger.error(f"Error setting up LLM: {str(e)}")
            raise
    
    async def run_tests(
        self, 
        test_case_ids: Optional[List[str]] = None,
        start_number: int = 1,
        end_number: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Run the specified test cases or all test cases.
        
        Args:
            test_case_ids: List of specific test case IDs to run. If None, runs all.
            start_number: Starting test case number (for numbered execution)
            end_number: Ending test case number (optional)
            
        Returns:
            Dictionary containing test results and summary
        """
        self.logger.info(f"Starting test execution. Test cases: {test_case_ids or 'ALL'}")
        self.logger.info(f"Test range: {start_number} to {end_number or 'END'}")
        
        # Get test cases to run
        test_cases = self._get_test_cases(test_case_ids, start_number, end_number)
        
        if not test_cases:
            self.logger.warning("No test cases found to execute")
            return {"status": "NO_TESTS", "results": []}
        
        # Execute tests
        results = []
        for idx, test_case in enumerate(test_cases, start=start_number):
            self.logger.info(f"Executing test {idx}/{len(test_cases)}: {test_case.get('name', test_case['id'])}")
            
            try:
                result = await self._execute_single_test(test_case, test_number=idx)
                results.append(result)
                self.test_results.append(result)
                
                # Log test result
                self.logger.info(
                    f"Test {idx} completed: {result.status} (Score: {result.score:.2f})"
                )
                
            except Exception as e:
                self.logger.error(f"Error executing test {test_case['id']}: {str(e)}")
                error_result = TestResult(
                    test_id=test_case['id'],
                    test_name=test_case['name'],
                    status="ERROR",
                    score=0.0,
                    metrics={},
                    execution_time=0.0,
                    timestamp=datetime.now(),
                    error_message=str(e)
                )
                results.append(error_result)
                self.test_results.append(error_result)
        
        # Generate report
        report_path = await self._generate_report(self.test_results)
        
        summary = {
            "status": "COMPLETED",
            "total_tests": len(test_cases),
            "passed": len([r for r in results if r.status == "PASSED"]),
            "failed": len([r for r in results if r.status == "FAILED"]),
            "errors": len([r for r in results if r.status == "ERROR"]),
            "results": [r.dict() for r in results],
            "report_path": str(report_path)
        }
        
        self.logger.info(f"Test execution completed: {summary['passed']}/{summary['total_tests']} passed")
        
        return summary
    
    def _get_test_cases(
        self, 
        test_case_ids: Optional[List[str]], 
        start_number: int, 
        end_number: Optional[int]
    ) -> List[Dict[str, Any]]:
        """Get test cases based on IDs or number range"""
        # This would normally use TestCaseManager
        # For now, return placeholder
        return []
    
    async def _execute_single_test(
        self, 
        test_case: Dict[str, Any],
        test_number: int
    ) -> TestResult:
        """Execute a single test case and return the result"""
        start_time = datetime.now()
        
        try:
            # Get response from RAG system (would use RAGSystemIntegration)
            rag_response = await self._query_rag_system(
                test_case['question'],
                test_case.get('context', {})
            )
            
            # Prepare data for RAGAS evaluation
            evaluation_data = {
                "question": [test_case['question']],
                "answer": [rag_response['answer']],
                "contexts": [rag_response.get('contexts', [])],
                "ground_truth": [test_case.get('expected_answer', '')]
            }
            
            # Run RAGAS evaluation
            metrics = await self._evaluate_with_ragas(evaluation_data)
            
            # Determine test status based on thresholds
            status = self._determine_test_status(
                metrics, 
                test_case.get('thresholds', {})
            )
            
            execution_time = (datetime.now() - start_time).total_seconds()
            
            return TestResult(
                test_id=test_case['id'],
                test_name=test_case['name'],
                status=status,
                score=metrics.get('overall_score', 0.0),
                metrics=metrics,
                execution_time=execution_time,
                timestamp=start_time,
                details={
                    "test_number": test_number,
                    "question": test_case['question'],
                    "answer": rag_response['answer'],
                    "expected_answer": test_case.get('expected_answer', ''),
                    "contexts": rag_response.get('contexts', [])
                }
            )
            
        except Exception as e:
            execution_time = (datetime.now() - start_time).total_seconds()
            self.logger.error(f"Error in test execution: {str(e)}")
            return TestResult(
                test_id=test_case['id'],
                test_name=test_case['name'],
                status="ERROR",
                score=0.0,
                metrics={},
                execution_time=execution_time,
                timestamp=start_time,
                error_message=str(e),
                details={"test_number": test_number}
            )
    
    async def _query_rag_system(
        self, 
        question: str, 
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Query the RAG system (placeholder for RAGSystemIntegration)"""
        # This would use RAGSystemIntegration to connect to orchestration agent
        return {
            "answer": "Sample answer",
            "contexts": ["Sample context"]
        }
    
    async def _evaluate_with_ragas(
        self, 
        data: Dict[str, List]
    ) -> Dict[str, float]:
        """Run RAGAS evaluation on the provided data"""
        try:
            # Create DataFrame for RAGAS
            df = pd.DataFrame(data)
            
            # Define metrics to evaluate
            metrics_to_evaluate = [
                faithfulness,
                answer_relevancy,
                context_precision,
                context_recall,
                answer_correctness,
                answer_similarity
            ]
            
            # Run evaluation
            result = evaluate(
                df,
                metrics=metrics_to_evaluate,
                llm=self.llm
            )
            
            # Extract scores
            scores = {}
            for metric in metrics_to_evaluate:
                metric_name = metric.name
                if metric_name in result:
                    scores[metric_name] = float(result[metric_name].iloc[0])
            
            # Calculate overall score
            scores['overall_score'] = sum(scores.values()) / len(scores) if scores else 0.0
            
            return scores
            
        except Exception as e:
            self.logger.error(f"Error in RAGAS evaluation: {str(e)}")
            return {"overall_score": 0.0}
    
    def _determine_test_status(
        self, 
        metrics: Dict[str, float], 
        thresholds: Dict[str, float]
    ) -> str:
        """Determine test status based on metric thresholds"""
        # Merge with default thresholds
        thresholds = {**self.config.default_thresholds, **thresholds}
        
        # Check if any metric fails
        for metric, threshold in thresholds.items():
            if metric in metrics and metrics[metric] < threshold:
                self.logger.debug(
                    f"Metric {metric} below threshold: {metrics[metric]:.2f} < {threshold}"
                )
                return "FAILED"
        
        return "PASSED"
    
    async def _generate_report(
        self, 
        test_results: List[TestResult]
    ) -> Path:
        """Generate test report (placeholder for ReportGenerator)"""
        # This would use ReportGenerator
        report_dir = Path(self.config.report_output_dir)
        report_dir.mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_path = report_dir / f"test_report_{timestamp}.json"
        
        # Save basic JSON report
        with open(report_path, 'w') as f:
            json.dump([r.dict() for r in test_results], f, indent=2, default=str)
        
        return report_path
    
    def get_test_summary(self) -> Dict[str, Any]:
        """Get summary of all test results"""
        if not self.test_results:
            return {"message": "No tests executed yet"}
        
        total_tests = len(self.test_results)
        passed = len([r for r in self.test_results if r.status == "PASSED"])
        failed = len([r for r in self.test_results if r.status == "FAILED"])
        errors = len([r for r in self.test_results if r.status == "ERROR"])
        
        avg_score = sum(r.score for r in self.test_results) / total_tests if total_tests > 0 else 0
        
        return {
            "total_tests": total_tests,
            "passed": passed,
            "failed": failed,
            "errors": errors,
            "pass_rate": (passed / total_tests) * 100 if total_tests > 0 else 0,
            "average_score": avg_score,
            "execution_time": sum(r.execution_time for r in self.test_results)
        }
