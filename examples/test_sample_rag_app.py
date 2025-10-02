#!/usr/bin/env python3
"""
Example: How to Use RAGTestingAgent to Test Sample RAG App
This script demonstrates the exact usage of the testing_agent.py with a sample RAG app.
"""

import asyncio
import sys
import aiohttp
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional

# Import the testing framework components
from config.settings import TestConfig
from agents.testing_agent import RAGTestingAgent, TestResult

class SampleRAGIntegration:
    """Integration class to connect RAGTestingAgent with the sample RAG app"""
    
    def __init__(self, rag_url: str = "http://localhost:8000"):
        self.rag_url = rag_url
    
    async def query_rag_system(self, question: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Query the sample RAG system"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.rag_url}/query",
                    json={"question": question}
                ) as response:
                    if response.status == 200:
                        data = await response.json()
                        return {
                            "answer": data.get("answer", ""),
                            "contexts": data.get("contexts", []),
                            "metadata": data.get("metadata", {})
                        }
                    else:
                        return {
                            "answer": "",
                            "contexts": [],
                            "metadata": {"error": f"HTTP {response.status}"}
                        }
        except Exception as e:
            return {
                "answer": "",
                "contexts": [],
                "metadata": {"error": str(e)}
            }

class MockRAGASEvaluator:
    """Mock RAGAS evaluator for demonstration (since RAGAS has dependency issues)"""
    
    def __init__(self):
        self.metrics = [
            "faithfulness",
            "answer_relevancy", 
            "context_precision",
            "context_recall",
            "answer_correctness",
            "answer_similarity"
        ]
    
    async def evaluate(self, data: Dict[str, List]) -> Dict[str, float]:
        """Mock evaluation using simple heuristics"""
        question = data["question"][0]
        answer = data["answer"][0]
        contexts = data["contexts"][0]
        ground_truth = data["ground_truth"][0]
        
        # Simple scoring based on content analysis
        scores = {}
        
        # Faithfulness: How grounded is the answer in context
        if contexts and len(contexts) > 0:
            context_words = set()
            for ctx in contexts:
                context_words.update(ctx.lower().split())
            answer_words = set(answer.lower().split())
            overlap = len(context_words.intersection(answer_words))
            scores["faithfulness"] = min(0.9, overlap / max(len(answer_words), 1) * 2)
        else:
            scores["faithfulness"] = 0.3
        
        # Answer Relevancy: How relevant is the answer to the question
        question_words = set(question.lower().split())
        answer_words = set(answer.lower().split())
        overlap = len(question_words.intersection(answer_words))
        scores["answer_relevancy"] = min(0.9, overlap / max(len(question_words), 1) * 3)
        
        # Context Precision: Quality of retrieved contexts
        if contexts:
            scores["context_precision"] = min(0.9, len(contexts) * 0.3)
        else:
            scores["context_precision"] = 0.1
        
        # Context Recall: How well contexts cover the answer
        if contexts and ground_truth:
            gt_words = set(ground_truth.lower().split())
            ctx_words = set()
            for ctx in contexts:
                ctx_words.update(ctx.lower().split())
            overlap = len(gt_words.intersection(ctx_words))
            scores["context_recall"] = min(0.9, overlap / max(len(gt_words), 1))
        else:
            scores["context_recall"] = 0.5
        
        # Answer Correctness: How correct is the answer
        if ground_truth:
            gt_words = set(ground_truth.lower().split())
            answer_words = set(answer.lower().split())
            overlap = len(gt_words.intersection(answer_words))
            scores["answer_correctness"] = min(0.9, overlap / max(len(gt_words), 1) * 1.5)
        else:
            scores["answer_correctness"] = 0.6
        
        # Answer Similarity: Semantic similarity
        if ground_truth and answer:
            # Simple word overlap as similarity measure
            gt_words = set(ground_truth.lower().split())
            answer_words = set(answer.lower().split())
            overlap = len(gt_words.intersection(answer_words))
            scores["answer_similarity"] = min(0.9, overlap / max(len(gt_words), 1) * 1.2)
        else:
            scores["answer_similarity"] = 0.5
        
        # Overall score
        scores["overall_score"] = sum(scores.values()) / len(scores)
        
        return scores

