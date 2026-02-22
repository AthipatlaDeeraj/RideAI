"""
LangChain Service using OpenRouter for Friendly Explanations
"""
import os
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from ..config import (
    OPENROUTER_API_KEY, 
    OPENROUTER_MODEL,
    OPENROUTER_BASE_URL,
    LANGCHAIN_TRACING_V2, 
    LANGCHAIN_API_KEY, 
    LANGCHAIN_PROJECT
)

# Set LangSmith environment variables
os.environ["LANGCHAIN_TRACING_V2"] = LANGCHAIN_TRACING_V2
os.environ["LANGCHAIN_API_KEY"] = LANGCHAIN_API_KEY
os.environ["LANGCHAIN_PROJECT"] = LANGCHAIN_PROJECT

class LangChainExplainer:
    """Generate human-friendly explanations using LangChain + OpenRouter"""
    
    def __init__(self):
        """Initialize LangChain chat model"""
        if not OPENROUTER_API_KEY:
            print("⚠️  Warning: OpenRouter API Key not configured. Using mock mode.")
            self.llm = None
        else:
            try:
                self.llm = ChatOpenAI(
                    model=OPENROUTER_MODEL,
                    openai_api_key=OPENROUTER_API_KEY,
                    openai_api_base=OPENROUTER_BASE_URL,
                    temperature=0.7,
                    default_headers={
                        "HTTP-Referer": "https://ride-aggregator.local",
                        "X-Title": "Ride Aggregator Explainer"
                    }
                )
                print(f"✅ LangChain initialized with OpenRouter ({OPENROUTER_MODEL})")
            except Exception as e:
                print(f"⚠️  Failed to initialize LLM: {e}. Using mock mode.")
                self.llm = None
                
        # Prompt template
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a polite assistant for a ride-sharing platform. 
Your job is to explain driving license verification results to drivers.
Keep it encouraging but clear."""),
            ("human", """Generate a message for a driver.
Status: {status}
Reason: {reason}

Message:""")
        ])
        
    async def generate_friendly_message(self, status: str, reason: str) -> str:
        """Generate friendly explanation"""
        if not self.llm:
            return self._mock_message(status, reason)
            
        try:
            chain = self.prompt | self.llm
            response = await chain.ainvoke({
                "status": status, 
                "reason": reason
            })
            return response.content
        except Exception as e:
            print(f"❌ LangChain error: {e}")
            return self._mock_message(status, reason)

    @staticmethod
    def _mock_message(status: str, reason: str) -> str:
        """Fallback mock message"""
        if status == "verified":
            return "✅ Your license is verified! You can now start driving."
        return f"❌ Verification failed: {reason}. Please upload a valid license."
