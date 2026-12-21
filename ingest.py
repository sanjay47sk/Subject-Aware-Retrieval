"""
Ingestion Script for EDU-02: Subject-Aware Educational Information Retrieval.
Processes all academic PDFs in data/{Subject}/, generates embeddings,
and persists FAISS index & metadata store in vector_store/.
"""

import os
import sys
import time
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

from backend.ingestion import scan_and_process_dataset
from backend.retrieval import SubjectAwareRetriever


def main():
    print("=" * 65)
    print("  EDU-02: ACADEMIC COURSEWARE VECTOR INGESTION PIPELINE")
    print("=" * 65)
    
    start_time = time.time()
    data_dir = Path("data")
    
    if not data_dir.exists() or not any(data_dir.iterdir()):
        print("[!] No 'data/' directory found or it is empty.")
        print("[*] Automatically generating demo academic courseware PDFs first...")
        from generate_dataset import generate_pdfs
        generate_pdfs()

    print("\n[Step 1/3] Extracting text & parsing metadata from PDFs...")
    chunks = scan_and_process_dataset(data_dir)

    if not chunks:
        print("[ERROR] No chunks extracted from PDFs. Ingestion aborted.")
        sys.exit(1)

    print(f"\n[Step 2/3] Embedding {len(chunks)} chunks with sentence-transformers...")
    retriever = SubjectAwareRetriever()
    retriever.build_from_chunks(chunks)

    elapsed = time.time() - start_time
    print(f"\n[Step 3/3] Vector index successfully built and saved to 'vector_store/'!")
    print(f"-> Total chunks indexed: {len(chunks)}")
    print(f"-> Subjects indexed: {', '.join(retriever.get_available_subjects())}")
    print(f"-> Total elapsed time: {elapsed:.2f} seconds")
    print("=" * 65)


if __name__ == "__main__":
    main()
