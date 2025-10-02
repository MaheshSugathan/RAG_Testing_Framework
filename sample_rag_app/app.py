"""
Sample RAG Application for Testing Framework
A simple RAG application built with FastAPI, LangChain, and ChromaDB for testing purposes.
"""

import os
import logging
from typing import List, Dict, Any, Optional
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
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
    title="Sample RAG Application",
    description="A sample RAG application for testing the RAG Testing Framework",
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

# Global variables for RAG components
vectorstore = None
qa_chain = None
embeddings = None
llm = None

# Pydantic models
class QueryRequest(BaseModel):
    question: str
    context: Optional[Dict[str, Any]] = None
    k: int = 5  # Number of documents to retrieve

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
        
        # Create QA chain
        prompt_template = """Use the following pieces of context to answer the question at the end. If you don't know the answer, just say that you don't know, don't try to make up an answer.

Context:
{context}

Question: {question}

Answer:"""
        
        PROMPT = PromptTemplate(
            template=prompt_template,
            input_variables=["context", "question"]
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

@app.on_event("startup")
async def startup_event():
    """Initialize components on startup"""
    initialize_components()

@app.get("/", response_model=StatusResponse)
async def root():
    """Root endpoint with status information"""
    global vectorstore
    
    vectorstore_size = 0
    if vectorstore:
        try:
            # Get collection count
            collection = vectorstore._collection
            vectorstore_size = collection.count()
        except:
            vectorstore_size = 0
    
    return StatusResponse(
        status="running",
        message="Sample RAG Application is running",
        vectorstore_size=vectorstore_size,
        is_ready=vectorstore is not None and qa_chain is not None
    )

@app.get("/status", response_model=StatusResponse)
async def get_status():
    """Get application status"""
    return await root()

@app.post("/query", response_model=QueryResponse)
async def query_rag(request: QueryRequest):
    """Query the RAG system"""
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

@app.post("/documents/upload")
async def upload_document(request: DocumentUploadRequest):
    """Upload a single document"""
    global vectorstore, embeddings
    
    if not vectorstore or not embeddings:
        raise HTTPException(status_code=503, detail="RAG system not initialized")
    
    try:
        # Create document
        from langchain.schema import Document
        doc = Document(
            page_content=request.content,
            metadata=request.metadata or {}
        )
        
        # Add to vectorstore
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
        # Load documents
        if os.path.isfile(directory_path):
            loader = TextLoader(directory_path)
            documents = loader.load()
        else:
            loader = DirectoryLoader(directory_path, glob="**/*.txt")
            documents = loader.load()
        
        if not documents:
            raise HTTPException(status_code=404, detail="No documents found")
        
        # Split documents
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )
        split_docs = text_splitter.split_documents(documents)
        
        # Add to vectorstore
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
        # Search for similar documents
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
        # Clear the collection
        vectorstore._collection.delete()
        
        return {"message": "All documents cleared successfully"}
        
    except Exception as e:
        logger.error(f"Error clearing documents: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error clearing documents: {str(e)}")

if __name__ == "__main__":
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
