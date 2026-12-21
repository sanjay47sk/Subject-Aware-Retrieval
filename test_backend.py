"""
Comprehensive test script for EDU-02: Subject-Aware Educational Information Retrieval.
Verifies:
1. Retrieval deduplication & removal of highly overlapping chunks.
2. Calibrated relevance-score labeling (e.g. >= 0.70 High, 0.45-0.69 Moderate, etc.).
3. Structured, non-repetitive RAG answer generation.
4. Clean source metadata (no broken newlines in unit/topic).
5. All 4 hackathon demo scenarios (Java, DBMS, Subject Mismatch, and ML Semantic Search).
"""

import os
import sys
import re
import asyncio
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

from backend.retrieval import get_retriever, normalize_text_for_dedup, compute_token_overlap, is_highly_overlapping
from backend.rag import generate_grounded_answer, generate_extractive_fallback_answer, are_sentences_redundant


async def run_all_tests():
    print("=" * 80)
    print("STARTING COMPREHENSIVE AUTOMATED VERIFICATION SUITE")
    print("=" * 80)

    retriever = get_retriever()
    total_chunks = len(retriever.chunks)
    subjects = retriever.get_available_subjects()

    # -------------------------------------------------------------
    # TEST 1: Vector Store Status & Metadata Hygiene
    # -------------------------------------------------------------
    print("\n[TEST 1] Vector Store Status & Metadata Hygiene:")
    print(f"  -> Total Chunks: {total_chunks}")
    print(f"  -> Indexed Subjects: {subjects}")
    assert total_chunks > 0, "Error: Vector store has no indexed chunks!"
    assert len(subjects) >= 4, f"Error: Expected at least 4 subjects, found {len(subjects)}"

    # Check that no chunk has embedded newlines in unit or topic
    for c in retriever.chunks:
        if c.get("unit"):
            assert "\n" not in c["unit"], f"Metadata hygiene failure: newline found in unit '{c['unit']}'"
            assert "\r" not in c["unit"], f"Metadata hygiene failure: carriage return found in unit '{c['unit']}'"
        if c.get("topic"):
            assert "\n" not in c["topic"], f"Metadata hygiene failure: newline found in topic '{c['topic']}'"
    print("  [PASS] Vector Store loaded with 100% clean metadata hygiene.")

    # -------------------------------------------------------------
    # TEST 2: Calibrated Relevance Score Labeling
    # -------------------------------------------------------------
    print("\n[TEST 2] Calibrated Relevance-Score Labeling Boundaries:")
    test_cases = [
        (0.85, "High"),
        (0.74, "High"),
        (0.70, "High"),
        (0.69, "Moderate"),
        (0.55, "Moderate"),  # Crucial: 0.55 is now properly Moderate, NOT High!
        (0.45, "Moderate"),
        (0.44, "Low"),
        (0.28, "Low"),
        (0.20, "None"),
        (0.05, "None")
    ]
    for score, expected_lbl in test_cases:
        actual_lbl = retriever.score_to_relevance_label(score)
        print(f"  -> Score {score:.2f} ({(score*100):.0f}%) -> Label: '{actual_lbl}' (Expected: '{expected_lbl}')")
        assert actual_lbl == expected_lbl, f"Relevance labeling error for score {score}: expected '{expected_lbl}', got '{actual_lbl}'"
    print("  [PASS] Calibrated relevance score labeling verified.")

    # -------------------------------------------------------------
    # TEST 3: Retrieval Deduplication & Overlap Removal
    # -------------------------------------------------------------
    print("\n[TEST 3] Retrieval Deduplication & Overlap Removal:")
    dedup_res = retriever.retrieve(
        question="What is polymorphism and dynamic method dispatch in Java?",
        subject="Java",
        top_k=5
    )
    retrieved_chunks = dedup_res["chunks"]
    print(f"  -> Retrieved {len(retrieved_chunks)} chunks for Java query.")
    assert len(retrieved_chunks) > 0, "No chunks returned for deduplication test"

    # Verify no pair of retrieved chunks has exact normalized duplicate or high containment (> 50%)
    for i in range(len(retrieved_chunks)):
        for j in range(i + 1, len(retrieved_chunks)):
            c1 = retrieved_chunks[i]
            c2 = retrieved_chunks[j]
            norm1 = normalize_text_for_dedup(c1.text)
            norm2 = normalize_text_for_dedup(c2.text)
            
            assert norm1 != norm2, f"Duplicate chunk error: Chunk #{i+1} and Chunk #{j+1} have identical text!"
            
            w1 = {w for w in norm1.split() if len(w) > 2}
            w2 = {w for w in norm2.split() if len(w) > 2}
            containment, jaccard = compute_token_overlap(w1, w2)
            
            # If from same page, containment must be < 45%
            if c1.source == c2.source and c1.page == c2.page:
                assert containment < 0.45, f"High overlap on same page between Chunk #{i+1} and #{j+1}: {containment:.1%}"
    print("  [PASS] Retrieved chunks contain ZERO duplicates and strictly diverse passages.")

    # -------------------------------------------------------------
    # TEST 4: Grounded, Non-Repetitive Structured Answer Generation
    # -------------------------------------------------------------
    print("\n[TEST 4] Structured Non-Repetitive Answer Generation:")
    answer = await generate_grounded_answer("Java", "What is polymorphism in Java?", retrieved_chunks)
    
    print("\n--- GENERATED ANSWER PREVIEW ---")
    print(answer)
    print("--------------------------------\n")

    # Assert required sections exist
    assert "### Definition" in answer, "Missing '### Definition' section"
    assert "### Detailed Explanation" in answer, "Missing '### Detailed Explanation' section"
    assert "### Cited Courseware Sources" in answer, "Missing '### Cited Courseware Sources' section"
    assert "### Important Notes & Key Takeaways" in answer, "Missing '### Important Notes' section"

    # Extract Definition text and Detailed Explanation text to test for repetition
    def_match = re.search(r"### Definition\n(.*?)(?=\n### |\Z)", answer, re.DOTALL)
    expl_match = re.search(r"### Detailed Explanation\n(.*?)(?=\n### |\Z)", answer, re.DOTALL)
    
    assert def_match is not None, "Definition block could not be parsed"
    assert expl_match is not None, "Explanation block could not be parsed"

    def_text = def_match.group(1).strip()
    expl_text = expl_match.group(1).strip()

    # Split explanation into bullets
    expl_bullets = [b.strip() for b in expl_text.split("\n") if b.strip().startswith("- ")]
    print(f"  -> Definition text length: {len(def_text)} chars")
    print(f"  -> Explanation bullets count: {len(expl_bullets)}")

    # Strip citation tags from definition and bullets for pure content redundancy check
    clean_def_content = re.sub(r"\(Source:.*?\)", "", def_text).strip()
    for b in expl_bullets:
        clean_b_content = re.sub(r"\(Source:.*?\)", "", b).lstrip("-•* ").replace("**", "").strip()
        assert not are_sentences_redundant(clean_def_content, clean_b_content, max_containment=0.45), (
            f"Repetition detected! Explanation bullet repeats definition:\n  Def: {clean_def_content}\n  Bullet: {clean_b_content}"
        )

    # Verify citations do not contain raw newlines
    cited_match = re.search(r"### Cited Courseware Sources\n(.*?)(?=\n### |\Z)", answer, re.DOTALL)
    if cited_match:
        for line in cited_match.group(1).split("\n"):
            assert "\r" not in line and "\\n" not in line, f"Messy citation line: {line}"

    print("  [PASS] Answer contains zero repetitive definitions and is cleanly structured.")

    # -------------------------------------------------------------
    # TEST 5: Scenario 1 (Java - Subject-Constrained Retrieval)
    # -------------------------------------------------------------
    print("\n[TEST 5] Scenario 1: Java -> 'What is polymorphism in Java?'")
    s1_res = retriever.retrieve("What is polymorphism and method overriding?", "Java", top_k=5)
    assert len(s1_res["chunks"]) > 0
    for c in s1_res["chunks"]:
        assert c.subject == "Java", f"Subject Constraint Violation: chunk subject is {c.subject}"
    print(f"  -> Top Score: {s1_res['top_score']} ({s1_res['relevance']})")
    print("  [PASS] Scenario 1 verified with 100% subject purity.")

    # -------------------------------------------------------------
    # TEST 6: Scenario 2 (DBMS - Database Normalization)
    # -------------------------------------------------------------
    print("\n[TEST 6] Scenario 2: DBMS -> 'What is database normalization?'")
    s2_res = retriever.retrieve("What is database normalization and 3NF?", "DBMS", top_k=5)
    assert len(s2_res["chunks"]) > 0
    for c in s2_res["chunks"]:
        assert c.subject == "DBMS", f"Subject Constraint Violation: chunk subject is {c.subject}"
    print(f"  -> Top Score: {s2_res['top_score']} ({s2_res['relevance']})")
    print("  [PASS] Scenario 2 verified with 100% subject purity.")

    # -------------------------------------------------------------
    # TEST 7: Scenario 3 (Subject Mismatch Detection)
    # -------------------------------------------------------------
    print("\n[TEST 7] Scenario 3: Subject Mismatch Detection (DBMS -> 'What is CPU scheduling?')")
    s3_res = retriever.retrieve("What is CPU scheduling and round robin in operating systems?", "DBMS", top_k=5)
    assert s3_res["subject_match"] is False, "Error: Mismatch was not flagged!"
    assert s3_res["suggested_subject"] == "Operating_Systems", f"Wrong suggested subject: {s3_res['suggested_subject']}"
    print(f"  -> Warning: {s3_res['mismatch_warning']}")
    print("  [PASS] Scenario 3 Subject Mismatch correctly detected.")

    # -------------------------------------------------------------
    # TEST 8: Scenario 4 (ML - Semantic Generalization & Overfitting)
    # -------------------------------------------------------------
    print("\n[TEST 8] Scenario 4: Semantic Search (Machine Learning -> 'Why does a model perform poorly on unseen data?')")
    s4_res = retriever.retrieve("Why does a model perform poorly on unseen data?", "Machine_Learning", top_k=5)
    assert len(s4_res["chunks"]) > 0
    overfitting_found = any("overfit" in c.text.lower() or "variance" in c.text.lower() for c in s4_res["chunks"])
    assert overfitting_found, "Semantic Search Error: Failed to retrieve overfitting/generalization concepts!"
    print(f"  -> Top Score: {s4_res['top_score']} ({s4_res['relevance']})")
    print(f"  -> Found Overfitting Concepts: {overfitting_found}")
    print("  [PASS] Scenario 4 Semantic Retrieval verified.")

    print("\n" + "=" * 80)
    print("ALL 8 AUTOMATED TESTS PASSED WITH 100% SUCCESS!")
    print("=" * 80)


if __name__ == "__main__":
    asyncio.run(run_all_tests())
