import os
import re
import json
from pathlib import Path
from typing import List, Dict, Any, Tuple, Optional
import numpy as np
import faiss
from dotenv import load_dotenv

from backend.embeddings import get_embedding_manager
from backend.models import SourceChunk

load_dotenv()

INDEX_DIR = Path("vector_store")
INDEX_PATH = INDEX_DIR / "index.faiss"
METADATA_PATH = INDEX_DIR / "chunks.json"


def normalize_text_for_dedup(text: str) -> str:
    """Normalizes text by lowercasing, removing unit/topic headers, punctuation, and collapsing whitespace."""
    cleaned = text.lower()
    cleaned = re.sub(r"unit\s+\d+[:\s\w\(\)\-\,\.]*", " ", cleaned)
    cleaned = re.sub(r"topic:\s*[\w\s\-\,\.]*", " ", cleaned)
    cleaned = re.sub(r"[^\w\s]", " ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def get_words_set(text: str) -> set[str]:
    """Returns unique meaningful words set from normalized text."""
    words = normalize_text_for_dedup(text).split()
    return {w for w in words if len(w) > 2}


def compute_token_overlap(set1: set[str], set2: set[str]) -> tuple[float, float]:
    """
    Computes (containment_ratio, jaccard_similarity) between two word sets.
    - containment: intersection / min(len1, len2)
    - jaccard: intersection / (len1 + len2 - intersection)
    """
    if not set1 or not set2:
        return 0.0, 0.0
    intersection = len(set1 & set2)
    min_len = min(len(set1), len(set2))
    union_len = len(set1 | set2)
    containment = intersection / min_len if min_len > 0 else 0.0
    jaccard = intersection / union_len if union_len > 0 else 0.0
    return containment, jaccard


def is_highly_overlapping(
    candidate_chunk: Dict[str, Any],
    candidate_words: set[str],
    candidate_norm: str,
    accepted_chunk: Dict[str, Any],
    accepted_words: set[str],
    accepted_norm: str,
    max_containment: float = 0.70,
    max_jaccard: float = 0.55
) -> tuple[bool, str]:
    """
    Determines if candidate_chunk is an actual duplicate or near-identical text of an already accepted chunk.
    Allows distinct sub-topics and sections from the same document to be retained.
    """
    # 1. Exact normalized match
    if candidate_norm == accepted_norm:
        return True, "Exact normalized duplicate text"

    # 2. Substring containment (long strings)
    if len(candidate_norm) > 50 and len(accepted_norm) > 50:
        if candidate_norm in accepted_norm or accepted_norm in candidate_norm:
            return True, "Full substring containment"

    # 3. High token overlap & containment
    containment, jaccard = compute_token_overlap(candidate_words, accepted_words)
    same_doc = (
        candidate_chunk.get("source") == accepted_chunk.get("source")
        and candidate_chunk.get("page") == accepted_chunk.get("page")
    )

    if same_doc:
        # Only reject if virtually the same passage
        if containment >= 0.70 or jaccard >= 0.55:
            return True, f"Same page near-duplicate (Containment: {containment:.1%}, Jaccard: {jaccard:.1%})"
    else:
        if containment >= max_containment or jaccard >= max_jaccard:
            return True, f"High lexical overlap (Containment: {containment:.1%}, Jaccard: {jaccard:.1%})"

    return False, ""


def extract_query_keywords(query: str, subject: str = "") -> set[str]:
    """Extracts distinctive concept keywords from the student question, excluding subject names and stop words."""
    subject_stopwords = {
        "java", "dbms", "database", "databases", "system", "systems", "operating", "os",
        "machine", "learning", "ml", "ai", "subject", "concept", "concepts", "topic", "unit"
    }
    stop_words = {
        "what", "is", "the", "in", "and", "a", "an", "of", "for", "to", "explain", "with",
        "simple", "example", "how", "does", "do", "why", "are", "which", "can", "you",
        "tell", "me", "about", "give", "brief", "describe", "define", "difference", "between",
        "please", "detail", "details", "write", "code", "show", "types", "all"
    }
    if subject:
        for p in subject.lower().replace("_", " ").split():
            subject_stopwords.add(p)

    cleaned = re.sub(r"[^\w\s]", " ", query.lower())
    terms = [w.strip() for w in cleaned.split() if len(w.strip()) > 2 and w.strip() not in stop_words and w.strip() not in subject_stopwords]
    return set(terms)


class SubjectAwareRetriever:
    _instance = None

    def __new__(cls, index_dir: Path = INDEX_DIR):
        if cls._instance is None:
            cls._instance = super(SubjectAwareRetriever, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self, index_dir: Path = INDEX_DIR):
        if getattr(self, "_initialized", False):
            return

        self.index_dir = Path(index_dir)
        self.index_dir.mkdir(parents=True, exist_ok=True)
        self.embedder = get_embedding_manager()
        self.index: Optional[faiss.Index] = None
        self.chunks: List[Dict[str, Any]] = []
        self.embeddings: Optional[np.ndarray] = None
        
        self.load_or_initialize()
        self._initialized = True

    def load_or_initialize(self):
        """Loads FAISS index and metadata if present, or initializes empty structures."""
        idx_file = self.index_dir / "index.faiss"
        meta_file = self.index_dir / "chunks.json"
        emb_file = self.index_dir / "embeddings.npy"

        if idx_file.exists() and meta_file.exists():
            print(f"[Retriever] Loading existing FAISS index from {idx_file}...")
            self.index = faiss.read_index(str(idx_file))
            with open(meta_file, "r", encoding="utf-8") as f:
                self.chunks = json.load(f)
            
            if emb_file.exists():
                self.embeddings = np.load(str(emb_file))
            print(f"[Retriever] Loaded {len(self.chunks)} chunks, FAISS total: {self.index.ntotal}")
        else:
            print("[Retriever] No existing index found. Initializing empty vector store.")
            self.index = faiss.IndexFlatIP(self.embedder.dimension)
            self.chunks = []
            self.embeddings = np.empty((0, self.embedder.dimension), dtype=np.float32)

    def save(self):
        """Persists FAISS index, chunk metadata, and numpy embeddings to disk."""
        self.index_dir.mkdir(parents=True, exist_ok=True)
        if self.index is not None:
            faiss.write_index(self.index, str(self.index_dir / "index.faiss"))
        with open(self.index_dir / "chunks.json", "w", encoding="utf-8") as f:
            json.dump(self.chunks, f, indent=2)
        if self.embeddings is not None and len(self.embeddings) > 0:
            np.save(str(self.index_dir / "embeddings.npy"), self.embeddings)
        print(f"[Retriever] Successfully persisted index with {len(self.chunks)} chunks.")

    def build_from_chunks(self, chunks: List[Dict[str, Any]]):
        """Generates embeddings for all chunks and builds a new FAISS index."""
        if not chunks:
            print("[Retriever] Warning: No chunks provided to build index.")
            return

        print(f"[Retriever] Embedding {len(chunks)} text chunks...")
        texts = [c["text"] for c in chunks]
        embeddings = self.embedder.embed_texts(texts)

        dimension = embeddings.shape[1]
        self.index = faiss.IndexFlatIP(dimension)
        self.index.add(embeddings)
        self.chunks = chunks
        self.embeddings = embeddings

        self.save()
        print(f"[Retriever] Index built and saved successfully! Total items: {self.index.ntotal}")

    def add_chunks(self, new_chunks: List[Dict[str, Any]]):
        """Appends new chunks to the existing vector store."""
        if not new_chunks:
            return

        print(f"[Retriever] Appending {len(new_chunks)} new chunks to vector store...")
        new_texts = [c["text"] for c in new_chunks]
        new_embeddings = self.embedder.embed_texts(new_texts)

        if self.index is None:
            self.index = faiss.IndexFlatIP(self.embedder.dimension)
            self.embeddings = new_embeddings
        else:
            self.index.add(new_embeddings)
            if self.embeddings is not None and len(self.embeddings) > 0:
                self.embeddings = np.vstack([self.embeddings, new_embeddings])
            else:
                self.embeddings = new_embeddings

        self.chunks.extend(new_chunks)
        self.save()

    def get_available_subjects(self) -> List[str]:
        """Returns unique list of subjects present in the vector store."""
        subjects = sorted(list({c["subject"] for c in self.chunks}))
        return subjects

    def get_subject_statistics(self) -> Dict[str, Any]:
        """Returns subject counts and list of documents."""
        stats = {}
        for c in self.chunks:
            subj = c["subject"]
            if subj not in stats:
                stats[subj] = {
                    "doc_count": 0,
                    "chunk_count": 0,
                    "documents": set()
                }
            stats[subj]["chunk_count"] += 1
            stats[subj]["documents"].add(c["source"])

        result = []
        for subj, data in sorted(stats.items()):
            result.append({
                "subject": subj,
                "display_name": subj.replace("_", " "),
                "doc_count": len(data["documents"]),
                "chunk_count": data["chunk_count"],
                "documents": sorted(list(data["documents"]))
            })
        return result

    def score_to_relevance_label(self, score: float) -> str:
        """
        Calibrated semantic similarity label mapping:
        - >= 0.70: High (Strong direct conceptual match)
        - 0.45 - 0.69: Moderate (Related domain context)
        - 0.25 - 0.44: Low (Weak semantic association)
        - < 0.25: None (Insufficient / Out-of-domain)
        """
        if score >= 0.70:
            return "High"
        elif score >= 0.45:
            return "Moderate"
        elif score >= 0.25:
            return "Low"
        return "None"

    def deduplicate_and_diversify_candidates(
        self,
        candidate_scores: List[Tuple[int, float]],
        target_k: int = 5,
        query: str = "",
        subject: str = "",
        min_score_cutoff: float = 0.35
    ) -> List[Tuple[int, float]]:
        """
        Applies multi-stage deduplication, topic focus, and dynamic sizing:
        1. Filters out weakly relevant chunks below min_score_cutoff (does NOT force 5 results).
        2. Filters exact duplicates and near-identical substrings.
        3. Allows genuinely distinct sections from the same document.
        4. Rejects near-identical semantic redundancy (>= 0.92 cosine).
        """
        if not candidate_scores:
            return []

        print(f"\n[Retriever:Deduplication DEBUG]")
        print(f"  Query: \"{query}\" | Selected Subject: {subject}")
        print(f"  Candidate Pool: {len(candidate_scores)} items | Dynamic Min Score Cutoff: {min_score_cutoff:.4f}")
        
        for rank, (c_idx, score) in enumerate(candidate_scores[:12], 1):
            c = self.chunks[c_idx]
            snippet = c["text"][:75].replace("\n", " ")
            print(f"    Candidate #{rank:02d}: [Score: {score:.4f}] {c['source']} (p.{c['page']}, {c.get('topic', 'Topic')}) -> \"{snippet}...\"")

        accepted: List[Tuple[int, float]] = []
        accepted_norm_texts: List[str] = []
        accepted_word_sets: List[set[str]] = []
        accepted_embeddings: List[np.ndarray] = []

        rejected_logs: List[str] = []

        for c_idx, score in candidate_scores:
            if len(accepted) >= target_k:
                break

            # Dynamic Cutoff Filter: Do not add weakly relevant chunks just to reach target_k!
            if score < min_score_cutoff:
                rejected_logs.append(
                    f"    [PRUNED BELOW CUTOFF] Chunk #{c_idx} (Score: {score:.4f} < {min_score_cutoff:.4f})"
                )
                continue

            candidate = self.chunks[c_idx]
            cand_norm = normalize_text_for_dedup(candidate["text"])
            cand_words = get_words_set(candidate["text"])
            cand_emb = self.embeddings[c_idx] if (self.embeddings is not None and c_idx < len(self.embeddings)) else None

            is_dup = False
            rejection_reason = ""

            # Check against already accepted chunks
            for acc_idx, (acc_c_idx, acc_score) in enumerate(accepted):
                acc_chunk = self.chunks[acc_c_idx]
                acc_norm = accepted_norm_texts[acc_idx]
                acc_words = accepted_word_sets[acc_idx]

                # 1. Lexical duplicate & overlap check
                overlapping, reason = is_highly_overlapping(
                    candidate, cand_words, cand_norm,
                    acc_chunk, acc_words, acc_norm
                )
                if overlapping:
                    is_dup = True
                    rejection_reason = f"{reason} with Result #{acc_idx+1} ({acc_chunk['source']} p.{acc_chunk['page']})"
                    break

                # 2. Extreme Semantic Redundancy check (>= 92%)
                if cand_emb is not None and len(accepted_embeddings) > acc_idx:
                    sem_sim = float(np.dot(cand_emb, accepted_embeddings[acc_idx]))
                    if sem_sim >= 0.92 and candidate.get("source") == acc_chunk.get("source"):
                        is_dup = True
                        rejection_reason = f"Extreme semantic redundancy ({sem_sim:.1%} cosine) with Result #{acc_idx+1}"
                        break

            if is_dup:
                rejected_logs.append(
                    f"    [REJECTED] {candidate['source']} p.{candidate['page']} (Score: {score:.4f}): {rejection_reason}"
                )
            else:
                accepted.append((c_idx, score))
                accepted_norm_texts.append(cand_norm)
                accepted_word_sets.append(cand_words)
                if cand_emb is not None:
                    accepted_embeddings.append(cand_emb)

        # Print debug logging
        if rejected_logs:
            print(f"  Deduplication / Cutoff Filtered {len(rejected_logs)} item(s):")
            for log in rejected_logs[:6]:
                print(log)
            if len(rejected_logs) > 6:
                print(f"    ... and {len(rejected_logs) - 6} more")

        print(f"  Final Retained Results: {len(accepted)} chunk(s) (Dynamic Sizing)")
        for rank, (c_idx, score) in enumerate(accepted, 1):
            c = self.chunks[c_idx]
            topic_disp = (c.get('topic') or c.get('unit') or 'General').replace('\n', ' ')[:40]
            print(f"    [+] Result #{rank}: [Score: {score:.4f}] {c['source']} (Page {c['page']}, {topic_disp})")
        print(f"[Retriever:Deduplication End]\n")

        return accepted

    def retrieve(
        self,
        question: str,
        subject: str,
        top_k: int = 5,
        force_search: bool = False
    ) -> Dict[str, Any]:
        """
        Subject-Aware Retrieval Pipeline with Dynamic Sizing, Semantic Re-ranking, and Grounding:
        1. Embeds query and checks global distribution across subjects to detect Subject Mismatch.
        2. Strictly filters candidates matching `selected_subject`.
        3. Computes dense cosine similarity + topic alignment relevance.
        4. Calculates dynamic relevance cutoff (does NOT force 5 results when fewer relevant chunks exist).
        5. Removes duplicates while retaining distinct sub-topic passages.
        6. Preserves exact source metadata (filename, page, unit, topic, and score).
        """
        if not self.chunks or self.embeddings is None or len(self.embeddings) == 0:
            return {
                "chunks": [],
                "subject_match": True,
                "suggested_subject": None,
                "mismatch_warning": None,
                "top_score": 0.0,
                "relevance": "None"
            }

        query_emb = self.embedder.embed_query(question)  # shape (1, dim)
        all_dense_scores = np.dot(self.embeddings, query_emb.T).flatten()  # shape (N,)

        # Group raw dense scores by subject for mismatch evaluation
        subject_scores: Dict[str, List[float]] = {}
        for idx, chunk in enumerate(self.chunks):
            s = chunk["subject"]
            if s not in subject_scores:
                subject_scores[s] = []
            subject_scores[s].append(float(all_dense_scores[idx]))

        # Subject Mismatch Detection
        subject_max_scores = {s: max(scores) if scores else 0.0 for s, scores in subject_scores.items()}
        global_best_subject = max(subject_max_scores, key=subject_max_scores.get) if subject_max_scores else subject
        global_best_score = subject_max_scores.get(global_best_subject, 0.0)
        selected_subj_max_score = subject_max_scores.get(subject, 0.0)

        relevance_threshold = float(os.getenv("RELEVANCE_THRESHOLD", "0.35"))
        mismatch_diff_threshold = float(os.getenv("MISMATCH_DIFF_THRESHOLD", "0.15"))

        is_mismatch = False
        suggested_subject = None
        mismatch_warning = None

        if (
            global_best_subject != subject
            and global_best_score >= relevance_threshold
            and (selected_subj_max_score < relevance_threshold or (global_best_score - selected_subj_max_score) >= mismatch_diff_threshold)
        ):
            is_mismatch = True
            suggested_subject = global_best_subject
            display_sel = subject.replace("_", " ")
            display_sug = suggested_subject.replace("_", " ")
            mismatch_warning = (
                f"Question may not belong to the selected subject '{display_sel}'. "
                f"Detected likely subject: '{display_sug}' (Relevance: {global_best_score:.2f} vs {selected_subj_max_score:.2f})."
            )

        # Subject-Constrained Hard Filtering
        subject_indices = [i for i, c in enumerate(self.chunks) if c["subject"].lower() == subject.lower()]

        if not subject_indices:
            return {
                "chunks": [],
                "subject_match": not is_mismatch,
                "suggested_subject": suggested_subject,
                "mismatch_warning": mismatch_warning or f"No educational material found for subject '{subject}'.",
                "top_score": 0.0,
                "relevance": "None"
            }

        # Extract distinctive query keywords for topic-focus alignment
        query_keywords = extract_query_keywords(question, subject)
        
        # Check if dedicated topic chunks exist in this subject matching query terms
        dedicated_topic_found = False
        for i in subject_indices:
            c = self.chunks[i]
            t_str = (c.get("topic") or "").lower()
            if any(kw in t_str for kw in query_keywords) and all_dense_scores[i] >= 0.45:
                dedicated_topic_found = True
                break

        # Rank subject candidates by dense embedding score + dedicated topic alignment
        subject_candidate_scores: List[Tuple[int, float]] = []
        for i in subject_indices:
            dense_s = float(all_dense_scores[i])
            c = self.chunks[i]
            topic_str = (c.get("topic") or "").lower()
            text_str = c["text"].lower()
            
            topic_matches = sum(1 for kw in query_keywords if kw in topic_str)
            text_matches = sum(1 for kw in query_keywords if kw in text_str)
            
            if dedicated_topic_found:
                if topic_matches > 0:
                    combined_score = min(1.0, dense_s + 0.15)
                elif any(intro in topic_str for intro in ["introduction", "overview", "fundamentals", "internals", "concepts"]):
                    # Demote passing-mention overview chunks when dedicated topic chunks exist
                    combined_score = max(0.0, dense_s - 0.18)
                else:
                    combined_score = dense_s
            else:
                boost = min(0.12, topic_matches * 0.06 + text_matches * 0.02)
                combined_score = min(1.0, dense_s + boost)

            subject_candidate_scores.append((i, combined_score))

        subject_candidate_scores.sort(key=lambda x: x[1], reverse=True)

        # Candidate pool expansion
        expanded_candidate_count = max(top_k * 3, 15)
        top_candidates_pool = subject_candidate_scores[:expanded_candidate_count]

        # Dynamic Relevance Cutoff Calculation:
        # If top score is high (>= 0.65), drop off candidates below (top_score - 0.16) or 0.45.
        raw_top_score = top_candidates_pool[0][1] if top_candidates_pool else 0.0
        if raw_top_score >= 0.65:
            min_cutoff = max(0.45, raw_top_score - 0.16)
        elif raw_top_score >= 0.40:
            min_cutoff = max(0.35, raw_top_score - 0.18)
        else:
            min_cutoff = 0.25

        diversified_candidates = self.deduplicate_and_diversify_candidates(
            top_candidates_pool,
            target_k=top_k,
            query=question,
            subject=subject,
            min_score_cutoff=min_cutoff
        )

        top_score = diversified_candidates[0][1] if diversified_candidates else (subject_candidate_scores[0][1] if subject_candidate_scores else 0.0)

        # Build SourceChunk objects with original source metadata
        top_chunks: List[SourceChunk] = []
        for idx, score in diversified_candidates:
            raw_chunk = self.chunks[idx]
            relevance_lbl = self.score_to_relevance_label(score)
            
            unit_val = raw_chunk.get("unit")
            if unit_val:
                unit_val = re.sub(r"[\r\n]+", " ", str(unit_val)).strip()
            topic_val = raw_chunk.get("topic")
            if topic_val:
                topic_val = re.sub(r"[\r\n]+", " ", str(topic_val)).strip()

            top_chunks.append(SourceChunk(
                chunk_id=raw_chunk["chunk_id"],
                subject=raw_chunk["subject"],
                source=raw_chunk["source"],
                page=int(raw_chunk["page"]),
                unit=unit_val,
                topic=topic_val,
                text=raw_chunk["text"],
                score=round(score, 4),
                relevance_label=relevance_lbl
            ))

        relevance_level = self.score_to_relevance_label(top_score) if top_chunks else "None"

        return {
            "chunks": top_chunks,
            "subject_match": not is_mismatch,
            "suggested_subject": suggested_subject,
            "mismatch_warning": mismatch_warning,
            "top_score": round(top_score, 4),
            "relevance": relevance_level
        }

    def retrieve_unfiltered(self, question: str, top_k: int = 5) -> List[SourceChunk]:
        """
        Generic Unfiltered Vector Retrieval with dynamic cutoff (used for benchmarking).
        """
        if not self.chunks or self.embeddings is None or len(self.embeddings) == 0:
            return []

        query_emb = self.embedder.embed_query(question)
        all_scores = np.dot(self.embeddings, query_emb.T).flatten()
        
        sorted_indices = np.argsort(all_scores)[::-1]
        candidate_pool = [(int(idx), float(all_scores[idx])) for idx in sorted_indices[:max(top_k * 3, 15)]]

        top_s = candidate_pool[0][1] if candidate_pool else 0.0
        min_cutoff = max(0.35, top_s - 0.20) if top_s >= 0.35 else 0.25

        diversified = self.deduplicate_and_diversify_candidates(
            candidate_pool,
            target_k=top_k,
            query=question,
            subject="[Unfiltered Global]",
            min_score_cutoff=min_cutoff
        )

        unfiltered_chunks = []
        for idx, score in diversified:
            raw_chunk = self.chunks[idx]
            unit_val = raw_chunk.get("unit")
            if unit_val:
                unit_val = re.sub(r"[\r\n]+", " ", str(unit_val)).strip()
            topic_val = raw_chunk.get("topic")
            if topic_val:
                topic_val = re.sub(r"[\r\n]+", " ", str(topic_val)).strip()

            unfiltered_chunks.append(SourceChunk(
                chunk_id=raw_chunk["chunk_id"],
                subject=raw_chunk["subject"],
                source=raw_chunk["source"],
                page=int(raw_chunk["page"]),
                unit=unit_val,
                topic=topic_val,
                text=raw_chunk["text"],
                score=round(score, 4),
                relevance_label=self.score_to_relevance_label(score)
            ))
        return unfiltered_chunks


_global_retriever = None


def get_retriever() -> SubjectAwareRetriever:
    global _global_retriever
    if _global_retriever is None:
        _global_retriever = SubjectAwareRetriever()
    return _global_retriever
