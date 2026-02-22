"""
AI Support Copilot with LangGraph
Uses LangGraph for workflow orchestration and LangSmith for tracing
"""
from typing import Dict, Any, TypedDict, Optional
import os
import time
from dotenv import load_dotenv
import logging

from langchain_openai import AzureChatOpenAI
from langgraph.graph import StateGraph, END
from langsmith import traceable

from .knowledge_base import get_knowledge_base

load_dotenv()
logger = logging.getLogger(__name__)

# Define workflow state
class SupportState(TypedDict):
    """State for the support workflow"""
    query: str
    category: str
    start_time: float
    
    # RAG context
    retrieved_docs: list
    context: str
    
    # Analysis
    severity: str
    needs_escalation: bool
    
    # Final response
    answer: str
    confidence: float
    sources: list
    
    # Metadata
    latency: float


class SupportCopilot:
    """AI Support Copilot using LangGraph"""
    
    CATEGORIES = [
        "refund_request",
        "safety_complaint",
        "driver_behavior",
        "escalation_inquiry",
        "policy_question",
        "general_inquiry"
    ]
    
    def __init__(self):
        """Initialize the support copilot"""
        # Setup Azure OpenAI
        endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
        deployment = os.getenv("AZURE_OPENAI_DEPLOYMENT")
        api_key = os.getenv("AZURE_OPENAI_API_KEY")
        api_version = os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-15-preview")
        
        if not all([endpoint, deployment, api_key]):
            logger.warning("⚠️  Azure OpenAI credentials not configured")
            self.llm = None
        else:
            self.llm = AzureChatOpenAI(
                azure_endpoint=endpoint,
                azure_deployment=deployment,
                api_key=api_key,  # type: ignore
                api_version=api_version,
                temperature=0.3
            )
            logger.info(f"✅ Support Copilot initialized with {deployment}")
        
        self.kb = get_knowledge_base()
        
        # Build workflow graph
        self.workflow = self._build_workflow()
    
    def _build_workflow(self):
        """Build the LangGraph workflow"""
        workflow = StateGraph(SupportState)
        
        # Add nodes
        workflow.add_node("classify", self._classify_issue)
        workflow.add_node("retrieve_context", self._retrieve_rag_context)
        workflow.add_node("check_severity", self._check_severity)
        workflow.add_node("generate_response", self._generate_response)
        
        # Define edges
        workflow.set_entry_point("classify")
        workflow.add_edge("classify", "retrieve_context")
        workflow.add_edge("retrieve_context", "check_severity")
        workflow.add_edge("check_severity", "generate_response")
        workflow.add_edge("generate_response", END)
        
        return workflow.compile()
    
    @traceable(name="classify_issue")
    def _classify_issue(self, state: SupportState) -> SupportState:
        """Step 1: Classify the user query"""
        logger.info(f"🔍 Classifying query: {state['query'][:50]}...")
        
        query = state["query"].lower()
        
        # Simple keyword-based classification
        if any(word in query for word in ["refund", "money", "compensation"]):
            category = "refund_request"
        elif any(word in query for word in ["rash", "speed", "phone", "unsafe"]):
            category = "safety_complaint"
        elif any(word in query for word in ["escalate", "admin", "review"]):
            category = "escalation_inquiry"
        elif any(word in query for word in ["policy", "rule", "how does"]):
            category = "policy_question"
        else:
            category = "general_inquiry"
        
        state["category"] = category
        logger.info(f"✅ Classified as: {category}")
        
        return state
    
    @traceable(name="retrieve_rag_context")
    def _retrieve_rag_context(self, state: SupportState) -> SupportState:
        """Step 2: Retrieve relevant context from knowledge base"""
        logger.info(f"📚 Retrieving context for: {state['category']}")
        
        # Retrieve relevant documents
        docs = self.kb.retrieve(state["query"], top_k=3)
        
        state["retrieved_docs"] = [
            {"content": doc["content"], "source": doc.get("source", "unknown")}
            for doc in docs
        ]
        
        # Build context string
        context = "\n\n".join([
            f"[Source: {doc['source']}]\n{doc['content']}"
            for doc in state["retrieved_docs"]
        ])
        
        state["context"] = context
        logger.info(f"✅ Retrieved {len(docs)} relevant documents")
        
        return state
    
    @traceable(name="check_severity")
    def _check_severity(self, state: SupportState) -> SupportState:
        """Step 3: Check incident severity and escalation needs"""
        logger.info(f"⚖️  Checking severity for category: {state['category']}")
        
        query = state["query"].lower()
        
        # Determine severity
        high_severity_keywords = ["dangerous", "crash", "accident", "injured", "threatened"]
        medium_severity_keywords = ["unsafe", "rash", "speeding", "phone"]
        
        if any(word in query for word in high_severity_keywords):
            severity = "high"
            needs_escalation = True
        elif any(word in query for word in medium_severity_keywords):
            severity = "medium"
            needs_escalation = False
        else:
            severity = "low"
            needs_escalation = False
        
        state["severity"] = severity
        state["needs_escalation"] = needs_escalation
        
        logger.info(f"✅ Severity: {severity}, Escalation needed: {needs_escalation}")
        
        return state
    
    @traceable(name="generate_response")
    def _generate_response(self, state: SupportState) -> SupportState:
        """Step 4: Generate final response using LLM"""
        logger.info("🤖 Generating AI response...")
        
        if not self.llm:
            # Fallback if LLM not configured
            state["answer"] = "I'm currently unable to process your request. Please contact support."
            state["confidence"] = 0.0
            state["sources"] = []
            return state
        
        # Build prompt
        prompt = f"""You are a helpful AI support agent for a ride-sharing safety team.

User Query: {state['query']}
Category: {state['category']}
Severity: {state['severity']}

Relevant Policy Context:
{state['context']}

Based on the policy documents above, provide a helpful, accurate response to the user's query.
Keep it concise and professional. If escalation is needed, mention that.

Response:"""
        
        # Call LLM
        try:
            response = self.llm.invoke(prompt)
            answer = response.content if response.content else ""
            
            state["answer"] = str(answer)
            state["confidence"] = 0.85
            state["sources"] = [doc["source"] for doc in state["retrieved_docs"]]
            
            logger.info(f"✅ Generated response ({len(answer)} chars)")
            
        except Exception as e:
            logger.error(f"❌ LLM error: {e}")
            logger.error(f"❌ Error type: {type(e).__name__}")
            import traceback
            logger.error(f"❌ Traceback: {traceback.format_exc()}")
            state["answer"] = "I apologize, but I encountered an error. Please contact support."
            state["confidence"] = 0.0
            state["sources"] = []
        
        # Calculate latency
        state["latency"] = time.time() - state["start_time"]
        
        return state
    
    @traceable(name="handle_support_query")
    def handle_query(
        self,
        message: str,
        incident_id: Optional[str] = None,
        driver_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Main entry point for handling support queries
        
        Args:
            message: User's question
            incident_id: Optional incident ID (kept for compatibility)
            driver_id: Optional driver ID (kept for compatibility)
            
        Returns:
            Support response with answer, sources, and metadata
        """
        logger.info(f"\n{'='*60}")
        logger.info(f"🎯 New support query: {message[:100]}...")
        logger.info(f"{'='*60}")
        
        # Initialize state
        initial_state = SupportState(
            query=message,
            category="",
            start_time=time.time(),
            retrieved_docs=[],
            context="",
            severity="",
            needs_escalation=False,
            answer="",
            confidence=0.0,
            sources=[],
            latency=0.0
        )
        
        # Run workflow
        final_state = self.workflow.invoke(initial_state)
        
        # Build response (backward compatible format)
        response = {
            "reply": final_state["answer"],
            "category": final_state["category"],
            "escalate": final_state["needs_escalation"],
            "reasoning": f"Severity: {final_state['severity']}, Latency: {final_state['latency']:.3f}s"
        }
        
        logger.info(f"✅ Query handled in {final_state['latency']:.3f}s")
        logger.info(f"{'='*60}\n")
        
        return response


# Global instance
_copilot_instance = None


def get_support_copilot() -> SupportCopilot:
    """Get or create the support copilot singleton"""
    global _copilot_instance
    if _copilot_instance is None:
        _copilot_instance = SupportCopilot()
    return _copilot_instance
