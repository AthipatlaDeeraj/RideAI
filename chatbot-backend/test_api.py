"""
Test script for chatbot API
Demonstrates how to interact with the chatbot backend
"""
import requests
import json
from typing import Optional

# API base URL
BASE_URL = "http://localhost:8001"


def test_health():
    """Test health check endpoint"""
    print("\n=== Testing Health Check ===")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    return response.status_code == 200


def test_chat(message: str, session_id: Optional[str] = None):
    """Test chat endpoint"""
    print(f"\n=== Testing Chat ===")
    print(f"Message: {message}")
    
    payload = {"message": message}
    if session_id:
        payload["session_id"] = session_id
    
    response = requests.post(
        f"{BASE_URL}/chat",
        json=payload
    )
    
    print(f"Status Code: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"\nReply: {data['reply']}")
        print(f"Session ID: {data['session_id']}")
        return data['session_id']
    else:
        print(f"Error: {response.text}")
        return None


def test_conversation():
    """Test a multi-turn conversation"""
    print("\n=== Testing Multi-turn Conversation ===")
    
    # First message
    session_id = test_chat("How do I create an account?")
    
    if session_id:
        # Follow-up question
        test_chat("What documents do I need if I want to be a driver?", session_id)
        
        # Another follow-up
        test_chat("How long does verification take?", session_id)
        
        # Get conversation history
        print("\n=== Getting Conversation History ===")
        response = requests.get(f"{BASE_URL}/chat/history/{session_id}")
        if response.status_code == 200:
            history = response.json()
            print(f"Total messages: {history['message_count']}")
            print(f"Messages:\n{json.dumps(history['messages'], indent=2)}")
        
        # Clear conversation
        print("\n=== Clearing Conversation ===")
        response = requests.post(f"{BASE_URL}/chat/clear/{session_id}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")


def test_stats():
    """Test stats endpoint"""
    print("\n=== Testing Stats Endpoint ===")
    response = requests.get(f"{BASE_URL}/stats")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")


def run_all_tests():
    """Run all tests"""
    print("=" * 60)
    print("AI CHATBOT BACKEND - TEST SCRIPT")
    print("=" * 60)
    
    try:
        # Test health
        if not test_health():
            print("\n❌ Health check failed. Is the server running?")
            print("Start the server with: python run.py")
            return
        
        # Test single chat
        test_chat("What payment methods do you accept?")
        
        # Test conversation
        test_conversation()
        
        # Test stats
        test_stats()
        
        print("\n" + "=" * 60)
        print("✅ All tests completed!")
        print("=" * 60)
        
    except requests.exceptions.ConnectionError:
        print("\n❌ Cannot connect to the server!")
        print("Make sure the server is running on http://localhost:8001")
        print("Start it with: python run.py")
    except Exception as e:
        print(f"\n❌ Error during testing: {str(e)}")


if __name__ == "__main__":
    # Run individual test or all tests
    import sys
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        if command == "health":
            test_health()
        elif command == "chat":
            message = " ".join(sys.argv[2:]) if len(sys.argv) > 2 else "How do I book a ride?"
            test_chat(message)
        elif command == "stats":
            test_stats()
        else:
            print("Usage: python test_api.py [health|chat|stats]")
            print("Or run without arguments to execute all tests")
    else:
        run_all_tests()
