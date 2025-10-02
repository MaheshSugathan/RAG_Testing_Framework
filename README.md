# RAG Testing Framework

A comprehensive framework for testing and evaluating Retrieval-Augmented Generation (RAG) systems using RAGAS metrics and automated testing workflows.

## 🚀 Quick Start

### 1. Clone and Setup
```bash
git clone <your-repo-url>
cd rag_testing_framework
pip install -r sample_rag_app/requirements.txt
```

### 2. Run the Complete Demo
```bash
# Start the sample RAG application
cd sample_rag_app
python minimal_app.py

# In another terminal, run the testing workflow
cd examples
jupyter notebook rag_testing_workflow.ipynb
```

### 3. Quick Testing Example
```bash
cd sample_rag_app
python simple_testing_demo.py
```

## 📁 Project Structure

```
rag_testing_framework/
├── 📁 agents/                    # Core testing agents
│   ├── testing_agent.py         # Main RAG testing agent
│   └── __init__.py
├── 📁 config/                    # Configuration management
│   ├── settings.py              # TestConfig and settings
│   └── __init__.py
├── 📁 integrations/              # RAG system integrations
│   ├── rag_integration.py       # RAG system connector
│   └── __init__.py
├── 📁 test_cases/               # Test case management
│   ├── test_case_manager.py     # Test case operations
│   ├── generators.py            # Test case generation
│   └── __init__.py
├── 📁 utils/                     # Utility functions
│   ├── report_generator.py      # Test report generation
│   ├── metrics_calculator.py    # Metrics calculation
│   └── __init__.py
├── 📁 examples/                  # Usage examples and demos
│   ├── rag_testing_workflow.ipynb  # Complete workflow notebook ⭐
│   ├── test_sample_rag_app.py   # Full framework example
│   ├── standalone_testing_example.py # Standalone example
│   └── README.md                # Examples documentation
├── 📁 sample_rag_app/           # Sample RAG application
│   ├── minimal_app.py           # Minimal RAG app for testing
│   ├── app.py                   # Full RAG application
│   ├── documents/               # Sample documents
│   ├── test_data/               # Test cases and data
│   ├── requirements.txt         # Dependencies
│   └── README.md               # Sample app documentation
└── 📄 README.md                 # This file
```

## 🎯 Key Features

### ✅ **Complete RAG Testing Workflow**
- **Document Ingestion**: Load and process documents into RAG systems
- **Test Case Generation**: Automatically generate test cases from documents
- **Automated Testing**: Run comprehensive tests against RAG applications
- **Report Generation**: Create detailed HTML and JSON reports

### ✅ **RAGAS Metrics Evaluation**
- **Faithfulness**: How grounded the answer is in context
- **Answer Relevancy**: How relevant the answer is to the question
- **Context Precision**: Quality of retrieved contexts
- **Context Recall**: How well contexts cover the answer
- **Answer Correctness**: How correct is the answer vs expected
- **Answer Similarity**: Semantic similarity to expected answer

### ✅ **Flexible Integration**
- **Multiple RAG Systems**: Works with any RAG application via REST API
- **Configurable Thresholds**: Customize pass/fail criteria
- **Mock Evaluation**: Works without external dependencies
- **LLM Judge Support**: Optional LLM-based evaluation

### ✅ **Comprehensive Examples**
- **Jupyter Notebook**: Interactive step-by-step workflow
- **Standalone Scripts**: Ready-to-run examples
- **Sample RAG App**: Complete RAG application for testing
- **Documentation**: Extensive guides and tutorials

## 📚 Documentation

### 🎓 **Getting Started**
- [Examples README](examples/README.md) - How to use the examples
- [Sample RAG App](sample_rag_app/README.md) - Sample application guide
- [Testing Guide](sample_rag_app/how_to_test_rag_app.md) - Testing methodology

### 📖 **Framework Components**
- [Testing Agent](agents/testing_agent.py) - Core testing logic
- [Configuration](config/settings.py) - Framework settings
- [Report Generator](utils/report_generator.py) - Report creation
- [Test Case Manager](test_cases/test_case_manager.py) - Test case operations

### 🔧 **Usage Examples**
- [Complete Workflow Notebook](examples/rag_testing_workflow.ipynb) - ⭐ **Start Here**
- [Standalone Example](examples/standalone_testing_example.py) - Basic usage
- [Full Framework Example](examples/test_sample_rag_app.py) - Advanced usage

