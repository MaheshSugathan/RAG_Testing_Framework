"""
Enhanced RAG Application with Multi-Turn Conversation Support
A RAG application with conversation history tracking and context-aware responses.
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

from langchain_community.document_loaders import TextLoader, DirectoryLoader
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import OpenAIEmbeddings, HuggingFaceEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.llms import OpenAI
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="RAG Application with Multi-Turn Conversation",
    description="A RAG application with conversation history tracking and context-aware responses",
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

# Global variables for RAG components
vectorstore = None
qa_chain = None
embeddings = None
llm = None

# Conversation storage (in production, use Redis or database)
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
    """Initialize RAG components"""
    global vectorstore, qa_chain, embeddings, llm
    
    try:
        # Initialize embeddings
        if os.getenv("OPENAI_API_KEY"):
            embeddings = OpenAIEmbeddings(api_key=os.getenv("OPENAI_API_KEY"))
            logger.info("Using OpenAI embeddings")
        else:
            embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
            logger.info("Using HuggingFace embeddings")
        
        # Initialize LLM
        if os.getenv("OPENAI_API_KEY"):
            llm = OpenAI(
                model_name="gpt-3.5-turbo",
                api_key=os.getenv("OPENAI_API_KEY"),
                temperature=0.1
            )
            logger.info("Using OpenAI LLM")
        else:
            # Use a simple mock LLM for testing without OpenAI
            class MockLLM:
                def __call__(self, prompt):
                    return "This is a mock response. The actual answer would depend on the retrieved context and the specific question asked."
            llm = MockLLM()
            logger.info("Using mock LLM")
        
        # Initialize vectorstore
        persist_directory = "./chroma_db"
        vectorstore = Chroma(
            persist_directory=persist_directory,
            embedding_function=embeddings
        )
        
        # Create QA chain with conversation context
        prompt_template = """You are a helpful assistant. Use the following pieces of context and conversation history to answer the question at the end.

Context:
{context}

Conversation History:
{conversation_history}

Current Question: {question}

Instructions:
- If the question refers to something from the conversation history, use that context
- If you don't know the answer based on the provided context, just say that you don't know
- Be conversational and acknowledge previous parts of the conversation when relevant
- Don't try to make up an answer

