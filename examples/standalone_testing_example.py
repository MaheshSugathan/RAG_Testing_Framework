#!/usr/bin/env python3
"""
Standalone Example: How to Use RAG Testing Concepts
This example demonstrates testing concepts without RAGAS dependencies.
"""

import asyncio
import aiohttp
import json
from datetime import datetime
from typing import Dict, List, Any, Optional

class TestResult:
    """Simple test result model"""
    def __init__(self, test_id: str, test_name: str, status: str, score: float, 
                 metrics: Dict[str, float], execution_time: float, timestamp: datetime,
                 error_message: str = None, details: Dict[str, Any] = None):
        self.test_id = test_id
        self.test_name = test_name
        self.status = status
        self.score = score
        self.metrics = metrics
        self.execution_time = execution_time
        self.timestamp = timestamp
        self.error_message = error_message
        self.details = details or {}

class RAGAppTester:
    """Standalone RAG app tester that demonstrates testing concepts"""
    
    def __init__(self, rag_url: str = "http://localhost:8000"):
        self.rag_url = rag_url
        self.test_results = []
        self.default_thresholds = {
            "faithfulness": 0.7,
            "answer_relevancy": 0.7,
            "context_precision": 0.6,
            "context_recall": 0.7,
            "answer_correctness": 0.7,
            "answer_similarity": 0.7,
            "overall_score": 0.7
        }
    
    async def query_rag_system(self, question: str) -> Dict[str, Any]:
        """Query the RAG system"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.rag_url}/query",
                    json={"question": question}
                ) as response:
                    if response.status == 200:
                        return await response.json()
                    else:
                        return {"error": f"HTTP {response.status}"}
        except Exception as e:
            return {"error": str(e)}
    
    def evaluate_response(self, question: str, expected_answer: str, rag_response: Dict[str, Any]) -> Dict[str, float]:
        """Evaluate RAG response using simple heuristics"""
        if "error" in rag_response:
            return {metric: 0.0 for metric in self.default_thresholds.keys()}
        
        answer = rag_response.get("answer", "")
        contexts = rag_response.get("contexts", [])
        
        metrics = {}
        
        # Faithfulness: How grounded is the answer in context
        if contexts and len(contexts) > 0:
            context_words = set()
            for ctx in contexts:
                context_words.update(ctx.lower().split())
            answer_words = set(answer.lower().split())
            overlap = len(context_words.intersection(answer_words))
            metrics["faithfulness"] = min(0.9, overlap / max(len(answer_words), 1) * 2)
        else:
            metrics["faithfulness"] = 0.3
        
        # Answer Relevancy: How relevant is the answer to the question
        question_words = set(question.lower().split())
        answer_words = set(answer.lower().split())
        overlap = len(question_words.intersection(answer_words))
        metrics["answer_relevancy"] = min(0.9, overlap / max(len(question_words), 1) * 3)
        
        # Context Precision: Quality of retrieved contexts
        if contexts:
            metrics["context_precision"] = min(0.9, len(contexts) * 0.3)
        else:
            metrics["context_precision"] = 0.1
        
        # Context Recall: How well contexts cover the answer
        if contexts and expected_answer:
            gt_words = set(expected_answer.lower().split())
            ctx_words = set()
            for ctx in contexts:
                ctx_words.update(ctx.lower().split())
            overlap = len(gt_words.intersection(ctx_words))
            metrics["context_recall"] = min(0.9, overlap / max(len(gt_words), 1))
        else:
            metrics["context_recall"] = 0.5
        
        # Answer Correctness: How correct is the answer
        if expected_answer:
            gt_words = set(expected_answer.lower().split())
            answer_words = set(answer.lower().split())
            overlap = len(gt_words.intersection(answer_words))
            metrics["answer_correctness"] = min(0.9, overlap / max(len(gt_words), 1) * 1.5)
        else:
            metrics["answer_correctness"] = 0.6
        
        # Answer Similarity: Semantic similarity
        if expected_answer and answer:
            gt_words = set(expected_answer.lower().split())
            answer_words = set(answer.lower().split())
            overlap = len(gt_words.intersection(answer_words))
            metrics["answer_similarity"] = min(0.9, overlap / max(len(gt_words), 1) * 1.2)
        else:
            metrics["answer_similarity"] = 0.5
        
        # Overall score
        metrics["overall_score"] = sum(metrics.values()) / len(metrics)
        
        return metrics
    
    def determine_status(self, metrics: Dict[str, float], thresholds: Dict[str, float]) -> str:
        """Determine test status based on thresholds"""
        # Merge with default thresholds
        merged_thresholds = {**self.default_thresholds, **thresholds}
        
        # Check if any metric fails
        for metric, threshold in merged_thresholds.items():
            if metric in metrics and metrics[metric] < threshold:
                return "FAILED"
        
        return "PASSED"
    
    async def run_single_test(self, test_case: Dict[str, Any]) -> TestResult:
        """Run a single test case"""
        start_time = datetime.now()
        
        try:
            # Query the RAG system
            rag_response = await self.query_rag_system(test_case["question"])
            
            # Evaluate the response
            metrics = self.evaluate_response(
                test_case["question"],
                test_case.get("expected_answer", ""),
                rag_response
            )
            
            # Determine status
            status = self.determine_status(metrics, test_case.get("thresholds", {}))
            
            # Handle errors
            if "error" in rag_response:
                status = "ERROR"
            
            execution_time = (datetime.now() - start_time).total_seconds()
            
            # Create test result
            result = TestResult(
                test_id=test_case["id"],
                test_name=test_case["name"],
                status=status,
                score=metrics.get("overall_score", 0.0),
                metrics=metrics,
                execution_time=execution_time,
                timestamp=start_time,
                error_message=rag_response.get("error"),
                details={
                    "question": test_case["question"],
                    "expected_answer": test_case.get("expected_answer", ""),
                    "actual_answer": rag_response.get("answer", ""),
                    "contexts": rag_response.get("contexts", []),
                    "thresholds": test_case.get("thresholds", {})
                }
            )
            
            self.test_results.append(result)
            return result
            
        except Exception as e:
            execution_time = (datetime.now() - start_time).total_seconds()
            result = TestResult(
                test_id=test_case["id"],
                test_name=test_case["name"],
                status="ERROR",
                score=0.0,
                metrics={},
                execution_time=execution_time,
                timestamp=start_time,
                error_message=str(e),
                details={"question": test_case["question"]}
            )
            self.test_results.append(result)
            return result
    
    async def run_tests(self, test_cases: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Run multiple test cases"""
        results = []
        
        for test_case in test_cases:
            result = await self.run_single_test(test_case)
            results.append(result)
        
        # Calculate summary
        total_tests = len(results)
        passed = len([r for r in results if r.status == "PASSED"])
        failed = len([r for r in results if r.status == "FAILED"])
        errors = len([r for r in results if r.status == "ERROR"])
        
        avg_score = sum(r.score for r in results) / total_tests if total_tests > 0 else 0
        pass_rate = (passed / total_tests) * 100 if total_tests > 0 else 0
        
        return {
            "status": "COMPLETED",
            "total_tests": total_tests,
            "passed": passed,
            "failed": failed,
            "errors": errors,
            "pass_rate": pass_rate,
            "average_score": avg_score,
            "results": results
        }
    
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

