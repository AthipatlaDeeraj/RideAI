# AI Chatbot Backend with RAG

A production-ready AI chatbot backend with Retrieval-Augmented Generation (RAG) capabilities using FastAPI, LangChain, OpenAI, and FAISS vector database.

## 🚀 Features

- **RAG Pipeline**: Retrieval-Augmented Generation for accurate, context-based responses
- **FAISS Vector Store**: In-memory vector database for fast similarity search
- **LangChain Integration**: Orchestration and prompt management
- **OpenAI LLM**: GPT-3.5-turbo for response generation
- **Conversation Memory**: In-memory chat history per session
- **LangSmith Tracing**: Optional observability and debugging
- **Production Ready**: Async FastAPI, error handling, logging
- **Clean Architecture**: Modular design with separation of concerns

## 📁 Project Structure

```
chatbot-backend/
├── app/
│   ├── __init__.py          # Package initialization
│   ├── main.py              # FastAPI application & endpoints
│   ├── config.py            # Configuration & environment variables
│   ├── llm.py               # LLM initialization & chat logic
│   └── rag.py               # RAG system with FAISS vector store
├── data/
│   ├── faq.txt              # FAQ knowledge base
│   └── policies.txt         # Policies knowledge base
├── requirements.txt         # Python dependencies
├── .env.example             # Environment variables template
├── .env                     # Your environment variables (create this)
├── run.py                   # Server startup script
└── README.md                # This file
```

## 🛠️ Setup Instructions

### Prerequisites

- Python 3.10+
- OpenAI API key
- (Optional) LangSmith API key for tracing

### 1. Install Dependencies

```bash
cd chatbot-backend
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env and add your API keys
```

**Required configuration in `.env`:**
```env
OPENAI_API_KEY=sk-your-openai-api-key-here
```

**Optional LangSmith tracing:**
```env
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=your-langsmith-key-here
```

### 3. Run the Server

```bash
python run.py
```

Or using uvicorn directly:
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
```

The server will start on: **http://localhost:8001**

## 📚 API Endpoints

### Health Check
```bash
GET /
GET /health
```

### Chat
```bash
POST /chat
Content-Type: application/json

{
  "message": "How do I create an account?",
  "session_id": "optional-session-id"
}
```

**Response:**
```json
{
  "reply": "You can create an account by...",
  "session_id": "uuid-session-id",
  "timestamp": "2026-02-12T10:30:00"
}
```

### Get Conversation History
```bash
GET /chat/history/{session_id}
```

### Clear Conversation
```bash
POST /chat/clear/{session_id}
```

### Statistics
```bash
GET /stats
```

## 🧪 Testing the API

### Using cURL

```bash
# Health check
curl http://localhost:8001/health

# Chat request
curl -X POST http://localhost:8001/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "How do I book a ride?"}'
```

### Using Python requests

```python
import requests

response = requests.post(
    "http://localhost:8001/chat",
    json={"message": "What payment methods do you accept?"}
)
print(response.json())
```

### Using the Interactive Docs

Visit **http://localhost:8001/docs** for Swagger UI interactive documentation.

## 🔧 How It Works

### RAG Pipeline Flow

1. **Startup**: 
   - Load FAQ and Policy documents
   - Split into chunks (1000 chars with 200 overlap)
   - Generate embeddings using OpenAI's `text-embedding-ada-002`
   - Build FAISS vector index

2. **Chat Request**:
   - Receive user message
   - Search FAISS for top 3 relevant documents
   - Retrieve conversation history for session
   - Build prompt with context + history + question
   - Generate response using GPT-3.5-turbo
   - Save message to session history
   - Return response

3. **Memory Management**:
   - In-memory conversation history per session
   - Maximum 10 messages per session kept in context
   - Automatic cleanup of old sessions (max 100 active)

## 🎯 Key Components

### `config.py`
- Environment variable management
- Application settings
- Pydantic settings validation

### `llm.py`
- ChatOpenAI initialization
- Prompt template management
- Response generation with history

### `rag.py`
- Document loading and chunking
- FAISS vector store initialization
- Context retrieval with similarity search

### `main.py`
- FastAPI application
- API endpoints
- Request/response models
- Conversation history management
- Error handling

## 📊 Configuration Options

| Variable | Default | Description |
|----------|---------|-------------|
| `OPENAI_API_KEY` | - | OpenAI API key (required) |
| `OPENAI_MODEL` | gpt-3.5-turbo | Chat model to use |
| `OPENAI_TEMPERATURE` | 0.7 | Response creativity (0-1) |
| `OPENAI_MAX_TOKENS` | 500 | Max response length |
| `EMBEDDING_MODEL` | text-embedding-ada-002 | Embedding model |
| `EMBEDDING_CHUNK_SIZE` | 1000 | Document chunk size |
| `TOP_K_DOCUMENTS` | 3 | Documents to retrieve |
| `MAX_CONVERSATION_HISTORY` | 10 | Messages kept in context |

## 🔍 LangSmith Tracing

Enable observability and debugging:

1. Sign up at [smith.langchain.com](https://smith.langchain.com)
2. Get your API key
3. Set in `.env`:
```env
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=your-key-here
LANGCHAIN_PROJECT=chatbot-rag
```

View traces, prompts, and responses in the LangSmith dashboard.

## 📝 Adding More Knowledge

To add more documents to the knowledge base:

1. Add `.txt` files to the `data/` directory
2. Update `config.py` to include new files
3. Modify `rag.py` `load_documents()` method to load them
4. Restart the server

## 🚀 Production Deployment

### Environment Variables
- Set `DEBUG=false` in production
- Use strong API keys
- Configure CORS origins appropriately

### Performance
- Consider using Redis for conversation history
- Use persistent FAISS index (save/load)
- Implement rate limiting
- Add authentication/authorization

### Monitoring
- Enable LangSmith tracing
- Add application monitoring (Datadog, New Relic)
- Set up logging aggregation

## 📄 License

MIT License

## 🤝 Contributing

Contributions welcome! Please open an issue or submit a pull request.

## 📧 Support

For issues and questions, please contact: support@example.com

---

Built with ❤️ using FastAPI, LangChain, and OpenAI
