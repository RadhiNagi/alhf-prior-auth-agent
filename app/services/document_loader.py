"""
Document Loader Service
========================
Loads healthcare documents, splits them into chunks,
and prepares them for vector storage.

Story: This is the LIBRARIAN who reads each book,
cuts it into cards, and files each card.
"""
import os
from typing import List
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain.schema import Document


class DocumentLoader:
    """
    Loads text documents and splits them into chunks for vector storage.

    Why chunks?
    - LLMs have limited context windows (can only read so much at once)
    - Smaller chunks = more precise search results
    - Overlap ensures we don't lose meaning at chunk boundaries
    """

    def __init__(
        self,
        chunk_size: int = 800,       # Each chunk ~800 characters
        chunk_overlap: int = 200      # 200 chars overlap between chunks
    ):
        # RecursiveCharacterTextSplitter tries to split at natural boundaries
        # (paragraphs, sentences, words) rather than mid-word
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", ". ", " ", ""]  # Try these in order
        )

    def load_documents(self, docs_dir: str) -> List[Document]:
        """
        Load all .txt files from a directory.

        Returns a list of LangChain Document objects, each containing:
        - page_content: the text of one chunk
        - metadata: source filename, chunk number
        """
        all_chunks = []

        # Find all text files
        if not os.path.exists(docs_dir):
            print(f"Directory not found: {docs_dir}")
            return []

        files = sorted([
            f for f in os.listdir(docs_dir) if f.endswith(".txt")
        ])

        print(f"Found {len(files)} documents to load")

        for filename in files:
            filepath = os.path.join(docs_dir, filename)

            # Read the full document
            with open(filepath, "r", encoding="utf-8") as f:
                text = f.read()

            # Split into chunks
            chunks = self.splitter.split_text(text)

            # Create LangChain Document objects with metadata
            for i, chunk in enumerate(chunks):
                doc = Document(
                    page_content=chunk,
                    metadata={
                        "source": filename,
                        "chunk_index": i,
                        "total_chunks": len(chunks),
                    }
                )
                all_chunks.append(doc)

            print(f"  {filename}: {len(chunks)} chunks")

        print(f"\nTotal: {len(all_chunks)} chunks from {len(files)} documents")
        return all_chunks