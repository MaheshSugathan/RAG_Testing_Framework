#!/usr/bin/env python3
"""
Minimal RAG Application with Multi-Turn Conversation Support
A simplified version that works without complex dependencies but supports conversations.
"""

import os
import logging
import uuid
from typing import List, Dict, Any, Optional
from pathlib import Path
from datetime import datetime, timedelta

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import uvicorn

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Minimal RAG Application with Conversation",
    description="A minimal RAG application with conversation support for testing",
    version="2.0.0"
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

# Conversation storage
conversation_sessions = {}
MAX_CONVERSATION_HISTORY = 10
SESSION_TIMEOUT = timedelta(hours=1)

# Pydantic models
class ConversationMessage(BaseModel):
    role: str = Field(..., description="Role: 'user' or 'assistant'")
    content: str = Field(..., description="Message content")
    timestamp: datetime = Field(default_factory=datetime.now)

class ConversationRequest(BaseModel):
    question: str = Field(..., description="Current question")
    session_id: Optional[str] = Field(None, description="Conversation session ID")
    context: Optional[Dict[str, Any]] = Field(None, description="Additional context")
    k: int = Field(5, description="Number of documents to retrieve")
    include_history: bool = Field(True, description="Whether to include conversation history")

class ConversationResponse(BaseModel):
    answer: str = Field(..., description="Response answer")
    contexts: List[str] = Field(..., description="Retrieved contexts")
    session_id: str = Field(..., description="Session ID")
    conversation_history: List[ConversationMessage] = Field(..., description="Full conversation history")
    metadata: Dict[str, Any] = Field(..., description="Response metadata")

class ConversationSession(BaseModel):
    session_id: str
    created_at: datetime
    last_activity: datetime
    messages: List[ConversationMessage]
    context: Dict[str, Any]

class SessionListResponse(BaseModel):
    sessions: List[ConversationSession]
    total_count: int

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
    active_sessions: int

def initialize_components():
    """Initialize minimal RAG components"""
    global qa_chain
    
    try:
        # Enhanced mock LLM with conversation awareness
        class ConversationAwareMockLLM:
            def __call__(self, prompt, conversation_history=""):
                # Simple keyword-based responses with conversation context
                question = prompt.lower()
                
                # Check for conversation context
                if "previous" in conversation_history.lower() or "earlier" in conversation_history.lower():
                    if "artificial intelligence" in question:
                        return "As I mentioned earlier, AI is a branch of computer science. To elaborate further, it involves creating systems that can perform tasks that typically require human intelligence."
                    elif "machine learning" in question:
                        return "Building on our previous discussion, Machine Learning is indeed a subset of AI. It specifically focuses on algorithms that can learn patterns from data."
                    elif "rag" in question or "retrieval" in question:
                        return "Continuing from what we discussed, RAG systems are particularly useful because they combine the power of LLMs with real-time information retrieval."
                
                # Base responses
                if "artificial intelligence" in question:
                    return "Artificial Intelligence (AI) is a branch of computer science that aims to create machines capable of intelligent behavior."
                elif "machine learning" in question:
                    return "Machine Learning (ML) is a subset of AI that enables computers to learn and improve from experience without being explicitly programmed."
                elif "rag" in question or "retrieval" in question:
                    return "RAG (Retrieval-Augmented Generation) is a technique that combines the power of large language models with external knowledge retrieval to provide more accurate and up-to-date responses."
                elif "testing" in question:
                    return "Software testing frameworks provide structured approaches to testing applications, ensuring quality, reliability, and maintainability."
                elif "conversation" in question or "chat" in question:
                    return "I'm designed to maintain context across multiple turns of conversation, remembering what we've discussed previously."
                else:
                    return "This is a mock response. The actual answer would depend on the retrieved context and the specific question asked."
        
        qa_chain = ConversationAwareMockLLM()
        logger.info("Minimal RAG components with conversation support initialized successfully")
        
    except Exception as e:
        logger.error(f"Error initializing components: {str(e)}")
        raise

def get_or_create_session(session_id: Optional[str] = None) -> str:
    """Get existing session or create new one"""
    if session_id and session_id in conversation_sessions:
        conversation_sessions[session_id].last_activity = datetime.now()
        return session_id
    else:
        new_session_id = str(uuid.uuid4())
        conversation_sessions[new_session_id] = ConversationSession(
            session_id=new_session_id,
            created_at=datetime.now(),
            last_activity=datetime.now(),
            messages=[],
            context={}
        )
        return new_session_id

def cleanup_old_sessions():
    """Remove sessions that have timed out"""
    current_time = datetime.now()
    expired_sessions = [
        session_id for session_id, session in conversation_sessions.items()
        if current_time - session.last_activity > SESSION_TIMEOUT
    ]
    
    for session_id in expired_sessions:
        del conversation_sessions[session_id]
        logger.info(f"Cleaned up expired session: {session_id}")

def format_conversation_history(messages: List[ConversationMessage], max_messages: int = MAX_CONVERSATION_HISTORY) -> str:
    """Format conversation history for context"""
    if not messages:
        return ""
    
    recent_messages = messages[-max_messages:] if len(messages) > max_messages else messages
    
    formatted_history = []
    for msg in recent_messages:
        role = "Human" if msg.role == "user" else "Assistant"
        formatted_history.append(f"{role}: {msg.content}")
    
    return "\n".join(formatted_history)

