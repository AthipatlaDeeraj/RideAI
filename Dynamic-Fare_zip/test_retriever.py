import asyncio
import sys
from pathlib import Path
from dotenv import load_dotenv

# Load environment
load_dotenv(Path('Dynamic-Fare') / '.env')

# Import retriever
sys.path.insert(0, '.')
import importlib
retriever_module = importlib.import_module('Dynamic-Fare.retriever')

async def test():
    try:
        docs = await retriever_module.retrieve_policy_chunks('surge pricing', k=2)
        print(f'✓ Retrieved {len(docs)} policy documents')
        for d in docs:
            print(f'  - {d.metadata.get("source")}')
    except Exception as e:
        print(f'✗ Error: {e}')
        import traceback
        traceback.print_exc()

asyncio.run(test())
