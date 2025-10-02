#!/usr/bin/env python3
"""
Quick demo script for multi-turn conversation functionality
"""

import requests
import json
import time

def demo_conversation():
    """Demonstrate multi-turn conversation capabilities"""
    print("🎭 Multi-Turn Conversation Demo")
    print("=" * 50)
    print("Make sure the RAG app is running:")
    print("python minimal_app_with_conversation.py")
    print()
    
    base_url = "http://localhost:8000"
    
    # Check if app is running
    try:
        response = requests.get(f"{base_url}/status", timeout=5)
        if response.status_code != 200:
            print("❌ App is not running. Please start it first.")
            return
        print("✅ App is running!")
    except:
        print("❌ Cannot connect to app. Please start it first.")
        return
    
    print("\n🗣️ Starting a conversation...")
    
    # Start conversation
    conversation_data = {
        "question": "What is artificial intelligence?",
        "include_history": True
    }
    
    try:
        response = requests.post(f"{base_url}/conversation", json=conversation_data)
        result = response.json()
        session_id = result["session_id"]
        
        print(f"👤 User: {conversation_data['question']}")
        print(f"🤖 Assistant: {result['answer']}")
        print(f"📝 Session ID: {session_id[:8]}...")
        
        # Continue conversation
        print(f"\n🔄 Continuing conversation...")
        
        follow_up_data = {
            "question": "Can you tell me more about machine learning?",
            "session_id": session_id,
            "include_history": True
        }
        
        response = requests.post(f"{base_url}/conversation", json=follow_up_data)
        result = response.json()
        
        print(f"👤 User: {follow_up_data['question']}")
        print(f"🤖 Assistant: {result['answer']}")
        print(f"📊 Conversation length: {len(result['conversation_history'])} messages")
        
        # Reference previous conversation
        print(f"\n🔗 Referencing previous conversation...")
        
        reference_data = {
            "question": "How does machine learning relate to what you told me earlier about AI?",
            "session_id": session_id,
            "include_history": True
        }
        
        response = requests.post(f"{base_url}/conversation", json=reference_data)
        result = response.json()
        
        print(f"👤 User: {reference_data['question']}")
        print(f"🤖 Assistant: {result['answer']}")
        print(f"📊 Total conversation: {len(result['conversation_history'])} messages")
        
        # Show conversation history
        print(f"\n📚 Full Conversation History:")
        for i, msg in enumerate(result['conversation_history'], 1):
            role = "👤 User" if msg['role'] == 'user' else "🤖 Assistant"
            print(f"  {i}. {role}: {msg['content'][:100]}{'...' if len(msg['content']) > 100 else ''}")
        
        print(f"\n✅ Conversation demo completed successfully!")
        print(f"🎯 Key Features Demonstrated:")
        print(f"   - Session management with unique IDs")
        print(f"   - Conversation history tracking")
        print(f"   - Context-aware responses")
        print(f"   - Reference to previous exchanges")
        
    except Exception as e:
        print(f"❌ Error during demo: {e}")

if __name__ == "__main__":
    demo_conversation()