async def main():
    """Main function demonstrating RAG testing concepts"""
    print("Standalone RAG Testing Example")
    print("=" * 40)
    
    # Initialize tester
    tester = RAGAppTester("http://localhost:8000")
    
    # Sample test cases
    test_cases = [
        {
            "id": "test_001",
            "name": "Basic AI Question",
            "question": "What is artificial intelligence?",
            "expected_answer": "Artificial Intelligence (AI) is a branch of computer science that aims to create machines capable of intelligent behavior",
            "thresholds": {
                "faithfulness": 0.7,
                "answer_relevancy": 0.8,
                "answer_correctness": 0.7,
                "overall_score": 0.7
            }
        },
        {
            "id": "test_002",
            "name": "RAG Benefits Question",
            "question": "What are the benefits of using RAG systems?",
            "expected_answer": "Benefits include up-to-date information, reduced hallucination, transparency with source citation, cost-effectiveness, and domain-specific customization",
            "thresholds": {
                "faithfulness": 0.8,
                "answer_relevancy": 0.8,
                "answer_correctness": 0.8,
                "overall_score": 0.8
            }
        },
        {
            "id": "test_003",
            "name": "Machine Learning Question",
            "question": "How does machine learning work?",
            "expected_answer": "Machine Learning (ML) is a subset of AI that enables computers to learn and improve from experience without being explicitly programmed",
            "thresholds": {
                "faithfulness": 0.7,
                "answer_relevancy": 0.8,
                "answer_correctness": 0.7,
                "overall_score": 0.7
            }
        }
    ]
    
    try:
        # Run tests
        print("Running tests...")
        results = await tester.run_tests(test_cases)
        
        # Print summary
        print(f"\nTest Summary:")
        print(f"- Total Tests: {results['total_tests']}")
        print(f"- Passed: {results['passed']}")
        print(f"- Failed: {results['failed']}")
        print(f"- Errors: {results['errors']}")
        print(f"- Pass Rate: {results['pass_rate']:.1f}%")
        print(f"- Average Score: {results['average_score']:.2f}")
        
        # Print detailed results
        print(f"\nDetailed Results:")
        print("-" * 30)
        
        for result in results['results']:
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
            
            # Show question and answer
            if result.details.get("question"):
                print(f"  Question: {result.details['question']}")
                if result.details.get("actual_answer"):
                    print(f"  Answer: {result.details['actual_answer'][:100]}...")
        
        # Get overall summary
        print(f"\nOverall Summary:")
        print("-" * 20)
        summary = tester.get_test_summary()
        print(f"Total Tests: {summary['total_tests']}")
        print(f"Passed: {summary['passed']}")
        print(f"Failed: {summary['failed']}")
        print(f"Errors: {summary['errors']}")
        print(f"Pass Rate: {summary['pass_rate']:.1f}%")
        print(f"Average Score: {summary['average_score']:.2f}")
        print(f"Total Execution Time: {summary['execution_time']:.2f}s")
        
        print("\n" + "=" * 40)
        print("✅ Testing completed successfully!")
        print("\nThis demonstrates:")
        print("1. How to structure test cases")
        print("2. How to evaluate RAG responses")
        print("3. How to calculate RAGAS-style metrics")
        print("4. How to determine pass/fail status")
        print("5. How to generate comprehensive reports")
        
    except Exception as e:
        print(f"Error running tests: {e}")
        print("\nMake sure your sample RAG application is running on http://localhost:8000")

if __name__ == "__main__":
    print("Make sure your sample RAG application is running on http://localhost:8000")
    print("You can start it with: python sample_rag_app/minimal_app.py")
    print()
    
    asyncio.run(main())
