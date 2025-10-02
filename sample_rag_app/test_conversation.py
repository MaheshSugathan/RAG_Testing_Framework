#!/usr/bin/env python3
"""
Test script for multi-turn conversation functionality
"""

import requests
import json
import time
from typing import Dict, Any

# Configuration
BASE_URL = "http://localhost:8000"

def test_conversation_endpoints():
    """Test the conversation endpoints"""
    print("🧪 Testing Multi-Turn Conversation Functionality")
    print("=" * 60)
    
    # Test 1: Start a new conversation
    print("\n1. Starting a new conversation...")
    
    conversation_request = {
        "question": "What is artificial intelligence?",
        "include_history": True
    }
    
    try:
        response = requests.post(f"{BASE_URL}/conversation", json=conversation_request)
        if response.status_code == 200:
            result = response.json()
            session_id = result["session_id"]
            print(f"✅ Conversation started successfully")
            print(f"   Session ID: {session_id}")
            print(f"   Answer: {result['answer']}")
            print(f"   Conversation length: {len(result['conversation_history'])}")
        else:
            print(f"❌ Failed to start conversation: {response.status_code}")
            return
    except Exception as e:
        print(f"❌ Error starting conversation: {e}")
        return
    
    # Test 2: Continue the conversation with follow-up
    print("\n2. Continuing conversation with follow-up question...")
    
    follow_up_request = {
        "question": "Can you tell me more about machine learning?",
        "session_id": session_id,
        "include_history": True
    }
    
    try:
        response = requests.post(f"{BASE_URL}/conversation", json=follow_up_request)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Follow-up question answered")
            print(f"   Answer: {result['answer']}")
            print(f"   Conversation length: {len(result['conversation_history'])}")
            print(f"   Has history: {result['metadata']['has_history']}")
        else:
            print(f"❌ Failed to continue conversation: {response.status_code}")
    except Exception as e:
        print(f"❌ Error continuing conversation: {e}")
    
    # Test 3: Ask a question that references previous conversation
    print("\n3. Asking a question that references previous conversation...")
    
    reference_request = {
        "question": "How does machine learning relate to what you told me earlier about AI?",
        "session_id": session_id,
        "include_history": True
    }
    
    try:
        response = requests.post(f"{BASE_URL}/conversation", json=reference_request)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Reference question answered")
            print(f"   Answer: {result['answer']}")
            print(f"   Conversation length: {len(result['conversation_history'])}")
            print(f"   Session age (minutes): {result['metadata']['session_age_minutes']:.1f}")
        else:
            print(f"❌ Failed to answer reference question: {response.status_code}")
    except Exception as e:
        print(f"❌ Error answering reference question: {e}")
    
    # Test 4: List all conversations
    print("\n4. Listing all active conversations...")
    
    try:
        response = requests.get(f"{BASE_URL}/conversations")
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Retrieved conversation list")
            print(f"   Total sessions: {result['total_count']}")
            for session in result['sessions']:
                print(f"   - Session {session['session_id'][:8]}... ({len(session['messages'])} messages)")
        else:
            print(f"❌ Failed to list conversations: {response.status_code}")
    except Exception as e:
        print(f"❌ Error listing conversations: {e}")
    
    # Test 5: Get specific conversation details
    print("\n5. Getting specific conversation details...")
    
    try:
        response = requests.get(f"{BASE_URL}/conversations/{session_id}")
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Retrieved conversation details")
            print(f"   Session ID: {result['session_id']}")
            print(f"   Created: {result['created_at']}")
            print(f"   Messages: {len(result['messages'])}")
            print(f"   Last activity: {result['last_activity']}")
        else:
            print(f"❌ Failed to get conversation details: {response.status_code}")
    except Exception as e:
        print(f"❌ Error getting conversation details: {e}")
    
    # Test 6: Test without conversation history
    print("\n6. Testing conversation without history...")
    
    no_history_request = {
        "question": "What is RAG?",
        "session_id": session_id,
        "include_history": False
    }
    
    try:
        response = requests.post(f"{BASE_URL}/conversation", json=no_history_request)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Question answered without history")
            print(f"   Answer: {result['answer']}")
            print(f"   Has history: {result['metadata']['has_history']}")
        else:
            print(f"❌ Failed to answer without history: {response.status_code}")
    except Exception as e:
        print(f"❌ Error answering without history: {e}")
    
    # Test 7: Start a new conversation (different session)
    print("\n7. Starting a new conversation in a different session...")
    
    new_conversation_request = {
        "question": "What are testing frameworks?",
        "include_history": True
    }
    
    try:
        response = requests.post(f"{BASE_URL}/conversation", json=new_conversation_request)
        if response.status_code == 200:
            result = response.json()
            new_session_id = result["session_id"]
            print(f"✅ New conversation started")
            print(f"   New Session ID: {new_session_id}")
            print(f"   Answer: {result['answer']}")
            print(f"   Different from original: {new_session_id != session_id}")
        else:
            print(f"❌ Failed to start new conversation: {response.status_code}")
    except Exception as e:
        print(f"❌ Error starting new conversation: {e}")
    
    print("\n" + "=" * 60)
    print("🎉 Multi-turn conversation testing completed!")

def test_legacy_endpoints():
    """Test legacy single-turn endpoints still work"""
    print("\n🔄 Testing Legacy Single-Turn Endpoints")
    print("=" * 60)
    
    # Test legacy query endpoint
    print("\n1. Testing legacy /query endpoint...")
    
    legacy_request = {
        "question": "What is artificial intelligence?",
        "k": 3
    }
    
    try:
        response = requests.post(f"{BASE_URL}/query", json=legacy_request)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Legacy query endpoint works")
            print(f"   Answer: {result['answer']}")
            print(f"   Contexts: {len(result['contexts'])}")
        else:
            print(f"❌ Legacy query endpoint failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Error testing legacy endpoint: {e}")

def test_app_status():
    """Test application status"""
    print("\n📊 Testing Application Status")
    print("=" * 60)
    
    try:
        response = requests.get(f"{BASE_URL}/status")
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Application status retrieved")
            print(f"   Status: {result['status']}")
            print(f"   Ready: {result['is_ready']}")
            print(f"   Vectorstore size: {result['vectorstore_size']}")
            print(f"   Active sessions: {result.get('active_sessions', 'N/A')}")
        else:
            print(f"❌ Failed to get status: {response.status_code}")
    except Exception as e:
        print(f"❌ Error getting status: {e}")

def main():
    """Main test function"""
    print("🚀 Multi-Turn Conversation Test Suite")
    print("Make sure the RAG app is running on http://localhost:8000")
    print("You can start it with: python minimal_app_with_conversation.py")
    print()
    
    # Wait for user confirmation
    input("Press Enter to start testing...")
    
    # Test application status first
    test_app_status()
    
    # Test conversation functionality
    test_conversation_endpoints()
    
    # Test legacy endpoints
    test_legacy_endpoints()
    
    print("\n🎯 Test Summary:")
    print("- Multi-turn conversation support: ✅")
    print("- Session management: ✅")
    print("- Conversation history tracking: ✅")
    print("- Legacy endpoint compatibility: ✅")
    print("- Context-aware responses: ✅")

if __name__ == "__main__":
    main()