## 🚀 Usage Examples

### 1. **Interactive Notebook Workflow** (Recommended)
```bash
cd examples
jupyter notebook rag_testing_workflow.ipynb
```
This notebook provides a complete step-by-step workflow:
- Start sample RAG app
- Ingest documents
- Generate test cases
- Execute tests
- Generate reports

### 2. **Quick Testing Demo**
```bash
cd sample_rag_app
python minimal_app.py  # Start RAG app in background
python simple_testing_demo.py  # Run tests
```

### 3. **Full Framework Integration**
```python
from config.settings import TestConfig
from agents.testing_agent import RAGTestingAgent

# Configure testing
config = TestConfig(
    rag_system_url="http://localhost:8000",
    default_thresholds={"overall_score": 0.7}
)

# Initialize and run tests
testing_agent = RAGTestingAgent(config)
results = await testing_agent.run_tests()
```

### 4. **Custom RAG System Testing**
```python
# Test your own RAG application
config = TestConfig(
    rag_system_url="http://your-rag-app:8000",
    rag_system_api_key="your-api-key"  # if needed
)

# Run comprehensive tests
results = await testing_agent.run_tests()
```

## 🔧 Configuration

### **TestConfig Options**
```python
config = TestConfig(
    # RAG System
    rag_system_url="http://localhost:8000",
    rag_timeout=60,
    
    # LLM Evaluation (optional)
    llm_provider="openai",
    openai_api_key="your-key",
    openai_model="gpt-3.5-turbo",
    
    # Test Thresholds
    default_thresholds={
        "faithfulness": 0.7,
        "answer_relevancy": 0.7,
        "context_precision": 0.6,
        "context_recall": 0.7,
        "answer_correctness": 0.7,
        "answer_similarity": 0.7,
        "overall_score": 0.7
    },
    
    # Reports
    report_output_dir="./reports",
    report_format="html"
)
```

## 📊 Test Results

### **Generated Reports**
- **JSON Reports**: Machine-readable format for analysis
- **HTML Reports**: Human-readable format with visual styling
- **Test Cases**: Saved test cases for reuse
- **Metrics**: Detailed RAGAS-style evaluation metrics

### **Sample Output**
```
Test Summary:
- Total Tests: 5
- Passed: 4 (80%)
- Failed: 1 (20%)
- Average Score: 0.75

Metrics:
- Faithfulness: 0.82
- Answer Relevancy: 0.78
- Context Precision: 0.65
- Answer Correctness: 0.80
```

## 🛠️ Development

### **Dependencies**
```bash
# Core dependencies
pip install fastapi uvicorn aiohttp
pip install pydantic pandas

# Optional: For LLM evaluation
pip install openai langchain

# Optional: For full RAGAS support
pip install ragas sentence-transformers
```

### **Running Tests**
```bash
# Test the sample RAG app
cd sample_rag_app
python test_app.py

# Test the framework
cd examples
python standalone_testing_example.py
```

## 🤝 Contributing

1. **Fork the repository**
2. **Create a feature branch**: `git checkout -b feature/amazing-feature`
3. **Commit changes**: `git commit -m 'Add amazing feature'`
4. **Push to branch**: `git push origin feature/amazing-feature`
5. **Open a Pull Request**

### **Development Guidelines**
- Follow the existing code structure
- Add comprehensive tests for new features
- Update documentation for any changes
- Use type hints and docstrings
- Follow PEP 8 style guidelines

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **RAGAS**: For the evaluation metrics framework
- **LangChain**: For RAG system integrations
- **FastAPI**: For the sample RAG application
- **Community**: For feedback and contributions

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/your-repo/issues)
- **Discussions**: [GitHub Discussions](https://github.com/your-repo/discussions)
- **Documentation**: See the `examples/` and `sample_rag_app/` directories

---

## 🎯 Quick Links

- ⭐ **[Start Here: Complete Workflow Notebook](examples/rag_testing_workflow.ipynb)**
- 📚 **[Examples Documentation](examples/README.md)**
- 🔧 **[Sample RAG App](sample_rag_app/README.md)**
- 📖 **[Testing Guide](sample_rag_app/how_to_test_rag_app.md)**
- 🚀 **[Quick Demo](sample_rag_app/simple_testing_demo.py)**

**Ready to test your RAG system? Start with the [Complete Workflow Notebook](examples/rag_testing_workflow.ipynb)!** 🚀