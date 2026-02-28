"""
Load healthcare documents into ChromaDB vector store.
Run this ONCE after creating documents.
"""
import os
import sys

# Add parent directory to path so we can import app modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.document_loader import DocumentLoader
from app.services.vector_store import VectorStoreService


def main():
    print("=" * 55)
    print("Loading documents into ChromaDB vector store")
    print("=" * 55)

    # Step 1: Load and chunk documents
    loader = DocumentLoader(chunk_size=800, chunk_overlap=200)
    docs_dir = os.path.join(os.path.dirname(__file__), "..", "data", "documents")
    chunks = loader.load_documents(docs_dir)

    if not chunks:
        print("No documents found! Run create_prior_auth_docs.py first.")
        return

    # Step 2: Store in ChromaDB
    print("\nStoring chunks in ChromaDB (this calls OpenAI for embeddings)...")
    vector_store = VectorStoreService(host="chromadb", port=8000)
    count = vector_store.add_documents(chunks)
    print(f"Stored {count} chunks in ChromaDB")

    # Step 3: Test a search
    print("\n--- Quick Test Search ---")
    test_query = "Does MRI need prior authorization?"
    results = vector_store.search(test_query, k=2)
    print(f"Query: '{test_query}'")
    for i, doc in enumerate(results):
        print(f"\nResult {i+1} (from {doc.metadata['source']}):")
        print(f"  {doc.page_content[:150]}...")

    # Stats
    stats = vector_store.get_collection_stats()
    print(f"\nVector store stats: {stats}")
    print("\n✅ Documents loaded successfully!")


if __name__ == "__main__":
    main()