#!/usr/bin/env python3
"""
Minimal RAG Application for Testing Framework
A simplified version that works without complex dependencies.
"""

import os
import logging
from typing import List, Dict, Any, Optional
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Minimal RAG Application",
    description="A minimal RAG application for testing the RAG Testing Framework",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Simple in-memory storage for demonstration
documents_store = []
qa_chain = None

# Pydantic models
class QueryRequest(BaseModel):
    question: str
    context: Optional[Dict[str, Any]] = None
    k: int = 5

class QueryResponse(BaseModel):
    answer: str
    contexts: List[str]
    metadata: Dict[str, Any]

class DocumentUploadRequest(BaseModel):
    content: str
    metadata: Optional[Dict[str, Any]] = None

class StatusResponse(BaseModel):
    status: str
    message: str
    vectorstore_size: int
    is_ready: bool

def initialize_components():
    """Initialize minimal RAG components"""
    global qa_chain
    
    try:
        # Simple mock LLM for testing
        class MockLLM:
            def __call__(self, prompt):
                # Simple keyword-based responses for demonstration
                if "artificial intelligence" in prompt.lower():
                    return "Artificial Intelligence (AI) is a branch of computer science that aims to create machines capable of intelligent behavior."
                elif "machine learning" in prompt.lower():
                    return "Machine Learning (ML) is a subset of AI that enables computers to learn and improve from experience without being explicitly programmed."
                elif "rag" in prompt.lower() or "retrieval" in prompt.lower():
                    return "RAG (Retrieval-Augmented Generation) is a technique that combines the power of large language models with external knowledge retrieval to provide more accurate and up-to-date responses."
                elif "testing" in prompt.lower():
                    return "Software testing frameworks provide structured approaches to testing applications, ensuring quality, reliability, and maintainability."
                else:
                    return "This is a mock response. The actual answer would depend on the retrieved context and the specific question asked."
        
        qa_chain = MockLLM()
        logger.info("Minimal RAG components initialized successfully")
        
    except Exception as e:
        logger.error(f"Error initializing components: {str(e)}")
        raise

@app.get("/", response_model=StatusResponse)
async def root():
    """Root endpoint with status information"""
    return StatusResponse(
        status="running",
        message="Minimal RAG Application is running",
        vectorstore_size=len(documents_store),
        is_ready=qa_chain is not None
    )

@app.get("/status", response_model=StatusResponse)
async def get_status():
    """Get application status"""
    return await root()

@app.post("/query", response_model=QueryResponse)
async def query_rag(request: QueryRequest):
    """Query the RAG system"""
    global qa_chain
    
    if not qa_chain:
        raise HTTPException(status_code=503, detail="RAG system not initialized")
    
    try:
        # Simple mock retrieval - return some sample contexts
        sample_contexts = [
            "Artificial Intelligence (AI) is a branch of computer science that aims to create machines capable of intelligent behavior.",
            "Machine Learning (ML) is a subset of AI that enables computers to learn and improve from experience without being explicitly programmed.",
            "RAG (Retrieval-Augmented Generation) is a technique that combines the power of large language models with external knowledge retrieval.",
            "Software testing frameworks provide structured approaches to testing applications, ensuring quality, reliability, and maintainability."
        ]
        
        # Get answer from mock LLM
        answer = qa_chain(request.question)
        
        # Simple context matching
        relevant_contexts = []
        for context in sample_contexts:
            if any(word.lower() in context.lower() for word in request.question.split() if len(word) > 3):
                relevant_contexts.append(context)
        
        if not relevant_contexts:
            relevant_contexts = sample_contexts[:2]  # Default contexts
        
        # Prepare metadata
        metadata = {
            "question": request.question,
            "retrieved_docs": len(relevant_contexts),
            "context": request.context or {}
        }
        
        return QueryResponse(
            answer=answer,
            contexts=relevant_contexts,
            metadata=metadata
        )
        
    except Exception as e:
        logger.error(f"Error querying RAG system: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")

@app.post("/documents/upload")
async def upload_document(request: DocumentUploadRequest):
    """Upload a single document"""
    global documents_store
    
    try:
        # Add to simple store
        documents_store.append({
            "content": request.content,
            "metadata": request.metadata or {}
        })
        
        return {"message": "Document uploaded successfully", "doc_id": f"doc_{len(documents_store)}"}
        
    except Exception as e:
        logger.error(f"Error uploading document: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error uploading document: {str(e)}")

@app.post("/documents/ingest")
async def ingest_documents(directory_path: str):
    """Ingest documents from a directory"""
    global documents_store
    
    try:
        # Simple file reading
        path = Path(directory_path)
        if not path.exists():
            raise HTTPException(status_code=404, detail="Directory not found")
        
        count = 0
        for file_path in path.glob("*.txt"):
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    documents_store.append({
                        "content": content,
                        "metadata": {"source": str(file_path)}
                    })
                    count += 1
            except Exception as e:
                logger.warning(f"Could not read file {file_path}: {e}")
        
        return {
            "message": f"Successfully ingested {count} documents",
            "chunks": count
        }
        
    except Exception as e:
        logger.error(f"Error ingesting documents: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error ingesting documents: {str(e)}")

@app.get("/documents/search")
async def search_documents(query: str, k: int = 5):
    """Search for similar documents"""
    try:
        # Simple keyword search
        results = []
        for doc in documents_store:
            if any(word.lower() in doc["content"].lower() for word in query.split() if len(word) > 2):
                results.append({
                    "content": doc["content"][:200] + "..." if len(doc["content"]) > 200 else doc["content"],
                    "metadata": doc["metadata"]
                })
        
        return {"query": query, "results": results[:k]}
        
    except Exception as e:
        logger.error(f"Error searching documents: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error searching documents: {str(e)}")

@app.delete("/documents/clear")
async def clear_documents():
    """Clear all documents"""
    global documents_store
    
    try:
        documents_store.clear()
        return {"message": "All documents cleared successfully"}
        
    except Exception as e:
        logger.error(f"Error clearing documents: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error clearing documents: {str(e)}")

# Initialize components on startup
initialize_components()

if __name__ == "__main__":
    uvicorn.run(
        "minimal_app:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
