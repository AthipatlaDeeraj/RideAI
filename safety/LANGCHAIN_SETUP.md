# LangChain AI Enhancement - Setup Guide

## 🤖 AI-Powered Incident Analysis

The safety module now includes AI-powered incident summaries using LangChain and OpenAI.

## 📋 Setup Instructions

### Step 1: Install Dependencies

```bash
cd safety
pip install -r requirements.txt
```

This will install:
- `langchain` - AI orchestration framework
- `langchain-openai` - OpenAI integration
- `langchain-core` - Core utilities
- `python-dotenv` - Environment variable management

### Step 2: Configure OpenAI API Key

**Option A: Using OpenAI**

1. Get your API key from https://platform.openai.com/api-keys
2. Create a `.env` file in the `safety/` folder:

```bash
# Copy the example file
copy .env.example .env
```

3. Edit `.env` and add your key:
```
OPENAI_API_KEY=sk-your-actual-api-key-here
```

**Option B: Fallback Mode (No API Key)**

If you don't have an API key, the system will automatically use fallback mode with rule-based summaries. You'll see:
```
⚠️  WARNING: OPENAI_API_KEY not found in environment
   AI summaries will use fallback mode
```

### Step 3: Restart the Server

```bash
python run.py
```

## 🎯 How It Works

### Input Signals
The AI analyzes multiple data sources:
- Customer complaint text
- Speed analysis (spikes, variance, max speed)
- Phone usage detection results
- Driver safety history
- Warning/escalation status

### AI Processing
LangChain chains together:
1. **Prompt Engineering** - Structures the incident data
2. **LLM Analysis** - GPT-3.5-turbo generates insights
3. **Structured Output** - Parses into JSON format

### Output Structure
```json
{
  "ai_summary": {
    "summary": "Customer reported dangerous speeding. Analysis confirms 8 sudden speed changes with peak of 115 km/h. Driver has low safety score of 45/100, indicating high risk.",
    "severity": "high",
    "recommended_action": "IMMEDIATE suspension recommended. Require completion of defensive driving course before reinstatement.",
    "risk_factors": [
      "Excessive sudden speed changes",
      "Speeding above safe limits",
      "Low driver safety score",
      "Pattern of unsafe behavior"
    ]
  }
}
```

## 🧪 Testing AI Summaries

### Test via Swagger UI

1. Open http://localhost:8002/docs
2. Try POST `/safety/rash-report`:
```json
{
  "driver_id": "AI_TEST_001",
  "customer_id": "CUST_999",
  "complaint_text": "Driver was extremely reckless, speeding and weaving through traffic!",
  "ride_id": "RIDE_AI_001"
}
```

3. Check the response - look for the `ai_summary` field!

### Test via Python

```python
import requests

response = requests.post(
    "http://localhost:8002/safety/rash-report",
    json={
        "driver_id": "AI_TEST_001",
        "customer_id": "CUST_001",
        "complaint_text": "Very dangerous driving!"
    }
)

result = response.json()
print("\n🤖 AI Summary:")
print(f"Summary: {result['ai_summary']['summary']}")
print(f"Severity: {result['ai_summary']['severity']}")
print(f"Action: {result['ai_summary']['recommended_action']}")
print(f"Risks: {', '.join(result['ai_summary']['risk_factors'])}")
```

## 🔧 Configuration

### Change AI Model

Edit `app/services/ai_incident_analyzer.py`:

```python
self.llm = ChatOpenAI(
    model="gpt-4",  # Use GPT-4 for better analysis
    temperature=0.3,
    api_key=api_key
)
```

### Adjust Temperature

- `temperature=0.0` - Most deterministic, consistent outputs
- `temperature=0.3` - Balanced (default)
- `temperature=0.7` - More creative variations

### Customize Prompts

The prompt template is in `AIIncidentAnalyzer.__init__()`. You can modify it to:
- Change the tone (formal/casual)
- Add specific safety guidelines
- Include company policies
- Adjust output format

## 💰 Cost Considerations

**OpenAI Pricing (as of 2024):**
- GPT-3.5-turbo: ~$0.001 per incident analysis
- GPT-4: ~$0.03 per incident analysis

**Monthly estimates:**
- 1,000 incidents/month: ~$1-30
- 10,000 incidents/month: ~$10-300

💡 **Tip:** Use GPT-3.5-turbo for cost-effective production deployment.

## 🚨 Fallback Mode

When API key is not configured:
- ✅ System continues to work
- ✅ Rule-based summaries generated
- ✅ All functionality preserved
- ⚠️ Summaries are template-based, not AI-generated

## 🔒 Security Best Practices

1. **Never commit .env file** - Already in .gitignore
2. **Use environment variables** in production
3. **Rotate API keys** regularly
4. **Monitor API usage** in OpenAI dashboard
5. **Set spending limits** in OpenAI account

## 🎓 LangChain Concepts Used

- **ChatPromptTemplate** - Structured prompts with variables
- **ChatOpenAI** - LLM wrapper for OpenAI
- **PydanticOutputParser** - Enforces structured JSON output
- **LCEL (|)** - LangChain Expression Language for chaining
- **Async execution** - Non-blocking AI calls

## 📚 Learn More

- LangChain Docs: https://python.langchain.com/docs/
- OpenAI API: https://platform.openai.com/docs/
- Pydantic: https://docs.pydantic.dev/

## 🐛 Troubleshooting

**Error: "OPENAI_API_KEY not found"**
- Check `.env` file exists in `safety/` folder
- Verify key format starts with `sk-`
- Restart the server after adding key

**Error: "Rate limit exceeded"**
- Check OpenAI dashboard for limits
- Implement request throttling if needed
- Consider upgrading OpenAI tier

**Error: "Invalid API key"**
- Verify key is active in OpenAI dashboard
- Check for extra spaces in .env file
- Generate new key if needed

---

**Ready to test?** Just add your API key and restart the server! 🚀