Answer:"""
        
        PROMPT = PromptTemplate(
            template=prompt_template,
            input_variables=["context", "conversation_history", "question"]
        )
        
        qa_chain = RetrievalQA.from_chain_type(
            llm=llm,
            chain_type="stuff",
            retriever=vectorstore.as_retriever(search_kwargs={"k": 5}),
            chain_type_kwargs={"prompt": PROMPT},
            return_source_documents=True
        )
        
        logger.info("RAG components initialized successfully")
        
    except Exception as e:
        logger.error(f"Error initializing components: {str(e)}")
        raise

def get_or_create_session(session_id: Optional[str] = None) -> str:
    """Get existing session or create new one"""
    if session_id and session_id in conversation_sessions:
        # Update last activity
        conversation_sessions[session_id].last_activity = datetime.now()
        return session_id
    else:
        # Create new session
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
    """Format conversation history for the prompt"""
    if not messages:
        return "No previous conversation."
    
    # Take only the last max_messages
    recent_messages = messages[-max_messages:] if len(messages) > max_messages else messages
    
    formatted_history = []
    for msg in recent_messages:
        role = "Human" if msg.role == "user" else "Assistant"
        formatted_history.append(f"{role}: {msg.content}")
    
    return "\n".join(formatted_history)

@app.on_event("startup")
async def startup_event():
    """Initialize components on startup"""
    initialize_components()

@app.get("/", response_model=StatusResponse)
async def root():
    """Root endpoint with status information"""
    global vectorstore
    
    cleanup_old_sessions()
    
    vectorstore_size = 0
    if vectorstore:
        try:
            collection = vectorstore._collection
            vectorstore_size = collection.count()
        except:
            vectorstore_size = 0
    
    return StatusResponse(
        status="running",
        message="RAG Application with Multi-Turn Conversation is running",
        vectorstore_size=vectorstore_size,
        is_ready=vectorstore is not None and qa_chain is not None,
        active_sessions=len(conversation_sessions)
    )

@app.get("/status", response_model=StatusResponse)
async def get_status():
    """Get application status"""
    return await root()

@app.post("/conversation", response_model=ConversationResponse)
async def conversation_query(request: ConversationRequest):
    """Query the RAG system with conversation support"""
    global qa_chain, vectorstore
    
    if not qa_chain or not vectorstore:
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
        
        # Query the RAG system with conversation context
        if conversation_history:
            # Use conversation-aware prompt
            result = qa_chain({
                "query": request.question,
                "conversation_history": conversation_history
            })
        else:
            # Use regular query
            result = qa_chain({"query": request.question})
        
        # Extract answer and contexts
        answer = result.get("result", "")
        source_docs = result.get("source_documents", [])
        
        # Format contexts
        contexts = [doc.page_content for doc in source_docs]
        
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
            "retrieved_docs": len(source_docs),
            "context": request.context or {},
            "conversation_length": len(session.messages),
            "has_history": bool(conversation_history)
        }
        
        return ConversationResponse(
            answer=answer,
            contexts=contexts,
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
    global qa_chain, vectorstore
    
    if not qa_chain or not vectorstore:
        raise HTTPException(status_code=503, detail="RAG system not initialized")
    
    try:
        # Query the RAG system
        result = qa_chain({"query": request.question})
        
        # Extract answer and contexts
        answer = result.get("result", "")
        source_docs = result.get("source_documents", [])
        
        # Format contexts
        contexts = [doc.page_content for doc in source_docs]
        
        # Prepare metadata
        metadata = {
            "question": request.question,
            "retrieved_docs": len(source_docs),
            "context": request.context or {}
        }
        
        return QueryResponse(
            answer=answer,
            contexts=contexts,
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
    global vectorstore, embeddings
    
    if not vectorstore or not embeddings:
        raise HTTPException(status_code=503, detail="RAG system not initialized")
    
    try:
        from langchain.schema import Document
        doc = Document(
            page_content=request.content,
            metadata=request.metadata or {}
        )
        
        vectorstore.add_documents([doc])
        
        return {"message": "Document uploaded successfully", "doc_id": "uploaded_doc"}
        
    except Exception as e:
        logger.error(f"Error uploading document: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error uploading document: {str(e)}")

@app.post("/documents/ingest")
async def ingest_documents(directory_path: str):
    """Ingest documents from a directory"""
    global vectorstore, embeddings
    
    if not vectorstore or not embeddings:
        raise HTTPException(status_code=503, detail="RAG system not initialized")
    
    try:
        if os.path.isfile(directory_path):
            loader = TextLoader(directory_path)
            documents = loader.load()
        else:
            loader = DirectoryLoader(directory_path, glob="**/*.txt")
            documents = loader.load()
        
        if not documents:
            raise HTTPException(status_code=404, detail="No documents found")
        
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )
        split_docs = text_splitter.split_documents(documents)
        
        vectorstore.add_documents(split_docs)
        
        return {
            "message": f"Successfully ingested {len(split_docs)} document chunks",
            "chunks": len(split_docs)
        }
        
    except Exception as e:
        logger.error(f"Error ingesting documents: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error ingesting documents: {str(e)}")

@app.get("/documents/search")
async def search_documents(query: str, k: int = 5):
    """Search for similar documents"""
    global vectorstore
    
    if not vectorstore:
        raise HTTPException(status_code=503, detail="RAG system not initialized")
    
    try:
        docs = vectorstore.similarity_search(query, k=k)
        
        results = []
        for doc in docs:
            results.append({
                "content": doc.page_content,
                "metadata": doc.metadata
            })
        
        return {"query": query, "results": results}
        
    except Exception as e:
        logger.error(f"Error searching documents: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error searching documents: {str(e)}")

@app.delete("/documents/clear")
async def clear_documents():
    """Clear all documents from the vectorstore"""
    global vectorstore
    
    if not vectorstore:
        raise HTTPException(status_code=503, detail="RAG system not initialized")
    
    try:
        vectorstore._collection.delete()
        return {"message": "All documents cleared successfully"}
        
    except Exception as e:
        logger.error(f"Error clearing documents: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error clearing documents: {str(e)}")

if __name__ == "__main__":
    uvicorn.run(
        "app_with_conversation:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
