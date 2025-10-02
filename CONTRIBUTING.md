# Contributing to RAG Testing Framework

Thank you for your interest in contributing to the RAG Testing Framework! This document provides guidelines and information for contributors.

## 🚀 Getting Started

### Prerequisites
- Python 3.8 or higher
- Git
- Basic understanding of RAG systems and testing frameworks

### Setup Development Environment

1. **Fork and Clone**
   ```bash
   git clone https://github.com/your-username/rag_testing_framework.git
   cd rag_testing_framework
   ```

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   pip install -r sample_rag_app/requirements.txt
   ```

3. **Verify Setup**
   ```bash
   cd sample_rag_app
   python test_app.py
   ```

## 📝 How to Contribute

### 1. **Report Issues**
- Use GitHub Issues to report bugs or request features
- Include detailed descriptions, steps to reproduce, and expected behavior
- Use appropriate labels

### 2. **Submit Pull Requests**
- Fork the repository
- Create a feature branch: `git checkout -b feature/amazing-feature`
- Make your changes
- Add tests for new functionality
- Update documentation
- Submit a pull request

### 3. **Code Style Guidelines**
- Follow PEP 8 style guidelines
- Use type hints for function parameters and return values
- Add docstrings for all public functions and classes
- Keep functions focused and small
- Use meaningful variable and function names

### 4. **Testing Requirements**
- Add unit tests for new functionality
- Ensure existing tests continue to pass
- Test with the sample RAG application
- Update test cases if needed

## 🏗️ Project Structure

```
rag_testing_framework/
├── agents/           # Core testing agents
├── config/           # Configuration management
├── integrations/     # RAG system integrations
├── test_cases/       # Test case management
├── utils/            # Utility functions
├── examples/         # Usage examples
└── sample_rag_app/   # Sample RAG application
```

## 🎯 Areas for Contribution

### **High Priority**
- **Additional RAGAS Metrics**: Implement more evaluation metrics
- **LLM Judge Integration**: Improve LLM-based evaluation
- **Performance Optimization**: Optimize test execution speed
- **Better Error Handling**: Improve error messages and recovery

### **Medium Priority**
- **More RAG System Integrations**: Support for different RAG frameworks
- **Advanced Test Case Generation**: AI-powered test case generation
- **Dashboard/UI**: Web interface for test management
- **CI/CD Integration**: GitHub Actions workflows

### **Low Priority**
- **Documentation**: Improve guides and tutorials
- **Examples**: More usage examples and demos
- **Testing**: Additional test coverage
- **Performance Monitoring**: Metrics collection and analysis

## 🔧 Development Workflow

### **Making Changes**

1. **Create a Branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make Changes**
   - Write code following the style guidelines
   - Add tests for new functionality
   - Update documentation

3. **Test Your Changes**
   ```bash
   # Test the framework
   cd examples
   python standalone_testing_example.py
   
   # Test the sample app
   cd ../sample_rag_app
   python test_app.py
   ```

4. **Commit Changes**
   ```bash
   git add .
   git commit -m "feat: add amazing feature"
   ```

5. **Push and Create PR**
   ```bash
   git push origin feature/your-feature-name
   ```

### **Commit Message Format**
Use conventional commit messages:
- `feat:` for new features
- `fix:` for bug fixes
- `docs:` for documentation changes
- `test:` for test additions/changes
- `refactor:` for code refactoring
- `style:` for formatting changes

## 📋 Code Review Process

### **For Contributors**
- Ensure your code follows the style guidelines
- Add appropriate tests
- Update documentation
- Respond to review feedback promptly

### **For Reviewers**
- Review code for correctness and style
- Check test coverage
- Verify documentation updates
- Provide constructive feedback

## 🧪 Testing Guidelines

### **Unit Tests**
- Test individual functions and methods
- Mock external dependencies
- Aim for high code coverage
- Use descriptive test names

### **Integration Tests**
- Test component interactions
- Use the sample RAG application
- Test with real data when possible

### **Example Test Structure**
```python
def test_evaluate_response():
    """Test response evaluation logic"""
    # Arrange
    question = "What is AI?"
    expected_answer = "AI is artificial intelligence"
    rag_response = {"answer": "AI is artificial intelligence", "contexts": []}
    
    # Act
    metrics = evaluator.evaluate_response(question, expected_answer, rag_response)
    
    # Assert
    assert metrics["answer_correctness"] > 0.7
    assert "overall_score" in metrics
```

## 📚 Documentation Standards

### **Code Documentation**
- Use docstrings for all public functions and classes
- Include parameter descriptions and return types
- Provide usage examples for complex functions

### **README Updates**
- Update the main README for significant changes
- Keep the quick start section current
- Add new examples to the examples directory

### **Example Documentation**
```python
def evaluate_response(self, question: str, expected_answer: str, rag_response: Dict[str, Any]) -> Dict[str, float]:
    """
    Evaluate RAG response using simple heuristics.
    
    Args:
        question: The question asked to the RAG system
        expected_answer: The expected answer for comparison
        rag_response: The response from the RAG system
        
    Returns:
        Dictionary containing evaluation metrics
        
    Example:
        >>> metrics = evaluator.evaluate_response(
        ...     "What is AI?",
        ...     "AI is artificial intelligence",
        ...     {"answer": "AI is artificial intelligence", "contexts": []}
        ... )
        >>> metrics["answer_correctness"] > 0.7
        True
    """
```

## 🐛 Bug Reports

### **Bug Report Template**
```markdown
**Bug Description**
A clear description of the bug.

**Steps to Reproduce**
1. Go to '...'
2. Click on '....'
3. Scroll down to '....'
4. See error

**Expected Behavior**
What you expected to happen.

**Actual Behavior**
What actually happened.

**Environment**
- Python version:
- Framework version:
- Operating system:

**Additional Context**
Any other context about the problem.
```

## 💡 Feature Requests

### **Feature Request Template**
```markdown
**Feature Description**
A clear description of the feature you'd like to see.

**Use Case**
Describe the problem this feature would solve.

**Proposed Solution**
Describe your proposed solution.

**Alternatives**
Describe any alternative solutions you've considered.

**Additional Context**
Any other context or screenshots about the feature request.
```

## 🏆 Recognition

Contributors will be recognized in:
- CONTRIBUTORS.md file
- Release notes for significant contributions
- GitHub contributor statistics

## 📞 Getting Help

- **GitHub Issues**: For bug reports and feature requests
- **GitHub Discussions**: For questions and general discussion
- **Documentation**: Check the examples and README files

## 📄 License

By contributing to this project, you agree that your contributions will be licensed under the MIT License.

---

Thank you for contributing to the RAG Testing Framework! 🚀
