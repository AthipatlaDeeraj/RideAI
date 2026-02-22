"""
Check available Azure OpenAI models and test embedding deployment
"""
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
api_key = os.getenv("AZURE_OPENAI_API_KEY")

if not endpoint or not api_key:
    print("❌ Azure OpenAI credentials not found in .env")
    exit(1)

client = OpenAI(
    base_url=endpoint,
    api_key=api_key
)

print("🔍 Testing Azure OpenAI Connection...")
print(f"Endpoint: {endpoint}\n")

# Test embedding models
embedding_models = [
    "text-embedding-ada-002",
    "text-embedding-3-small", 
    "text-embedding-3-large",
    "text-embedding-ada-001"
]

print("📊 Testing Embedding Models:")
print("-" * 60)

working_model = None
for model in embedding_models:
    try:
        response = client.embeddings.create(
            model=model,
            input="test"
        )
        print(f"✅ {model:30} - AVAILABLE (dim: {len(response.data[0].embedding)})")
        if not working_model:
            working_model = model
    except Exception as e:
        error_msg = str(e)
        if "unknown_model" in error_msg or "unavailable_model" in error_msg:
            print(f"❌ {model:30} - NOT DEPLOYED")
        else:
            print(f"⚠️  {model:30} - ERROR: {error_msg[:50]}")

print("\n" + "=" * 60)

if working_model:
    print(f"✅ Found working embedding model: {working_model}")
    print(f"\nUpdate your knowledge_base.py:")
    print(f'   self.embedding_model = "{working_model}"')
else:
    print("❌ No embedding models found!")
    print("\n📝 SOLUTION: Deploy an embedding model in Azure OpenAI")
    print("\nSteps:")
    print("1. Go to Azure Portal: https://portal.azure.com")
    print("2. Navigate to your Azure OpenAI resource")
    print("3. Go to 'Model deployments' or 'Deployments'")
    print("4. Click 'Create new deployment'")
    print("5. Select one of these embedding models:")
    print("   - text-embedding-ada-002 (recommended, 1536 dims)")
    print("   - text-embedding-3-small (newer, efficient)")
    print("   - text-embedding-3-large (best quality)")
    print("6. Deploy it with a name like 'text-embedding-ada-002'")
    print("7. Re-run this script to verify")

print("\n" + "=" * 60)
