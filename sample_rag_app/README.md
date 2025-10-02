# Sample RAG Application

A simple RAG (Retrieval-Augmented Generation) application built with FastAPI, LangChain, and ChromaDB for testing the RAG Testing Framework.

## Features

- **Document Ingestion**: Upload and process documents into a vector store
- **Query Interface**: Ask questions and get answers based on retrieved context
- **Multi-Turn Conversations**: Maintain conversation history and context across multiple exchanges
- **Session Management**: Track conversation sessions with automatic cleanup
- **Vector Search**: Semantic search through document embeddings
- **REST API**: FastAPI-based endpoints for easy integration
- **Mock LLM Support**: Works without OpenAI API key for testing
- **Context-Aware Responses**: Build upon previous conversation turns

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Up Environment (Optional)

Copy the example environment file and configure:

```bash
cp env.example .env
# Edit .env with your OpenAI API key if you want to use real LLM
```

### 3. Start the Application

**Option A: Minimal App with Conversation (Recommended for testing)**
```bash
python minimal_app_with_conversation.py
```

**Option B: Full App with Conversation**
```bash
python app_with_conversation.py
```

**Option C: Original Apps (Single-turn only)**
```bash
# Minimal app
python minimal_app.py

# Full app
python app.py
```

The application will start on `http://localhost:8000`

### 4. Test the Application

**Test Multi-Turn Conversations:**
```bash
# Run the conversation test script
python test_conversation.py
```

**Manual conversation testing:**
```bash
# Start a conversation
curl -X POST "http://localhost:8000/conversation" \
  -H "Content-Type: application/json" \
  -d '{"question": "What is artificial intelligence?"}'

# Continue the conversation (use session_id from previous response)
curl -X POST "http://localhost:8000/conversation" \
  -H "Content-Type: application/json" \
  -d '{"question": "Can you tell me more about machine learning?", "session_id": "your-session-id"}'
```

**Legacy single-turn testing:**
```bash
# Ingest sample documents
curl -X POST "http://localhost:8000/documents/ingest?directory_path=./documents"

# Query the system
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{"question": "What is artificial intelligence?"}'
```

**Using the RAG Testing Framework:**
```bash
# Go to examples directory and run the notebook
cd ../examples
jupyter notebook rag_testing_workflow.ipynb
```

## API Endpoints

### Status
- `GET /` - Root endpoint with status information
- `GET /status` - Application status (includes active sessions count)

### Multi-Turn Conversations
- `POST /conversation` - Start or continue a conversation
- `GET /conversations` - List all active conversation sessions
- `GET /conversations/{session_id}` - Get specific conversation details
- `DELETE /conversations/{session_id}` - Delete a specific conversation
- `DELETE /conversations` - Clear all conversations

### Legacy Single-Turn Query
- `POST /query` - Query the RAG system with a question (single-turn)

### Documents
- `POST /documents/upload` - Upload a single document
- `POST /documents/ingest` - Ingest documents from a directory
- `GET /documents/search` - Search for similar documents
- `DELETE /documents/clear` - Clear all documents

## Multi-Turn Conversation Features

### **Conversation Management**
- **Session Tracking**: Each conversation has a unique session ID
- **History Preservation**: Maintains conversation context across multiple turns
- **Automatic Cleanup**: Sessions expire after 1 hour of inactivity
- **Configurable History**: Control how much conversation history to include

### **Context-Aware Responses**
- **Reference Resolution**: Can refer to previous parts of the conversation
- **Context Building**: Responses build upon earlier exchanges
- **Conversation Flow**: Maintains natural conversation progression

### **Session Management**
```python
# Start a conversation
response = requests.post("/conversation", json={
    "question": "What is AI?",
    "include_history": True
})

# Continue with session ID
session_id = response.json()["session_id"]
response = requests.post("/conversation", json={
    "question": "Tell me more about that",
    "session_id": session_id,
    "include_history": True
})
```

## Configuration

The application supports both OpenAI and local mock LLM modes:

- **With OpenAI API Key**: Uses GPT-3.5-turbo for responses
- **Without API Key**: Uses a mock LLM that returns placeholder responses

## Integration with RAG Testing Framework

This sample application is designed to work with the RAG Testing Framework:

1. **Query Endpoint**: The `/query` endpoint matches the expected interface
2. **Response Format**: Returns answer, contexts, and metadata
3. **Status Endpoint**: Provides health check for testing framework
4. **Document Management**: Supports document ingestion for test data

## Testing

The application includes sample documents in the `documents/` directory:

- `ai_basics.txt` - Introduction to artificial intelligence
- `rag_systems.txt` - Information about RAG systems
- `testing_frameworks.txt` - Software testing framework concepts

These documents provide a knowledge base for testing RAG functionality.

## Development

### Adding New Documents

Place text files in the `documents/` directory and use the ingest endpoint to add them to the vector store.

### Customizing the LLM

Modify the `initialize_components()` function in `app.py` to use different LLM providers or models.

### Adjusting Chunk Size

Modify the `RecursiveCharacterTextSplitter` parameters in the ingest endpoint to change how documents are split.

## Troubleshooting

### Common Issues

1. **Import Errors**
   - Make sure all dependencies are installed: `pip install -r requirements.txt`
   - Check that you're using Python 3.8 or higher

2. **Port Already in Use**
   - The application uses port 8000 by default
   - Change the port in `app.py` if needed: `uvicorn.run("app:app", port=8001)`

3. **Vector Store Issues**
   - Delete the `chroma_db` directory to reset the vector store
   - Make sure the application has write permissions in the current directory

4. **Document Ingestion Fails**
   - Check that the `documents/` directory exists and contains `.txt` files
   - Verify file permissions and encoding (UTF-8 recommended)

5. **Testing Framework Integration Issues**
   - Ensure the RAG testing framework is properly installed
   - Check that the sample app is running before running integration tests

### Getting Help

- Check the application logs for detailed error messages
- Test with the minimal app first: `python minimal_app.py`
- Ensure all dependencies are up to date
- Use the RAG Testing Framework examples for comprehensive testing

### Performance Tips

- Use OpenAI embeddings and LLM for better performance (requires API key)
- Adjust chunk size and overlap for your specific use case
- Consider using a more powerful embedding model for better retrieval
