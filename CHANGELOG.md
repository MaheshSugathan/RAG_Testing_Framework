# Changelog

All notable changes to the RAG Testing Framework will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Complete RAG Testing Framework with RAGAS metrics evaluation
- Sample RAG application for testing and demonstration
- Comprehensive Jupyter notebook workflow
- Multiple usage examples and documentation
- Standalone testing agent for dependency-free operation
- HTML and JSON report generation
- Test case management and generation
- Integration with various RAG systems via REST API

### Framework Components
- **Testing Agent**: Core RAG evaluation logic with RAGAS metrics
- **Configuration Management**: Flexible TestConfig for various setups
- **RAG Integration**: REST API integration for RAG systems
- **Test Case Manager**: Test case CRUD operations and filtering
- **Report Generator**: Comprehensive HTML and JSON reports
- **Metrics Calculator**: RAGAS-style evaluation metrics

### Sample RAG Application
- **Minimal App**: Lightweight RAG application for testing
- **Full App**: Complete RAG system with document ingestion
- **Sample Documents**: AI, RAG systems, and testing framework content
- **Test Cases**: Pre-generated test cases for demonstration
- **Documentation**: Comprehensive setup and usage guides

### Examples and Documentation
- **Complete Workflow Notebook**: Step-by-step interactive tutorial
- **Standalone Example**: Dependency-free testing demonstration
- **Full Framework Example**: Advanced usage patterns
- **Testing Guides**: Comprehensive documentation and tutorials
- **Quick Start**: Easy setup and demo scripts

### Features
- **Mock Evaluation**: Works without external dependencies
- **LLM Judge Support**: Optional OpenAI integration for evaluation
- **Configurable Thresholds**: Customizable pass/fail criteria
- **Async Support**: Asynchronous test execution
- **Error Handling**: Comprehensive error management and reporting
- **Extensible Design**: Easy to add new metrics and integrations

### Metrics Evaluated
- **Faithfulness**: How grounded the answer is in context
- **Answer Relevancy**: How relevant the answer is to the question
- **Context Precision**: Quality of retrieved contexts
- **Context Recall**: How well contexts cover the answer
- **Answer Correctness**: How correct is the answer vs expected
- **Answer Similarity**: Semantic similarity to expected answer
- **Overall Score**: Weighted average of all metrics

## [1.0.0] - 2024-12-19

### Added
- Initial release of RAG Testing Framework
- Core testing infrastructure
- Sample RAG application
- Comprehensive documentation and examples

---

## Version History

### v1.0.0 (2024-12-19)
- **Initial Release**: Complete RAG testing framework with all core features
- **Sample Application**: Full RAG system for testing and demonstration
- **Documentation**: Comprehensive guides, examples, and tutorials
- **Examples**: Interactive notebook and standalone scripts
- **Testing**: Complete test suite and validation

---

## Future Roadmap

### v1.1.0 (Planned)
- Enhanced LLM judge integration
- Additional RAGAS metrics
- Performance optimizations
- Better error handling and recovery

### v1.2.0 (Planned)
- Web dashboard/UI
- Advanced test case generation
- CI/CD integration examples
- More RAG system integrations

### v2.0.0 (Planned)
- Plugin architecture
- Distributed testing
- Advanced analytics
- Enterprise features

---

## Migration Guide

### From Development to Production
1. Install dependencies: `pip install -r requirements.txt`
2. Configure your RAG system URL in TestConfig
3. Set up your test cases
4. Run tests: `python examples/standalone_testing_example.py`
5. Review generated reports

### Upgrading Between Versions
- Check CHANGELOG.md for breaking changes
- Update dependencies as needed
- Review configuration changes
- Test with sample RAG application

---

## Support

For questions, issues, or contributions:
- **GitHub Issues**: Bug reports and feature requests
- **GitHub Discussions**: Questions and community discussion
- **Documentation**: Comprehensive guides in examples/ and sample_rag_app/
