"""
RAG System Integration
Handles communication with the RAG system's orchestration agent.
"""

import asyncio
import aiohttp
import json
import logging
from typing import Dict, List, Optional, Any
from pathlib import Path


class RAGSystemIntegration:
    """
    Integration module to connect with RAG system orchestration agent.
    
    This module can connect to:
    - LangChain-based RAG agents
    - LangGraph multi-agent systems
    - AgentCore orchestration layers
    - Custom RAG implementations via REST API
    """
    
    def __init__(self, config):
        """
        Initialize RAG system integration
        
        Args:
            config: TestConfig object with configuration settings
        """
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.base_url = config.rag_system_url
        self.api_key = config.rag_system_api_key
        self.timeout = config.rag_timeout
        
        # Session for HTTP requests
        self.session: Optional[aiohttp.ClientSession] = None
    
    async def _get_session(self) -> aiohttp.ClientSession:
        """Get or create aiohttp session"""
        if self.session is None or self.session.closed:
            timeout = aiohttp.ClientTimeout(total=self.timeout)
            headers = {}
            
            if self.api_key:
                headers['Authorization'] = f'Bearer {self.api_key}'
            headers['Content-Type'] = 'application/json'
            
            self.session = aiohttp.ClientSession(
                timeout=timeout,
                headers=headers
            )
        
        return self.session
    
    async def query_rag_system(
        self,
        question: str,
        context: Dict[str, Any] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Query the RAG system orchestration agent.
        
        Args:
            question: The question to ask the RAG system
            context: Additional context for the query
            **kwargs: Additional parameters to pass to the RAG system
            
        Returns:
            Dictionary containing:
                - answer: The RAG system's answer
                - contexts: List of retrieved contexts
                - metadata: Additional metadata from the RAG system
        """
        self.logger.info(f"Querying RAG system: {question[:100]}...")
        
        try:
            session = await self._get_session()
            
            # Prepare request payload
            payload = {
                "question": question,
                "context": context or {},
                **kwargs
            }
            
            # Send request to RAG system
            async with session.post(
                f"{self.base_url}/query",
                json=payload
            ) as response:
                
                if response.status != 200:
                    error_text = await response.text()
                    self.logger.error(f"RAG system error: {response.status} - {error_text}")
                    raise Exception(f"RAG system returned status {response.status}")
                
                result = await response.json()
                
                self.logger.info("Successfully received response from RAG system")
                
                return {
                    "answer": result.get("answer", ""),
                    "contexts": result.get("contexts", []),
                    "metadata": result.get("metadata", {})
                }
                
        except aiohttp.ClientError as e:
            self.logger.error(f"Network error querying RAG system: {str(e)}")
            raise Exception(f"Failed to connect to RAG system: {str(e)}")
        
        except Exception as e:
            self.logger.error(f"Error querying RAG system: {str(e)}")
            raise
    
    async def query_rag_system_batch(
        self,
        questions: List[str],
        contexts: Optional[List[Dict[str, Any]]] = None
    ) -> List[Dict[str, Any]]:
        """
        Query the RAG system with multiple questions in batch.
        
        Args:
            questions: List of questions
            contexts: List of contexts (optional, one per question)
            
        Returns:
            List of response dictionaries
        """
        self.logger.info(f"Querying RAG system with {len(questions)} questions in batch")
        
        if contexts is None:
            contexts = [{}] * len(questions)
        
        tasks = [
            self.query_rag_system(q, c)
            for q, c in zip(questions, contexts)
        ]
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Handle exceptions
        processed_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                self.logger.error(f"Error in batch query {i}: {str(result)}")
                processed_results.append({
                    "answer": "",
                    "contexts": [],
                    "metadata": {"error": str(result)}
                })
            else:
                processed_results.append(result)
        
        return processed_results
    
    async def connect_to_langgraph_agent(
        self,
        agent_id: str,
        message: str,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Connect to a specific LangGraph agent in the multi-agent system.
        
        Args:
            agent_id: ID of the agent to connect to
            message: Message to send to the agent
            **kwargs: Additional parameters
            
        Returns:
            Agent response
        """
        self.logger.info(f"Connecting to LangGraph agent: {agent_id}")
        
        try:
            session = await self._get_session()
            
            payload = {
                "agent_id": agent_id,
                "message": message,
                **kwargs
            }
            
            async with session.post(
                f"{self.base_url}/agents/{agent_id}/invoke",
                json=payload
            ) as response:
                
                if response.status != 200:
                    error_text = await response.text()
                    self.logger.error(f"Agent error: {response.status} - {error_text}")
                    raise Exception(f"Agent returned status {response.status}")
                
                result = await response.json()
                return result
                
        except Exception as e:
            self.logger.error(f"Error connecting to agent: {str(e)}")
            raise
    
    async def get_system_status(self) -> Dict[str, Any]:
        """
        Get the status of the RAG system.
        
        Returns:
            System status information
        """
        try:
            session = await self._get_session()
            
            async with session.get(f"{self.base_url}/status") as response:
                if response.status == 200:
                    return await response.json()
                else:
                    return {"status": "unknown", "error": await response.text()}
                    
        except Exception as e:
            self.logger.error(f"Error getting system status: {str(e)}")
            return {"status": "error", "message": str(e)}
    
    async def close(self):
        """Close the HTTP session"""
        if self.session and not self.session.closed:
            await self.session.close()
            self.logger.info("RAG system connection closed")
    
    def __del__(self):
        """Cleanup on deletion"""
        if self.session and not self.session.closed:
            asyncio.create_task(self.close())