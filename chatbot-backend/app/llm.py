"""
LLM module for chatbot backend
Handles chat model initialization and conversation management
"""
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from typing import List, Dict, Any, Optional
import logging
from app.config import settings

logger = logging.getLogger(__name__)


class ChatLLM:
    """Manages the chat language model and conversation"""
    
    def __init__(self):
        """Initialize the chat model"""
        # Set Google API key as environment variable for langchain-google-genai
        import os
        if settings.GOOGLE_API_KEY:
            os.environ["GOOGLE_API_KEY"] = settings.GOOGLE_API_KEY
        
        self.llm = ChatGoogleGenerativeAI(
            model=settings.GEMINI_MODEL,
            temperature=settings.MODEL_TEMPERATURE,
            max_output_tokens=settings.MODEL_MAX_TOKENS,
        )
        
        # System prompt for the chatbot
        self.system_prompt = """You are a helpful and friendly customer support assistant for a Ride Aggregator platform (like Uber). 
Your role is to help customers and drivers with their questions about the service using the provided context.

Guidelines:
- Always be polite, professional, and empathetic
- Use the provided context to answer questions accurately
- If you don't know something, admit it and suggest contacting support
- Keep responses concise but complete
- For safety or emergency issues, emphasize using the in-app SOS or calling emergency services
- Never make up information that's not in the context

Context from knowledge base:
{context}

Based on the above context and conversation history, please answer the user's question."""

        # Create the prompt template
        self.prompt_template = ChatPromptTemplate.from_messages([
            SystemMessage(content=self.system_prompt),
            MessagesPlaceholder(variable_name="chat_history"),
            ("human", "{question}"),
        ])
        
        logger.info(f"ChatLLM initialized with Gemini model: {settings.GEMINI_MODEL}")
    
    async def generate_response(
        self,
        question: str,
        context: str,
        chat_history: Optional[List[Dict[str, str]]] = None
    ) -> str:
        """
        Generate a response using the LLM with context and history
        
        Args:
            question: User's question
            context: Retrieved context from vector store
            chat_history: Previous conversation messages
            
        Returns:
            str: Generated response
        """
        try:
            # Convert chat history to LangChain message format
            history_messages = []
            if chat_history:
                for msg in chat_history[-settings.MAX_CONVERSATION_HISTORY:]:
                    if msg.get("role") == "user":
                        history_messages.append(HumanMessage(content=msg["content"]))
                    elif msg.get("role") == "assistant":
                        history_messages.append(AIMessage(content=msg["content"]))
            
            # Format the prompt
            formatted_prompt = self.prompt_template.format_messages(
                context=context,
                chat_history=history_messages,
                question=question
            )
            
            # Generate response
            response = await self.llm.ainvoke(formatted_prompt)
            
            # Extract text content from response
            if hasattr(response, 'content'):
                content = response.content
                # Handle structured content (list of dicts with 'text' keys)
                if isinstance(content, list):
                    text_parts = []
                    for item in content:
                        if isinstance(item, dict) and 'text' in item:
                            text_parts.append(item['text'])
                        elif isinstance(item, str):
                            text_parts.append(item)
                    reply_text = ''.join(text_parts)
                else:
                    reply_text = str(content)
            else:
                reply_text = str(response)
            
            logger.info(f"Generated response for question: {question[:50]}...")
            return reply_text
            
        except Exception as e:
            logger.error(f"Error generating response: {str(e)}")
            raise
    
    def get_model_info(self) -> Dict[str, Any]:
        """
        Get information about the current model configuration
        
        Returns:
            dict: Model configuration details
        """
        return {
            "model": settings.GEMINI_MODEL,
            "temperature": settings.MODEL_TEMPERATURE,
            "max_tokens": settings.MODEL_MAX_TOKENS,
        }


# Global instance
_chat_llm_instance = None


def get_chat_llm() -> ChatLLM:
    """
    Get or create the global ChatLLM instance
    
    Returns:
        ChatLLM: Singleton instance
    """
    global _chat_llm_instance
    if _chat_llm_instance is None:
        _chat_llm_instance = ChatLLM()
    return _chat_llm_instance
