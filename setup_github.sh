#!/bin/bash

# GitHub Repository Setup Script for RAG Testing Framework
# This script helps set up the repository for GitHub

echo "🚀 Setting up RAG Testing Framework for GitHub..."

# Check if we're in a git repository
if [ ! -d ".git" ]; then
    echo "❌ Not in a git repository. Please run 'git init' first."
    exit 1
fi

# Set up git configuration if not already set
echo "📝 Checking git configuration..."
if [ -z "$(git config --global user.name)" ]; then
    echo "Please set your git username:"
    read -p "Username: " username
    git config --global user.name "$username"
fi

if [ -z "$(git config --global user.email)" ]; then
    echo "Please set your git email:"
    read -p "Email: " email
    git config --global user.email "$email"
fi

echo "✅ Git configuration complete"

# Create a .gitkeep file for reports directory if it doesn't exist
if [ ! -f "reports/.gitkeep" ]; then
    touch reports/.gitkeep
    echo "📁 Created reports/.gitkeep"
fi

# Create a .gitkeep file for test_data directory if it doesn't exist
if [ ! -f "test_data/.gitkeep" ]; then
    touch test_data/.gitkeep
    echo "📁 Created test_data/.gitkeep"
fi

# Create a .gitkeep file for logs directory if it doesn't exist
if [ ! -f "logs/.gitkeep" ]; then
    touch logs/.gitkeep
    echo "📁 Created logs/.gitkeep"
fi

echo ""
echo "🎉 Repository setup complete!"
echo ""
echo "Next steps:"
echo "1. Create a new repository on GitHub"
echo "2. Add the remote origin:"
echo "   git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git"
echo "3. Push to GitHub:"
echo "   git push -u origin main"
echo ""
echo "Or use GitHub CLI if installed:"
echo "   gh repo create YOUR_REPO_NAME --public --source=. --remote=origin --push"
echo ""
echo "📚 Repository includes:"
echo "   - Complete RAG testing framework"
echo "   - Multi-turn conversation support"
echo "   - Enhanced reporting with LangSmith-style metrics"
echo "   - Sample RAG application"
echo "   - Comprehensive documentation"
echo "   - Jupyter notebook examples"
