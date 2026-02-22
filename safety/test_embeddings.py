"""
Quick test to verify embeddings work
"""
from dotenv import load_dotenv
import os
from openai import OpenAI

load_dotenv()

print("Testing Embeddings...")
print("-" * 60)

endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
api_key = os.getenv("AZURE_OPENAI_API_KEY")
embedding_model = os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT", "text-embedding-ada-002")

print(f"\n🔧 Configuration:")
print(f"  Endpoint: {endpoint}")
print(f"  Embedding Model: {embedding_model}")
print(f"  API Key: {api_key[:10]}..." if api_key else "  API Key: Not set")

if not endpoint or not api_key:
    print("\n❌ Missing configuration!")
    exit(1)

client = OpenAI(
    base_url=endpoint,
    api_key=api_key
)

test_text = "How do I get a refund for rash driving?"

print(f"\n🔍 Creating embedding for: '{test_text}'")

try:
    response = client.embeddings.create(
        model=embedding_model,
        input=test_text
    )
    
    embedding = response.data[0].embedding
    print(f"\n✅ SUCCESS!")
    print(f"  Embedding dimensions: {len(embedding)}")
    print(f"  First 5 values: {embedding[:5]}")
    print(f"\n🎉 Embeddings are working correctly!")
    
except Exception as e:
    print(f"\n❌ FAILED: {e}")

