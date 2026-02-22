# Quick Start Guide - AI Chatbot Backend

## ⚡ 5-Minute Setup

### Step 1: Navigate to Project
```bash
cd chatbot-backend
```

### Step 2: Install Dependencies
```bash
# Windows
setup.bat

# Or manually:
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### Step 3: Configure API Key
```bash
# Copy example environment file
copy .env.example .env

# Edit .env and add your OpenAI API key:
OPENAI_API_KEY=sk-your-actual-key-here
```

### Step 4: Start Server
```bash
# Windows
start.bat

# Or manually:
python run.py
```

### Step 5: Test
Open browser: http://localhost:8001/docs

Or use curl:
```bash
curl -X POST http://localhost:8001/chat \
  -H "Content-Type: application/json" \
  -d "{\"message\": \"How do I create an account?\"}"
```

## 🎯 Quick Test

### Using Python
```python
import requests

response = requests.post(
    "http://localhost:8001/chat",
    json={"message": "How do I book a ride?"}
)
print(response.json()["reply"])
```

### Using Test Script
```bash
python test_api.py
```

### Using PowerShell
```powershell
$body = @{message = "What payment methods do you accept?"} | ConvertTo-Json
Invoke-RestMethod -Uri "http://localhost:8001/chat" -Method Post -Body $body -ContentType "application/json"
```

## 📝 Sample Questions

Try asking:
- "How do I create an account?"
- "What vehicle types are available?"
- "How is the fare calculated?"
- "What is surge pricing?"
- "How do I become a driver?"
- "What is the cancellation policy?"
- "How do you ensure rider safety?"
- "What payment methods do you accept?"

## 🔧 Troubleshooting

### Server won't start
- Check if `.env` file exists
- Verify `OPENAI_API_KEY` is set
- Ensure port 8001 is not in use

### "Module not found" error
- Activate virtual environment: `venv\Scripts\activate`
- Install dependencies: `pip install -r requirements.txt`

### "Failed to initialize RAG system"
- Check if `data/faq.txt` and `data/policies.txt` exist
- Verify OpenAI API key is valid

### LangSmith tracing not working
- LangSmith is optional
- Set `LANGCHAIN_TRACING_V2=false` to disable
- Or get API key from https://smith.langchain.com

## 📚 Next Steps

1. Read the full [README.md](README.md)
2. Explore API docs at http://localhost:8001/docs
3. Check [API_EXAMPLES.md](API_EXAMPLES.md) for more examples
4. Add more knowledge to `data/` folder
5. Customize prompts in `app/llm.py`

## 🚀 Integration

### Connect to Frontend
Your frontend should POST to:
```
POST http://localhost:8001/chat
Content-Type: application/json

{
  "message": "user question here",
  "session_id": "optional-session-id"
}
```

Response format:
```json
{
  "reply": "AI answer here",
  "session_id": "session-id",
  "timestamp": "2026-02-12T10:30:00"
}
```

### CORS
Update `CORS_ORIGINS` in `.env` or `app/config.py` to include your frontend URL.

---

**Need help?** Check the [README.md](README.md) for detailed documentation.
