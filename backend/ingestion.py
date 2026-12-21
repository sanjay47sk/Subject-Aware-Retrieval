import re
import uuid
from pathlib import Path
from typing import List, Dict, Any, Optional
import fitz  # PyMuPDF


def extract_unit_and_topic(text: str, default_unit: str = "General", default_topic: str = "General") -> tuple[str, str]:
    """Extracts Unit and Topic metadata from page text using heuristics/regex, cleanly formatted without newlines."""
    unit = default_unit
    topic = default_topic

    # Regex for Unit (e.g. Unit 1: Introduction..., Unit 2, etc.)
    unit_match = re.search(r"(Unit\s+\d+[:\s\w\(\)\-\,\.]+)", text, re.IGNORECASE)
    if unit_match:
        raw_unit = unit_match.group(1)
        # Strip newlines and clean
        clean_unit = re.sub(r"[\r\n]+", " ", raw_unit)
        clean_unit = re.sub(r"\s+", " ", clean_unit).strip()
        if "Topic:" in clean_unit:
            clean_unit = clean_unit.split("Topic:")[0].strip()
        if len(clean_unit) > 50:
            clean_unit = clean_unit[:50].strip()
        unit = clean_unit

    # Regex for Topic (e.g. Topic: Polymorphism in Java...)
    topic_match = re.search(r"Topic:\s*([^\n\r]+)", text, re.IGNORECASE)
    if topic_match:
        raw_topic = topic_match.group(1)
        clean_topic = re.sub(r"[\r\n]+", " ", raw_topic)
        clean_topic = re.sub(r"\s+", " ", clean_topic).strip()
        if len(clean_topic) > 60:
            clean_topic = clean_topic[:60].strip()
        topic = clean_topic

    return unit, topic


def chunk_text(
    text: str,
    chunk_size: int = 500,
    chunk_overlap: int = 100,
    min_chunk_len: int = 60
) -> List[str]:
    """
    Splits text into overlapping chunks while preserving sentence/paragraph boundaries where possible.
    """
    cleaned = re.sub(r"\s+", " ", text).strip()
    if len(cleaned) <= chunk_size:
        return [cleaned] if len(cleaned) >= min_chunk_len else []

    chunks = []
    # Split by sentences or paragraph markers
    sentences = re.split(r"(?<=[.?!])\s+", cleaned)
    
    current_chunk = ""
    for sentence in sentences:
        sentence = sentence.strip()
        if not sentence:
            continue
        
        if len(current_chunk) + len(sentence) + 1 <= chunk_size:
            current_chunk = f"{current_chunk} {sentence}".strip()
        else:
            if current_chunk and len(current_chunk) >= min_chunk_len:
                chunks.append(current_chunk)
            
            # Form next chunk with overlap from end of current chunk (snap to word boundary)
            if len(current_chunk) > chunk_overlap:
                raw_overlap = current_chunk[-chunk_overlap:]
                first_space = raw_overlap.find(" ")
                if first_space != -1 and first_space < len(raw_overlap) - 10:
                    overlap_text = raw_overlap[first_space + 1:].strip()
                else:
                    overlap_text = ""
                current_chunk = f"{overlap_text} {sentence}".strip()
            else:
                current_chunk = sentence

    if current_chunk and len(current_chunk) >= min_chunk_len:
        chunks.append(current_chunk)

    # Fallback to sliding window if sentence splitting yielded nothing
    if not chunks and len(cleaned) > 0:
        start = 0
        while start < len(cleaned):
            end = start + chunk_size
            chunk = cleaned[start:end].strip()
            if len(chunk) >= min_chunk_len:
                chunks.append(chunk)
            start += max(1, chunk_size - chunk_overlap)

    return chunks


def process_pdf_file(
    pdf_path: Path,
    subject: str,
    chunk_size: int = 500,
    chunk_overlap: int = 100
) -> List[Dict[str, Any]]:
    """
    Opens a single PDF using PyMuPDF, extracts text page by page,
    chunks the text, and attaches subject, source, page, unit, and topic metadata.
    """
    pdf_path = Path(pdf_path)
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")

    filename = pdf_path.name
    chunks_data = []

    try:
        doc = fitz.open(str(pdf_path))
    except Exception as e:
        print(f"[Ingestion] Error opening PDF {filename}: {e}")
        return []

    # Default unit heuristic from filename if present (e.g. java_unit1.pdf -> Unit 1)
    file_unit_match = re.search(r"unit[_\s]?(\d+)", filename, re.IGNORECASE)
    default_unit = f"Unit {file_unit_match.group(1)}" if file_unit_match else "Unit 1"

    for page_idx in range(len(doc)):
        page_num = page_idx + 1
        page = doc[page_idx]
        page_text = page.get_text("text") or ""
        
        if not page_text.strip():
            continue

        unit, topic = extract_unit_and_topic(page_text, default_unit=default_unit, default_topic=filename)
        text_chunks = chunk_text(page_text, chunk_size=chunk_size, chunk_overlap=chunk_overlap)

        for chunk_idx, chunk in enumerate(text_chunks):
            chunk_id = f"{subject}_{filename}_p{page_num}_c{chunk_idx}_{uuid.uuid4().hex[:6]}"
            chunks_data.append({
                "chunk_id": chunk_id,
                "subject": subject,
                "source": filename,
                "page": page_num,
                "unit": unit,
                "topic": topic,
                "text": chunk
            })

    doc.close()
    return chunks_data


def scan_and_process_dataset(data_dir: Path = Path("data")) -> List[Dict[str, Any]]:
    """
    Recursively discovers all PDFs in data/{Subject}/*.pdf and extracts chunk metadata.
    """
    data_dir = Path(data_dir)
    if not data_dir.exists():
        print(f"[Ingestion] Warning: Data directory '{data_dir}' does not exist.")
        return []

    all_chunks = []
    print(f"[Ingestion] Scanning data directory: {data_dir.resolve()}...")

    for subject_dir in sorted(data_dir.iterdir()):
        if not subject_dir.is_dir():
            continue
        
        subject = subject_dir.name
        # Avoid duplicate files on case-insensitive filesystems
        seen_paths = set()
        pdf_files = []
        for p in sorted(subject_dir.iterdir()):
            if p.is_file() and p.suffix.lower() == ".pdf":
                resolved = p.resolve()
                if resolved not in seen_paths:
                    seen_paths.add(resolved)
                    pdf_files.append(p)

        print(f"  -> Found subject '{subject}' with {len(pdf_files)} PDF(s)")

        for pdf_path in pdf_files:
            chunks = process_pdf_file(pdf_path, subject=subject)
            all_chunks.extend(chunks)
            print(f"     Processed {pdf_path.name}: {len(chunks)} chunks")

    print(f"[Ingestion] Total extracted chunks across all subjects: {len(all_chunks)}")
    return all_chunks
