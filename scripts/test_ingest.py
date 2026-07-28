import asyncio, sys
sys.path.insert(0, ".")
from app.rag.ingest import ingest_document

async def main():
    chunks = await ingest_document("docs/test_knowledge.txt", "产品FAQ")
    print(f"分块数: {len(chunks)}")
    for c in chunks[:3]:
        print(f"  [{c['chunk_index']}] {c['content'][:60]}...")

asyncio.run(main())