class CustomRAGTestingAgent(RAGTestingAgent):
    """Custom RAG Testing Agent that works with the sample RAG app"""
    
    def __init__(self, config):
        super().__init__(config)
        self.rag_integration = SampleRAGIntegration(config.rag_system_url)
        self.ragas_evaluator = MockRAGASEvaluator()
    
    def _get_test_cases(self, test_case_ids: Optional[List[str]], start_number: int, end_number: Optional[int]) -> List[Dict[str, Any]]:
        """Get test cases for the sample RAG app"""
        # Sample test cases for the RAG app
        all_test_cases = [
            {
                "id": "test_001",
                "name": "Basic AI Question",
                "question": "What is artificial intelligence?",
                "expected_answer": "Artificial Intelligence (AI) is a branch of computer science that aims to create machines capable of intelligent behavior",
                "contexts": [],
                "metadata": {"category": "basic", "difficulty": "easy"},
                "thresholds": {
                    "faithfulness": 0.7,
                    "answer_relevancy": 0.8,
                    "answer_correctness": 0.7,
                    "overall_score": 0.7
                },
                "enabled": True
            },
            {
                "id": "test_002",
                "name": "RAG Benefits Question",
                "question": "What are the benefits of using RAG systems?",
                "expected_answer": "Benefits include up-to-date information, reduced hallucination, transparency with source citation, cost-effectiveness, and domain-specific customization",
                "contexts": [],
                "metadata": {"category": "intermediate", "difficulty": "medium"},
                "thresholds": {
                    "faithfulness": 0.8,
                    "answer_relevancy": 0.8,
                    "answer_correctness": 0.8,
                    "overall_score": 0.8
                },
                "enabled": True
            },
            {
                "id": "test_003",
                "name": "Machine Learning Question",
                "question": "How does machine learning work?",
                "expected_answer": "Machine Learning (ML) is a subset of AI that enables computers to learn and improve from experience without being explicitly programmed",
                "contexts": [],
                "metadata": {"category": "basic", "difficulty": "easy"},
                "thresholds": {
                    "faithfulness": 0.7,
                    "answer_relevancy": 0.8,
                    "answer_correctness": 0.7,
                    "overall_score": 0.7
                },
                "enabled": True
            },
            {
                "id": "test_004",
                "name": "Testing Frameworks Question",
                "question": "What types of testing frameworks exist?",
                "expected_answer": "Types include unit testing frameworks, integration testing frameworks, end-to-end testing frameworks, performance testing frameworks, and API testing frameworks",
                "contexts": [],
                "metadata": {"category": "intermediate", "difficulty": "medium"},
                "thresholds": {
                    "faithfulness": 0.7,
                    "answer_relevancy": 0.8,
                    "answer_correctness": 0.7,
                    "overall_score": 0.7
                },
                "enabled": True
            }
        ]
        
        # Filter by IDs if provided
        if test_case_ids:
            filtered_cases = [tc for tc in all_test_cases if tc["id"] in test_case_ids]
        else:
            filtered_cases = all_test_cases
        
        # Filter by number range if provided
        if end_number:
            filtered_cases = filtered_cases[start_number-1:end_number]
        elif start_number > 1:
            filtered_cases = filtered_cases[start_number-1:]
        
        return filtered_cases
    
    async def _query_rag_system(self, question: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Query the sample RAG system"""
        return await self.rag_integration.query_rag_system(question, context)
    
    async def _evaluate_with_ragas(self, data: Dict[str, List]) -> Dict[str, float]:
        """Use mock RAGAS evaluator"""
        return await self.ragas_evaluator.evaluate(data)

async def main():
    """Main function demonstrating how to use RAGTestingAgent"""
    print("Using RAGTestingAgent to Test Sample RAG App")
    print("=" * 50)
    
    # Step 1: Create configuration
    print("1. Creating TestConfig...")
    config = TestConfig(
        # RAG System Configuration
        rag_system_url="http://localhost:8000",
        rag_system_api_key=None,
        rag_timeout=60,
        
        # LLM Configuration (optional - will use mock if not provided)
        llm_provider="openai",
        openai_api_key="",  # Set your OpenAI API key here if you want to use real RAGAS
        openai_model="gpt-3.5-turbo",
        
        # Test Configuration
        test_timeout=60,
        default_thresholds={
            "faithfulness": 0.7,
            "answer_relevancy": 0.7,
            "context_precision": 0.6,
            "context_recall": 0.7,
            "answer_correctness": 0.7,
            "answer_similarity": 0.7,
            "overall_score": 0.7
        },
        
        # Report Configuration
        report_output_dir="./reports",
        report_format="json",
        include_visualizations=False,
        
        # Logging
        log_level="INFO",
        log_file="./logs/testing.log"
    )
    print("✓ TestConfig created")
    
    # Step 2: Initialize custom testing agent
    print("\n2. Initializing CustomRAGTestingAgent...")
    testing_agent = CustomRAGTestingAgent(config)
    print("✓ CustomRAGTestingAgent initialized")
    
    # Step 3: Run different types of tests
    print("\n3. Running tests...")
    
    # Test 1: Run specific test cases
    print("\n--- Test 1: Running specific test cases ---")
    results1 = await testing_agent.run_tests(test_case_ids=["test_001", "test_002"])
    
    print(f"Results Summary:")
    print(f"- Total Tests: {results1['total_tests']}")
    print(f"- Passed: {results1['passed']}")
    print(f"- Failed: {results1['failed']}")
    print(f"- Errors: {results1['errors']}")
    print(f"- Pass Rate: {results1['passed']/results1['total_tests']*100:.1f}%")
    
    # Test 2: Run numbered range
    print("\n--- Test 2: Running numbered range (1-2) ---")
    results2 = await testing_agent.run_tests(start_number=1, end_number=2)
    
    print(f"Results Summary:")
    print(f"- Total Tests: {results2['total_tests']}")
    print(f"- Passed: {results2['passed']}")
    print(f"- Pass Rate: {results2['passed']/results2['total_tests']*100:.1f}%")
    
    # Test 3: Run all tests
    print("\n--- Test 3: Running all tests ---")
    results3 = await testing_agent.run_tests()
    
    print(f"Results Summary:")
    print(f"- Total Tests: {results3['total_tests']}")
    print(f"- Passed: {results3['passed']}")
    print(f"- Failed: {results3['failed']}")
    print(f"- Errors: {results3['errors']}")
    print(f"- Pass Rate: {results3['passed']/results3['total_tests']*100:.1f}%")
    
    # Step 4: Show detailed results
    print("\n4. Detailed Results:")
    print("-" * 30)
    
    for result_data in results3['results']:
        result = TestResult(**result_data)
        print(f"\nTest: {result.test_name}")
        print(f"  ID: {result.test_id}")
        print(f"  Status: {result.status}")
        print(f"  Overall Score: {result.score:.2f}")
        print(f"  Execution Time: {result.execution_time:.2f}s")
        
        print(f"  Metrics:")
        for metric, score in result.metrics.items():
            print(f"    - {metric}: {score:.2f}")
        
        if result.error_message:
            print(f"  Error: {result.error_message}")
    
    # Step 5: Generate test summary
    print("\n5. Test Summary:")
    print("-" * 20)
    summary = testing_agent.get_test_summary()
    print(f"Total Tests: {summary['total_tests']}")
    print(f"Passed: {summary['passed']}")
    print(f"Failed: {summary['failed']}")
    print(f"Errors: {summary['errors']}")
    print(f"Pass Rate: {summary['pass_rate']:.1f}%")
    print(f"Average Score: {summary['average_score']:.2f}")
    print(f"Total Execution Time: {summary['execution_time']:.2f}s")
    
    print("\n" + "=" * 50)
    print("✅ Testing completed successfully!")
    print("\nKey Points:")
    print("1. RAGTestingAgent provides structured testing with RAGAS metrics")
    print("2. You can run specific tests, numbered ranges, or all tests")
    print("3. Each test is evaluated against configurable thresholds")
    print("4. Detailed metrics help identify areas for improvement")
    print("5. Reports are automatically generated for analysis")

if __name__ == "__main__":
    print("Make sure your sample RAG application is running on http://localhost:8000")
    print("You can start it with: python sample_rag_app/minimal_app.py")
    print()
    
    asyncio.run(main())
