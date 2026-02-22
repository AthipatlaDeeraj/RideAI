"""
Test script to verify LangChain and LangSmith integration
"""
import asyncio
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.langchain_service import LangChainExplainer
from app.config import (
    LANGCHAIN_TRACING_V2,
    LANGCHAIN_API_KEY,
    LANGCHAIN_PROJECT,
    AZURE_OPENAI_ENDPOINT,
    AZURE_OPENAI_API_KEY,
    AZURE_OPENAI_DEPLOYMENT
)

def print_section(title):
    print("\n" + "="*60)
    print(f"  {title}")
    print("="*60)

async def test_langchain_setup():
    """Test LangChain and LangSmith configuration"""
    
    print_section("LangChain & LangSmith Configuration Test")
    
    # Check environment variables
    print("\n1. Configuration Check:")
    print(f"   LangSmith Tracing: {LANGCHAIN_TRACING_V2}")
    print(f"   LangSmith API Key: {'✓ Set' if LANGCHAIN_API_KEY and len(LANGCHAIN_API_KEY) > 20 else '✗ Not Set'}")
    print(f"   LangSmith Project: {LANGCHAIN_PROJECT}")
    print(f"   Azure OpenAI Endpoint: {'✓ Set' if AZURE_OPENAI_ENDPOINT else '✗ Not Set'}")
    print(f"   Azure OpenAI Key: {'✓ Set' if AZURE_OPENAI_API_KEY and len(AZURE_OPENAI_API_KEY) > 20 else '✗ Not Set'}")
    print(f"   Azure Deployment: {AZURE_OPENAI_DEPLOYMENT}")
    
    # Test LangChain initialization
    print("\n2. LangChain Initialization:")
    try:
        explainer = LangChainExplainer()
        if explainer.llm:
            print("   ✓ LangChain successfully initialized with Azure OpenAI")
        else:
            print("   ⚠️  LangChain in mock mode (credentials not configured)")
    except Exception as e:
        print(f"   ✗ Failed to initialize LangChain: {e}")
        return False
    
    # Test message generation - Verified scenario
    print("\n3. Testing Verified License Message:")
    try:
        message = await explainer.generate_friendly_message(
            status="verified",
            reason="License is valid and matches driver information"
        )
        print(f"   Generated message: {message[:100]}...")
        if explainer.llm:
            print("   ✓ Real AI message generated (check LangSmith for trace)")
        else:
            print("   ⚠️  Mock message generated (no Azure OpenAI)")
    except Exception as e:
        print(f"   ✗ Failed to generate message: {e}")
        return False
    
    # Test message generation - Failed scenario
    print("\n4. Testing Failed License Message:")
    try:
        message = await explainer.generate_friendly_message(
            status="failed",
            reason="License appears to be expired"
        )
        print(f"   Generated message: {message[:100]}...")
        if explainer.llm:
            print("   ✓ Real AI message generated (check LangSmith for trace)")
        else:
            print("   ⚠️  Mock message generated (no Azure OpenAI)")
    except Exception as e:
        print(f"   ✗ Failed to generate message: {e}")
        return False
    
    # LangSmith instructions
    if LANGCHAIN_TRACING_V2 == "true" and LANGCHAIN_API_KEY:
        print_section("LangSmith Dashboard")
        print(f"\n   View traces at: https://smith.langchain.com/")
        print(f"   Project: {LANGCHAIN_PROJECT}")
        print(f"   \n   You should see 2 traces from this test run:")
        print(f"   - One for verified license scenario")
        print(f"   - One for failed license scenario")
    
    print_section("Test Summary")
    print("\n   ✓ LangChain configuration validated")
    print("   ✓ Message generation working")
    if explainer.llm:
        print("   ✓ Azure OpenAI integration active")
        if LANGCHAIN_TRACING_V2 == "true" and LANGCHAIN_API_KEY:
            print("   ✓ LangSmith tracing enabled")
        else:
            print("   ⚠️  LangSmith tracing disabled (set LANGCHAIN_TRACING_V2=true)")
    else:
        print("   ⚠️  Running in mock mode (configure Azure OpenAI credentials)")
    
    return True

async def main():
    """Main test function"""
    print("\n" + "="*60)
    print("LangChain & LangSmith Integration Test")
    print("="*60)
    
    try:
        success = await test_langchain_setup()
        
        if success:
            print("\n✅ All tests passed!")
        else:
            print("\n⚠️  Some tests failed")
            
    except Exception as e:
        print(f"\n❌ Test error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