@app.get("/", response_model=StatusResponse)
async def root():
    """Root endpoint with status information"""
    cleanup_old_sessions()
    
    return StatusResponse(
        status="running",
        message="Minimal RAG Application with Conversation is running",
        vectorstore_size=len(documents_store),
        is_ready=qa_chain is not None,
        active_sessions=len(conversation_sessions)
    )

@app.get("/status", response_model=StatusResponse)
async def get_status():
    """Get application status"""
    return await root()

@app.post("/conversation", response_model=ConversationResponse)
async def conversation_query(request: ConversationRequest):
    """Query the RAG system with conversation support"""
    global qa_chain
    
    if not qa_chain:
        raise HTTPException(status_code=503, detail="RAG system not initialized")
    
    try:
        # Get or create session
        session_id = get_or_create_session(request.session_id)
        session = conversation_sessions[session_id]
        
        # Add user message to conversation history
        user_message = ConversationMessage(
            role="user",
            content=request.question,
            timestamp=datetime.now()
        )
        session.messages.append(user_message)
        
        # Get conversation history if requested
        conversation_history = ""
        if request.include_history:
            conversation_history = format_conversation_history(session.messages)
        
        # Get answer from conversation-aware mock LLM
        answer = qa_chain(request.question, conversation_history)
        
        # Simple context matching with conversation awareness
        sample_contexts = [
            "Artificial Intelligence (AI) is a branch of computer science that aims to create machines capable of intelligent behavior.",
            "Machine Learning (ML) is a subset of AI that enables computers to learn and improve from experience without being explicitly programmed.",
            "RAG (Retrieval-Augmented Generation) is a technique that combines the power of large language models with external knowledge retrieval.",
            "Software testing frameworks provide structured approaches to testing applications, ensuring quality, reliability, and maintainability.",
            "Multi-turn conversations allow for context-aware interactions that build upon previous exchanges."
        ]
        
        # Enhanced context matching
        relevant_contexts = []
        question_words = request.question.lower().split()
        
        for context in sample_contexts:
            context_words = context.lower().split()
            # Check for word overlap
            overlap = len(set(question_words).intersection(set(context_words)))
            if overlap >= 2 or any(word in context.lower() for word in question_words if len(word) > 3):
                relevant_contexts.append(context)
        
        # Add conversation-specific context if discussing conversations
        if "conversation" in request.question.lower() or "chat" in request.question.lower():
            relevant_contexts.append("Multi-turn conversations allow for context-aware interactions that build upon previous exchanges.")
        
        if not relevant_contexts:
            relevant_contexts = sample_contexts[:2]
        
        # Add assistant message to conversation history
        assistant_message = ConversationMessage(
            role="assistant",
            content=answer,
            timestamp=datetime.now()
        )
        session.messages.append(assistant_message)
        
        # Prepare metadata
        metadata = {
            "question": request.question,
            "retrieved_docs": len(relevant_contexts),
            "context": request.context or {},
            "conversation_length": len(session.messages),
            "has_history": bool(conversation_history),
            "session_age_minutes": (datetime.now() - session.created_at).total_seconds() / 60
        }
        
        return ConversationResponse(
            answer=answer,
            contexts=relevant_contexts,
            session_id=session_id,
            conversation_history=session.messages,
            metadata=metadata
        )
        
    except Exception as e:
        logger.error(f"Error in conversation query: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing conversation: {str(e)}")

@app.post("/query", response_model=QueryResponse)
async def query_rag(request: QueryRequest):
    """Legacy query endpoint (single-turn)"""
    global qa_chain
    
    if not qa_chain:
        raise HTTPException(status_code=503, detail="RAG system not initialized")
    
    try:
        # Get answer from mock LLM
        answer = qa_chain(request.question)
        
        # Simple context matching
        sample_contexts = [
            "Artificial Intelligence (AI) is a branch of computer science that aims to create machines capable of intelligent behavior.",
            "Machine Learning (ML) is a subset of AI that enables computers to learn and improve from experience without being explicitly programmed.",
            "RAG (Retrieval-Augmented Generation) is a technique that combines the power of large language models with external knowledge retrieval.",
            "Software testing frameworks provide structured approaches to testing applications, ensuring quality, reliability, and maintainability."
        ]
        
        relevant_contexts = []
        for context in sample_contexts:
            if any(word.lower() in context.lower() for word in request.question.split() if len(word) > 3):
                relevant_contexts.append(context)
        
        if not relevant_contexts:
            relevant_contexts = sample_contexts[:2]
        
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

@app.get("/conversations", response_model=SessionListResponse)
async def list_conversations():
    """List all active conversation sessions"""
    cleanup_old_sessions()
    
    sessions = list(conversation_sessions.values())
    return SessionListResponse(
        sessions=sessions,
        total_count=len(sessions)
    )

@app.get("/conversations/{session_id}", response_model=ConversationSession)
async def get_conversation(session_id: str):
    """Get a specific conversation session"""
    if session_id not in conversation_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return conversation_sessions[session_id]

@app.delete("/conversations/{session_id}")
async def delete_conversation(session_id: str):
    """Delete a conversation session"""
    if session_id not in conversation_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    del conversation_sessions[session_id]
    return {"message": f"Session {session_id} deleted successfully"}

@app.delete("/conversations")
async def clear_all_conversations():
    """Clear all conversation sessions"""
    conversation_sessions.clear()
    return {"message": "All conversations cleared successfully"}

@app.post("/documents/upload")
async def upload_document(request: DocumentUploadRequest):
    """Upload a single document"""
    global documents_store
    
    try:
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
        "minimal_app_with_conversation:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
