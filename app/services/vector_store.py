"""
Vector Store Service
=====================
Manages ChromaDB - the vector database that enables semantic search.

Story: This is the SMART FILING CABINET.
Regular search: "find documents containing the word 'MRI'"
Vector search:  "find documents about advanced brain imaging" (understands MEANING)

How it works:
1. Each text chunk gets converted to a list of numbers (embedding)
   "MRI requires prior auth" → [0.23, -0.45, 0.67, ...]  (1536 numbers)
2. Similar meanings = similar numbers
   "MRI needs approval" → [0.24, -0.44, 0.66, ...]  (very close!)
3. ChromaDB stores these and finds the closest matches
"""
import chromadb
from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings
from langchain.schema import Document
from typing import List


class VectorStoreService:
    """Manages document storage and retrieval using ChromaDB."""

    def __init__(self, host: str = "chromadb", port: int = 8000):
        # Connect to ChromaDB running in Docker
        self.chroma_client = chromadb.HttpClient(host=host, port=port)

        # OpenAI creates the number arrays (embeddings) from text
        # Model: text-embedding-ada-002 (cheap, fast, good quality)
        self.embeddings = OpenAIEmbeddings()

        # LangChain wrapper for easier interaction
        self.vector_store = Chroma(
            client=self.chroma_client,
            collection_name="prior_auth_docs",
            embedding_function=self.embeddings,
        )

    def add_documents(self, documents: List[Document]) -> int:
        """
        Add documents to the vector store.
        Each document gets embedded and stored.
        """
        if not documents:
            return 0

        self.vector_store.add_documents(documents)
        return len(documents)

    def search(self, query: str, k: int = 4) -> List[Document]:
        """
        Semantic search: find the k most relevant chunks.

        Example:
          query="Does MRI need prior auth?"
          Returns: chunks about MRI authorization from doc #2
          Even though the query doesn't exactly match the document text!
        """
        results = self.vector_store.similarity_search(query, k=k)
        return results

    def get_collection_stats(self) -> dict:
        """Get statistics about stored documents."""
        try:
            collection = self.chroma_client.get_collection("prior_auth_docs")
            return {
                "total_documents": collection.count(),
                "collection_name": "prior_auth_docs",
            }
        except Exception:
            return {"total_documents": 0, "collection_name": "prior_auth_docs"}