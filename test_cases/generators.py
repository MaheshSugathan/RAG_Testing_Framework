"""
Test Case Generator
Generates test cases using RAGAS and LLMs.
"""

import asyncio
import logging
import uuid
from typing import Dict, List, Optional, Any
from pathlib import Path

from ragas.testset.generator import TestsetGenerator
from ragas.testset.evolutions import simple, reasoning, multi_context
from langchain_community.document_loaders import TextLoader, DirectoryLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter


class TestCaseGenerator:
    """
    Generate test cases using RAGAS and LLMs.
    
    Features:
    - Generate test cases from documents
    - Generate test cases using RAGAS
    - Generate test cases from existing Q&A pairs
    - Support for different difficulty levels
    """
    
    def __init__(self, config):
        """
        Initialize Test Case Generator
        
        Args:
            config: TestConfig object with configuration settings
        """
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Will be initialized when needed
        self.llm = None
        self.embeddings = None
    
    def _initialize_llm(self):
        """Initialize LLM for test generation"""
        if self.llm is None:
            if self.config.llm_provider == "openai":
                from langchain_community.llms import OpenAI
                self.llm = OpenAI(
                    model_name=self.config.openai_model,
                    api_key=self.config.openai_api_key
                )
            elif self.config.llm_provider == "bedrock":
                from langchain_aws import BedrockLLM
                import boto3
                
                bedrock_runtime = boto3.client(
                    'bedrock-runtime',
                    region_name=self.config.aws_region,
                    aws_access_key_id=self.config.aws_access_key_id,
                    aws_secret_access_key=self.config.aws_secret_access_key
                )
                
                self.llm = BedrockLLM(
                    model_id=self.config.bedrock_model_id,
                    client=bedrock_runtime
                )
    
    def _initialize_embeddings(self):
        """Initialize embeddings for document processing"""
        if self.embeddings is None:
            if self.config.llm_provider == "openai":
                from langchain_community.embeddings import OpenAIEmbeddings
                self.embeddings = OpenAIEmbeddings(
                    api_key=self.config.openai_api_key
                )
            else:
                from langchain_community.embeddings import HuggingFaceEmbeddings
                self.embeddings = HuggingFaceEmbeddings()
    
    async def generate_from_documents(
        self,
        document_paths: List[str],
        count: int = 10,
        distributions: Dict[str, float] = None
    ) -> List[Dict[str, Any]]:
        """
        Generate test cases from documents using RAGAS.
        
        Args:
            document_paths: List of document file paths
            count: Number of test cases to generate
            distributions: Distribution of test types (simple, reasoning, multi_context)
            
        Returns:
            List of generated test cases
        """
        self.logger.info(f"Generating {count} test cases from {len(document_paths)} documents")
        
        try:
            # Initialize LLM and embeddings
            self._initialize_llm()
            self._initialize_embeddings()
            
            # Load documents
            documents = []
            for doc_path in document_paths:
                path = Path(doc_path)
                if path.is_file():
                    loader = TextLoader(str(path))
                    documents.extend(loader.load())
                elif path.is_dir():
                    loader = DirectoryLoader(str(path))
                    documents.extend(loader.load())
            
            self.logger.info(f"Loaded {len(documents)} documents")
            
            # Split documents
            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=1000,
                chunk_overlap=200
            )
            split_docs = text_splitter.split_documents(documents)
            
            # Generate test set using RAGAS
            generator = TestsetGenerator.with_openai()
            
            if distributions is None:
                distributions = {
                    simple: 0.4,
                    reasoning: 0.4,
                    multi_context: 0.2
                }
            
            testset = generator.generate_with_langchain_docs(
                split_docs,
                test_size=count,
                distributions=distributions,
                llm=self.llm
            )
            
            # Convert to test case format
            test_cases = []
            for idx, item in enumerate(testset.to_pandas().iterrows()):
                _, row = item
                test_case = {
                    "id": f"gen_{uuid.uuid4().hex[:8]}",
                    "name": f"Generated Test Case {idx + 1}",
                    "question": row.get("question", ""),
                    "expected_answer": row.get("ground_truth", ""),
                    "contexts": row.get("contexts", []),
                    "metadata": {
                        "generation_method": "ragas",
                        "evolution_type": row.get("evolution_type", ""),
                        "source": "documents"
                    },
                    "tags": ["generated", "ragas"],
                    "enabled": True
                }
                test_cases.append(test_case)
            
            self.logger.info(f"Generated {len(test_cases)} test cases")
            return test_cases
            
        except Exception as e:
            self.logger.error(f"Error generating test cases: {str(e)}")
            return []
    
    async def generate_from_questions(
        self,
        questions: List[str],
        contexts: Optional[List[List[str]]] = None
    ) -> List[Dict[str, Any]]:
        """
        Generate test cases from a list of questions.
        
        Args:
            questions: List of questions
            contexts: Optional list of contexts for each question
            
        Returns:
            List of test cases
        """
        self.logger.info(f"Generating test cases from {len(questions)} questions")
        
        test_cases = []
        
        for idx, question in enumerate(questions):
            test_case = {
                "id": f"q_{uuid.uuid4().hex[:8]}",
                "name": f"Question {idx + 1}",
                "question": question,
                "expected_answer": "",  # To be filled manually or by LLM
                "contexts": contexts[idx] if contexts and idx < len(contexts) else [],
                "metadata": {
                    "generation_method": "manual",
                    "source": "questions"
                },
                "tags": ["manual", "questions"],
                "enabled": True
            }
            test_cases.append(test_case)
        
        return test_cases
    
    async def generate_with_llm(
        self,
        topic: str,
        count: int = 10,
        difficulty: str = "medium"
    ) -> List[Dict[str, Any]]:
        """
        Generate test cases using LLM based on a topic.
        
        Args:
            topic: Topic for test case generation
            count: Number of test cases to generate
            difficulty: Difficulty level (easy, medium, hard)
            
        Returns:
            List of generated test cases
        """
        self.logger.info(f"Generating {count} test cases on topic: {topic}")
        
        try:
            self._initialize_llm()
            
            prompt = f"""
            Generate {count} test cases for a RAG system about {topic}.
            Difficulty level: {difficulty}
            
            For each test case, provide:
            1. A clear question
            2. Expected answer
            3. Key topics/tags
            
            Format the output as a JSON array.
            """
            
            # This is a simplified version - would need proper prompt engineering
            response = self.llm(prompt)
            
            # Parse response and create test cases
            # This would need proper JSON parsing
            test_cases = []
            
            self.logger.info(f"Generated {len(test_cases)} test cases")
            return test_cases
            
        except Exception as e:
            self.logger.error(f"Error generating test cases with LLM: {str(e)}")
            return []
    
    async def enrich_test_cases(
        self,
        test_cases: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Enrich existing test cases with additional information.
        
        Args:
            test_cases: List of test cases to enrich
            
        Returns:
            Enriched test cases
        """
        self.logger.info(f"Enriching {len(test_cases)} test cases")
        
        try:
            self._initialize_llm()
            
            enriched_cases = []
            
            for tc in test_cases:
                # If expected answer is missing, generate it
                if not tc.get("expected_answer"):
                    prompt = f"""
                    Question: {tc['question']}
                    Context: {tc.get('contexts', [])}
                    
                    Provide a concise, accurate answer to this question.
                    """
                    
                    answer = self.llm(prompt)
                    tc["expected_answer"] = answer.strip()
                
                # Add tags if missing
                if not tc.get("tags"):
                    tc["tags"] = ["enriched"]
                
                enriched_cases.append(tc)
            
            return enriched_cases
            
        except Exception as e:
            self.logger.error(f"Error enriching test cases: {str(e)}")
            return test_cases
