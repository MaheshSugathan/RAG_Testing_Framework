# RAG Testing Framework - Examples

This directory contains examples showing how to use the RAG Testing Framework to test RAG applications.

## Examples

### 1. `rag_testing_workflow.ipynb` ⭐ **RECOMMENDED**
**Complete Jupyter Notebook Workflow** - A comprehensive step-by-step guide through the entire RAG testing process.

### 2. `multiturn_conversation_testing.ipynb` 🆕 **NEW**
**Multi-Turn Conversation Testing** - Interactive testing of conversation capabilities and session management.

**Features (Complete Workflow):**
- **Interactive notebook** with step-by-step execution
- **Complete workflow**: Start RAG app → Ingest documents → Generate test cases → Execute tests → Generate reports
- **Visual output** with progress indicators and detailed results
- **Report generation** in both JSON and HTML formats
- **Educational** - explains each step and concept

**Features (Multi-Turn Conversation):**
- **Session management** - Create and track conversation sessions
- **Conversation history** - Preserve context across multiple turns
- **Context-aware responses** - Build upon previous exchanges
- **Multiple sessions** - Handle concurrent conversations
- **Legacy compatibility** - Test single-turn queries still work

**Usage:**
```bash
# For complete RAG testing workflow
jupyter notebook examples/rag_testing_workflow.ipynb

# For multi-turn conversation testing
jupyter notebook examples/multiturn_conversation_testing.ipynb

# Or use JupyterLab
jupyter lab examples/rag_testing_workflow.ipynb
```

### 2. `test_sample_rag_app.py`
**Full Framework Example** - Shows how to use the complete RAGTestingAgent with the testing framework.

**Features:**
- Uses the full `RAGTestingAgent` class
- Demonstrates all testing patterns (specific IDs, numbered ranges, all tests)
- Shows how to integrate with the framework components
- Includes mock RAGAS evaluator to avoid dependency issues

**Usage:**
```bash
# Make sure your RAG app is running
python sample_rag_app/minimal_app.py

# Run the example
python examples/test_sample_rag_app.py
```

### 3. `standalone_testing_example.py`
**Standalone Example** - Shows RAG testing concepts without framework dependencies.

**Features:**
- Independent of the main testing framework
- Demonstrates core testing concepts
- Uses simple heuristics for evaluation
- No external dependencies (except aiohttp)

**Usage:**
```bash
# Make sure your RAG app is running
python sample_rag_app/minimal_app.py

# Run the standalone example
python examples/standalone_testing_example.py
```

## How to Use These Examples

### Prerequisites

1. **Sample RAG App Running**: Your RAG application should be running on `http://localhost:8000`
   ```bash
   cd sample_rag_app
   python minimal_app.py
   ```

2. **Test the Connection**: Verify your RAG app is responding
   ```bash
   curl http://localhost:8000/status
   ```

### Running the Examples

#### Option 1: Full Framework Example
```bash
cd /Users/mahesh/aitesting/rag_testing_framework
python examples/test_sample_rag_app.py
```

#### Option 2: Standalone Example
```bash
cd /Users/mahesh/aitesting/rag_testing_framework
python examples/standalone_testing_example.py
```

## What You'll Learn

### From `test_sample_rag_app.py`:
1. **Framework Integration**: How to use the complete testing framework
2. **Test Configuration**: Setting up TestConfig for your RAG system
3. **Custom Agents**: Creating custom testing agents for specific RAG systems
4. **Test Execution**: Running different types of tests (specific, ranged, all)
5. **Result Analysis**: Understanding test results and metrics
6. **Report Generation**: How reports are automatically generated

### From `standalone_testing_example.py`:
1. **Core Concepts**: Understanding RAG testing fundamentals
2. **Metric Calculation**: How to calculate RAGAS-style metrics
3. **Test Structure**: Organizing test cases and results
4. **Evaluation Logic**: Implementing evaluation heuristics
5. **Status Determination**: How to determine pass/fail status
6. **Summary Generation**: Creating test summaries and reports

## Key Concepts Demonstrated

### 1. Test Case Structure
```python
test_case = {
    "id": "test_001",
    "name": "Basic AI Question",
    "question": "What is artificial intelligence?",
    "expected_answer": "Expected answer text...",
    "thresholds": {
        "faithfulness": 0.7,
        "answer_relevancy": 0.8,
        "answer_correctness": 0.7,
        "overall_score": 0.7
    }
}
```

### 2. RAGAS Metrics
- **Faithfulness**: How grounded is the answer in context
- **Answer Relevancy**: How relevant is the answer to the question
- **Context Precision**: Quality of retrieved contexts
- **Context Recall**: How well contexts cover the answer
- **Answer Correctness**: How correct is the answer vs expected
- **Answer Similarity**: Semantic similarity to expected answer

### 3. Test Execution Patterns
```python
# Run specific tests
results = await testing_agent.run_tests(test_case_ids=["test_001", "test_002"])

# Run numbered range
results = await testing_agent.run_tests(start_number=1, end_number=5)

# Run all tests
results = await testing_agent.run_tests()
```

### 4. Result Analysis
```python
print(f"Pass Rate: {results['pass_rate']:.1f}%")
print(f"Average Score: {results['average_score']:.2f}")

for result in results['results']:
    print(f"{result.test_name}: {result.status} ({result.score:.2f})")
```

## Troubleshooting

### Common Issues

1. **RAG App Not Running**
   ```bash
   # Check if app is running
   curl http://localhost:8000/status
   
   # Start the app
   cd sample_rag_app
   python minimal_app.py
   ```

2. **Import Errors**
   ```bash
   # Install missing dependencies
   pip install aiohttp
   ```

3. **Connection Errors**
   - Verify the RAG app URL in the configuration
   - Check if the app is listening on the correct port
   - Ensure no firewall is blocking the connection

4. **Low Test Scores**
   - Check if your RAG app is properly configured
   - Verify document ingestion worked
   - Review test case expectations
   - Adjust thresholds if needed

## Next Steps

After running these examples:

1. **Customize Test Cases**: Create your own test cases for your specific RAG application
2. **Adjust Thresholds**: Fine-tune thresholds based on your requirements
3. **Add More Metrics**: Implement additional evaluation metrics
4. **Integrate with CI/CD**: Set up automated testing in your pipeline
5. **Monitor Performance**: Track test results over time

## Contributing

Feel free to add more examples or improve existing ones:

1. Create new example files following the naming pattern
2. Update this README with descriptions of new examples
3. Ensure examples are self-contained and well-documented
4. Test examples with the sample RAG app before submitting

## Support

If you encounter issues with these examples:

1. Check the troubleshooting section above
2. Review the main framework documentation
3. Verify your RAG application is working correctly
4. Check the logs for detailed error messages
