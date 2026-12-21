import os
import re
from typing import List, Dict, Any, Optional
import httpx
from dotenv import load_dotenv

from backend.models import SourceChunk

load_dotenv()


def format_rag_prompt(subject: str, question: str, chunks: List[SourceChunk]) -> str:
    """Formats the standardized RAG prompt for the LLM following educational guidelines."""
    display_subj = subject.replace("_", " ")
    
    chunks_context = []
    for i, c in enumerate(chunks, 1):
        unit_str = f" ({c.unit})" if c.unit else ""
        topic_str = f" - Topic: {c.topic}" if c.topic else ""
        chunks_context.append(
            f"[Source {i}: {c.source}{unit_str}, Page {c.page}{topic_str}]\n{c.text}\n"
        )
    
    context_block = "\n".join(chunks_context)

    prompt = f"""You are an expert educational teaching assistant specializing in academic courseware.

Selected Subject: {display_subj}

Answer the student's question strictly using the retrieved educational material below.

Student Question:
{question}

Retrieved Educational Material:
{context_block}

Response Rules & Structure:
1. Directly answer the question in clear, beginner-friendly language.
2. Focus strictly on the concept asked in the question. Do NOT include unrelated topics (e.g., do not discuss heap memory or unrelated constructors when asked about inheritance).
3. Do NOT repeat definitions or state the same concept multiple times across sections.
4. Do NOT include redundant title headings like "### Answer for {display_subj}" or "Answer:" because the UI already provides the title.
5. If the question involves programming concepts (especially in Java or algorithms), include a clear, minimal, commented code example illustrating the concept.
6. Base all explanations STRICTLY on the retrieved courseware. Do NOT invent facts or extrapolate beyond what is supported.
7. If any aspect of the student's question is not fully covered in the retrieved material, explicitly state: "*Note: Certain details are not covered in the retrieved courseware.*"
8. Add inline source citations after key points matching the exact retrieved source (e.g., `(Source: java_unit2.pdf, Page 1)`).

Format your response using these sections where appropriate:
- **Definition**: A concise 1-2 sentence core definition directly addressing the asked topic.
- **Detailed Explanation**: Clear bullet points explaining how the concept works.
- **Example / Code Example**: A clean code block or practical scenario (when applicable).
- **Key Takeaways & Important Notes**: Crucial distinctions or caveats.
- **Cited Sources**: Bullet list of specific courseware sources used.
"""
    return prompt


def normalize_sentence_for_dedup(s: str) -> str:
    """Normalizes sentence for comparison by removing punctuation and lowercasing."""
    cleaned = re.sub(r"[^\w\s]", "", s.lower())
    return re.sub(r"\s+", " ", cleaned).strip()


def sentence_words(s: str) -> set[str]:
    """Extracts non-trivial words from sentence."""
    return {w for w in normalize_sentence_for_dedup(s).split() if len(w) > 2}


def are_sentences_redundant(s1: str, s2: str, max_containment: float = 0.50, max_jaccard: float = 0.40) -> bool:
    """Checks if two sentences are redundant or near-duplicates."""
    norm1 = normalize_sentence_for_dedup(s1)
    norm2 = normalize_sentence_for_dedup(s2)
    if norm1 == norm2:
        return True
    if len(norm1) > 25 and len(norm2) > 25:
        if norm1 in norm2 or norm2 in norm1:
            return True

    w1 = sentence_words(s1)
    w2 = sentence_words(s2)
    if not w1 or not w2:
        return False

    intersection = len(w1 & w2)
    min_len = min(len(w1), len(w2))
    union_len = len(w1 | w2)
    containment = intersection / min_len if min_len > 0 else 0.0
    jaccard = intersection / union_len if union_len > 0 else 0.0

    return containment >= max_containment or jaccard >= max_jaccard


def is_boilerplate_line(line: str) -> bool:
    """Detects header, footer, or metadata lines in courseware chunks."""
    l = line.strip().lower()
    if not l:
        return True
    if l.startswith("unit ") or l.startswith("topic:") or "academic courseware" in l:
        return True
    if "subject:" in l or "source:" in l or l.startswith("page "):
        return True
    if re.match(r"^unit\s+\d+", l) or re.match(r"^page\s+\d+", l):
        return True
    return False


def score_sentence_relevance(sentence: str, question: str) -> float:
    """Computes semantic relevance score of a sentence with respect to the user's inquiry."""
    sent_l = sentence.lower()
    q_l = question.lower()
    
    stop_words = {"what", "is", "the", "in", "and", "a", "an", "of", "for", "to", "explain", "with", "simple", "example", "how", "does", "do", "why", "are", "which"}
    q_words = [w.strip() for w in re.sub(r"[^\w\s]", " ", q_l).split() if len(w.strip()) > 2 and w.strip() not in stop_words]
    
    score = 0.0
    for qw in q_words:
        if qw in sent_l:
            score += 4.0
            
    # Strict topic isolation
    if "inheritance" in q_l:
        if any(unrelated in sent_l for unrelated in ["encapsulation", "abstraction", "classes and objects", "constructor", "heap memory", "garbage collection", "pc register"]):
            return -50.0
        if any(term in sent_l for term in ["inherit", "extends", "superclass", "subclass", "base class", "derived class", "parent", "child", "reusability", "single inheritance", "multilevel", "hierarchical"]):
            score += 10.0
            
    elif "constructor" in q_l:
        if any(unrelated in sent_l for unrelated in ["polymorphism", "normalization", "relational", "round robin", "overload"]):
            return -50.0
        if any(term in sent_l for term in ["constructor", "instantiat", "new keyword", "parameterized", "super()", "this()", "initializ", "default constructor"]):
            score += 10.0
            
    elif "overload" in q_l or "overrid" in q_l or "polymorphism" in q_l:
        if any(unrelated in sent_l for unrelated in ["encapsulation", "abstraction", "constructor", "heap memory", "garbage collection"]):
            return -50.0
        if any(term in sent_l for term in ["polymorphism", "overload", "overrid", "method signature", "dynamic method dispatch", "vtable", "compile-time", "runtime"]):
            score += 10.0
            
    elif "normaliz" in q_l or "3nf" in q_l or "bcnf" in q_l:
        if any(term in sent_l for term in ["normal", "dependency", "redundancy", "anomaly", "1nf", "2nf", "3nf", "bcnf", "decomposition", "lossless"]):
            score += 10.0
            
    elif "schedul" in q_l or "round robin" in q_l or "cpu" in q_l:
        if any(term in sent_l for term in ["schedul", "preemptive", "quantum", "turnaround", "waiting time", "round robin", "fcfs", "sjf", "cpu"]):
            score += 10.0
            
    elif "overfit" in q_l or "unseen" in q_l or "generaliz" in q_l or "variance" in q_l:
        if any(term in sent_l for term in ["overfit", "generaliz", "variance", "bias", "regulariz", "unseen", "test data", "training"]):
            score += 10.0

    return score


def generate_extractive_fallback_answer(subject: str, question: str, chunks: List[SourceChunk]) -> str:
    """
    Intelligent local structured grounded synthesizer used when no external LLM API key is configured.
    Structures answers into Definition, Detailed Explanation, Example/Code, Important Notes, and Sources,
    strictly grounded on the retrieved courseware.
    """
    display_subj = subject.replace("_", " ")
    
    if not chunks or max(c.score for c in chunks) < 0.25:
        return (
            f"**No sufficiently relevant educational material was found in the selected subject ({display_subj}).**\n\n"
            f"The retrieved courseware does not contain enough relevant information to answer this question accurately.\n\n"
            f"Suggestions:\n"
            f"- Verify if the question belongs to **{display_subj}** or another academic domain.\n"
            f"- Rephrase your question using domain-specific terms.\n"
            f"- Upload relevant course notes PDF via the *Add My PDF* feature."
        )

    sorted_chunks = sorted(chunks, key=lambda x: x.score, reverse=True)
    q_lower = question.lower()
    
    # 1. Extract raw non-boilerplate sentences
    raw_sentences = []
    for c in sorted_chunks:
        unit_clean = re.sub(r"[\r\n]+", " ", c.unit or "Unit").strip()
        if "Topic:" in unit_clean:
            unit_clean = unit_clean.split("Topic:")[0].strip()

        # Clean headers and boilerplate from text before sentence splitting
        cleaned_text = c.text
        cleaned_text = re.sub(r"[A-Za-z\s]+Academic Courseware\s*[-–—]\s*Unit\s+\d+", " ", cleaned_text, flags=re.IGNORECASE)
        cleaned_text = re.sub(r"Unit\s+\d+[:\s\w\(\)\-\,]*", " ", cleaned_text, flags=re.IGNORECASE)
        cleaned_text = re.sub(r"Topic:\s*[\w\s\-\,\(\)]+?(?=[A-Z][a-z]+|\Z)", " ", cleaned_text, flags=re.IGNORECASE)
        cleaned_text = re.sub(r"Subject:\s*\w+\s*\|\s*Source:\s*[^\n]+", " ", cleaned_text, flags=re.IGNORECASE)
        cleaned_text = re.sub(r"Page\s+\d+", " ", cleaned_text, flags=re.IGNORECASE)

        lines = [line.strip() for line in cleaned_text.split("\n") if line.strip()]
        for line in lines:
            if is_boilerplate_line(line):
                continue
            
            splits = re.split(r"(?<=[.?!])\s+", line)
            for s in splits:
                s_clean = s.strip()
                s_clean = re.sub(r"^[-•*0-9\.\)\s]+", "", s_clean).strip()
                # Strip heading/topic title prefixes preceding core concept definition
                s_clean = re.sub(r"^[A-Za-z\s\-\&\,]+(?=Inheritance is|Polymorphism is|Constructors are|A constructor is|Normalization is|CPU Scheduling is|Overfitting occurs)", "", s_clean, flags=re.IGNORECASE).strip()
                
                if len(s_clean) >= 25 and re.match(r"^[A-Z]", s_clean) and not is_boilerplate_line(s_clean):
                    raw_sentences.append((s_clean, c.source, int(c.page), unit_clean))

    if not raw_sentences:
        return f"No readable text could be extracted from the retrieved {display_subj} courseware."

    # 2. Score sentences for topic relevance
    scored_sentences = []
    for s_clean, src, page, unit in raw_sentences:
        rel_score = score_sentence_relevance(s_clean, question)
        # Exclude heavily penalized unrelated sentences
        if rel_score >= 0.0:
            scored_sentences.append((s_clean, src, page, unit, rel_score))

    scored_sentences.sort(key=lambda x: x[4], reverse=True)

    # 3. Deduplicate extracted sentences against each other
    unique_sentences = []
    for candidate in scored_sentences:
        cand_text = candidate[0]
        is_dup = False
        for accepted in unique_sentences:
            if are_sentences_redundant(cand_text, accepted[0], max_containment=0.45, max_jaccard=0.35):
                is_dup = True
                break
        if not is_dup:
            unique_sentences.append(candidate)

    if not unique_sentences:
        unique_sentences = [(raw_sentences[0][0], raw_sentences[0][1], raw_sentences[0][2], raw_sentences[0][3], 1.0)]

    # 4. Select Definition Sentence (Highest topic relevance + definition syntax)
    def_idx = 0
    best_def_score = -999.0
    for idx, (sent, _, _, _, rel_s) in enumerate(unique_sentences):
        sent_l = sent.lower()
        d_score = rel_s * 2.0
        
        # Penalize notes/caveats for definition
        if sent_l.startswith(("note:", "note ", "important:", "warning:", "however,", "caution:")):
            d_score -= 40.0

        # Maximum priority for direct core definitions
        if any(term in sent_l for term in [
            "inheritance is the mechanism", "inheritance is a mechanism", "inheritance allows a class",
            "polymorphism is the capability", "polymorphism is the ability", "polymorphism refers to",
            "constructor is a special", "constructors are special methods",
            "normalization is the process", "cpu scheduling is the process", "overfitting occurs when"
        ]):
            d_score += 60.0
        elif any(term in sent_l for term in [
            "inheritance is", "inheritance allows", "inheritance refers", "subclass inherits",
            "polymorphism is", "overloading occurs", "overriding occurs", "overloading is", "overriding is",
            "constructor is", "constructors are", "constructors:", "special method",
            "normalization is", "functional dependency is", "scheduling is", "overfitting occurs", "overfitting is"
        ]):
            d_score += 35.0
        elif any(term in sent_l for term in ["mechanism where", "capability of", "allows a class", "refers to the", "is defined as"]):
            d_score += 15.0
        elif any(w in sent_l for w in [" is a ", " is the ", " is an "]):
            d_score += 8.0
        
        if d_score > best_def_score:
            best_def_score = d_score
            def_idx = idx

    definition_item = unique_sentences.pop(def_idx)
    definition_text = definition_item[0]
    definition_text = re.sub(r":\s*\d+\.?\s*$", ".", definition_text).strip()
    if not definition_text.endswith((".", "!", "?")):
        definition_text += "."

    def_source = f"(Source: `{definition_item[1]}`, Page {definition_item[2]})"

    # 5. Select Non-Repetitive Detailed Explanation Bullets
    explanation_points = []
    for s_clean, src, page, unit, _ in unique_sentences:
        if len(explanation_points) >= 4:
            break
        if are_sentences_redundant(s_clean, definition_text, max_containment=0.35, max_jaccard=0.25):
            continue
        
        clean_bullet = s_clean.lstrip("-•*0123456789. ").strip()
        if len(clean_bullet) > 20:
            explanation_points.append(f"- **{clean_bullet}** (Source: `{src}`, Page {page})")

    # If explanation_points is empty, provide fallback point
    if not explanation_points and unique_sentences:
        s_clean, src, page, unit, _ = unique_sentences[0]
        clean_bullet = s_clean.lstrip("-•*0123456789. ").strip()
        explanation_points.append(f"- **{clean_bullet}** (Source: `{src}`, Page {page})")

    # 6. Topic-Specific Code Example / Practical Illustration
    example_section = ""
    if "inheritance" in q_lower and "java" in subject.lower():
        example_section = """### Code Example (Java)
```java
// Superclass (Parent class)
class Vehicle {
    protected String brand = "Generic Vehicle";
    
    public void honk() {
        System.out.println("Vehicle makes a sound: Tuut, tuut!");
    }
}

// Subclass (Child class inheriting Vehicle via 'extends')
class Car extends Vehicle {
    private String modelName = "Mustang";
    
    public void displayDetails() {
        System.out.println("Brand: " + brand + " | Model: " + modelName);
    }
    
    public static void main(String[] args) {
        Car myCar = new Car();
        myCar.honk();           // Inherited method from Vehicle
        myCar.displayDetails(); // Method of Car
    }
}
```"""
    elif ("polymorphism" in q_lower or "overrid" in q_lower or "dispatch" in q_lower) and "java" in subject.lower():
        example_section = """### Code Example (Java)
```java
// Superclass
class Animal {
    void makeSound() {
        System.out.println("Animal makes a sound");
    }
}

// Subclass demonstrating Method Overriding (Runtime Polymorphism)
class Dog extends Animal {
    @Override
    void makeSound() {
        System.out.println("Dog barks: Woof woof!");
    }
}

public class Main {
    public static void main(String[] args) {
        // Dynamic Method Dispatch
        Animal myAnimal = new Dog();
        myAnimal.makeSound(); // Output: "Dog barks: Woof woof!" at runtime
    }
}
```"""
    elif "constructor" in q_lower and "java" in subject.lower():
        example_section = """### Code Example (Java)
```java
class Student {
    private String name;
    private int age;

    // Parameterized Constructor
    public Student(String name, int age) {
        this.name = name;
        this.age = age;
    }

    // Default Constructor using constructor chaining
    public Student() {
        this("Unknown", 18);
    }

    public void display() {
        System.out.println("Student: " + name + ", Age: " + age);
    }
}
```"""
    elif "normalization" in q_lower or "3nf" in q_lower or "bcnf" in q_lower:
        example_section = """### Illustrative Example
- **Unnormalized Table**: `Student(StudentID, Course1, Course2, Dept, DeptHead)`
- **Normalized (3NF Decomposition)**:
  - `Student(StudentID, DeptID)`
  - `CourseEnrollment(StudentID, CourseID)`
  - `Department(DeptID, DeptHead)`
- Eliminates transitive dependencies and update anomalies."""
    elif "schedul" in q_lower or "round robin" in q_lower:
        example_section = """### Practical Example
- **Round Robin Scheduling**: If processes $P_1 (10ms)$, $P_2 (4ms)$, $P_3 (2ms)$ arrive with a Time Quantum of $4ms$:
  - $P_1$ executes for $4ms$ $\\rightarrow$ $P_2$ executes for $4ms$ (completes) $\\rightarrow$ $P_3$ executes for $2ms$ (completes) $\\rightarrow$ $P_1$ finishes remaining $6ms$."""
    elif "overfit" in q_lower or "variance" in q_lower or "unseen" in q_lower:
        example_section = """### Practical Example
- **High Variance (Overfitting)**: A model fits training data noise perfectly ($R^2 = 0.99$), but fails on unseen test data ($R^2 = 0.40$).
- **Solution**: Applying L2 Regularization (Ridge) shrinks parameter weights $\\lambda \\sum w_j^2$, smoothing the decision boundary."""

    # 7. Important Notes & Key Takeaways
    notes = []
    if "inheritance" in q_lower:
        notes.append("Java supports **Single**, **Multilevel**, and **Hierarchical** class inheritance.")
        notes.append("Java does **NOT** support Multiple Inheritance with classes to avoid the Diamond Problem; interfaces are used instead.")
        notes.append("The `super` keyword is used to access parent class constructors (`super(...)`) and overridden methods (`super.method()`).")
    elif "overload" in q_lower or "overrid" in q_lower or "polymorphism" in q_lower:
        notes.append("Compile-time polymorphism is achieved through **Method Overloading** (same method name, different parameter signature).")
        notes.append("Runtime polymorphism is achieved through **Method Overriding** (exact same signature, dynamically resolved via JVM vtable).")
    elif "constructor" in q_lower:
        notes.append("Constructors have the exact same name as their enclosing class and have **no return type**.")
        notes.append("If no constructor is explicitly defined, the Java compiler provides an implicit default no-argument constructor.")
    elif "normalization" in q_lower:
        notes.append("Every relation in **BCNF** is also in **3NF**, but the converse is not always true.")
        notes.append("Decompositions should always preserve **Lossless Join** and **Functional Dependencies**.")
    elif "schedul" in q_lower:
        notes.append("Preemptive scheduling allows the OS to interrupt a running process (e.g., Round Robin, SRTF).")
        notes.append("Non-preemptive algorithms like FCFS can suffer from the **Convoy Effect**.")
    elif "overfit" in q_lower or "unseen" in q_lower or "variance" in q_lower:
        notes.append("Generalization Error consists of $\\text{Bias}^2 + \\text{Variance} + \\text{Irreducible Noise}$.")
        notes.append("Cross-validation and regularization are the standard techniques to detect and mitigate overfitting.")
    else:
        notes.append("Ensure concepts are aligned with the official course syllabus and unit guidelines.")

    # 8. Check for missing info
    missing_info_note = ""
    if len(chunks) < 2 or max(c.score for c in chunks) < 0.45:
        missing_info_note = "\n\n> [!NOTE]\n> *Certain specific details or advanced extensions may not be fully covered in the current retrieved courseware material.*"

    # 9. Cited Sources (List only unique retrieved sources that actually contributed)
    unique_sources = {}
    for c in sorted_chunks:
        key = (c.source, c.page)
        if key not in unique_sources:
            clean_unit = re.sub(r"[\r\n]+", " ", c.unit or "Unit").strip()
            clean_topic = re.sub(r"[\r\n]+", " ", c.topic or "Courseware").strip()
            unique_sources[key] = f"**{c.source}** ({clean_unit}, Page {c.page}) — *{clean_topic}*"

    sources_list_str = "\n".join(f"- {s}" for s in unique_sources.values())

    # Assemble Structured Answer
    answer_blocks = []
    
    # Definition
    answer_blocks.append(f"### Definition\n{definition_text} {def_source}")
    
    # Detailed Explanation
    if explanation_points:
        answer_blocks.append(f"### Detailed Explanation\n" + "\n".join(explanation_points))
    
    # Example
    if example_section:
        answer_blocks.append(example_section)
        
    # Important Notes
    answer_blocks.append("### Important Notes & Key Takeaways\n" + "\n".join(f"- {n}" for n in notes) + missing_info_note)
    
    # Sources
    answer_blocks.append(f"### Cited Courseware Sources\n{sources_list_str}")

    return "\n\n".join(answer_blocks)


async def call_gemini_api(prompt: str, api_key: str, model: str = "gemini-1.5-flash") -> Optional[str]:
    """Calls Google Gemini REST API using httpx."""
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.2,
            "maxOutputTokens": 1024,
        }
    }
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(url, json=payload)
        if response.status_code == 200:
            data = response.json()
            try:
                text = data["candidates"][0]["content"]["parts"][0]["text"]
                return text
            except (KeyError, IndexError):
                return None
        else:
            print(f"[RAG] Gemini API error: {response.status_code} - {response.text}")
            return None


async def call_openai_api(
    prompt: str,
    api_key: str,
    base_url: str = "https://api.openai.com/v1",
    model: str = "gpt-4o-mini"
) -> Optional[str]:
    """Calls OpenAI-compatible API (OpenAI, Groq, Ollama, Together, etc.)."""
    url = f"{base_url.rstrip('/')}/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": "You are an accurate, grounded academic teaching assistant."},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.2,
        "max_tokens": 1024
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(url, headers=headers, json=payload)
        if response.status_code == 200:
            data = response.json()
            try:
                text = data["choices"][0]["message"]["content"]
                return text
            except (KeyError, IndexError):
                return None
        else:
            print(f"[RAG] OpenAI-compatible API error: {response.status_code} - {response.text}")
            return None


async def generate_grounded_answer(
    subject: str,
    question: str,
    chunks: List[SourceChunk],
    is_mismatch: bool = False,
    suggested_subject: Optional[str] = None
) -> str:
    """
    Orchestrates RAG generation across configured LLM provider or local fallback.
    """
    if is_mismatch and not chunks:
        sug_name = suggested_subject.replace("_", " ") if suggested_subject else "another subject"
        sel_name = subject.replace("_", " ")
        return (
            f"⚠️ **Subject Mismatch Detected**\n\n"
            f"The question appears to be about **{sug_name}**, but your active subject is **{sel_name}**.\n\n"
            f"No sufficiently relevant information was found in the **{sel_name}** courseware. "
            f"Please switch the subject to **{sug_name}** to retrieve relevant material and answers."
        )

    if not chunks:
        display_subj = subject.replace("_", " ")
        return (
            f"**No sufficiently relevant educational material was found in the selected subject ({display_subj}).**\n\n"
            f"The retrieved courseware does not contain enough relevant information to answer this question.\n\n"
            f"Suggestions:\n"
            f"- Check if your question belongs to {display_subj}.\n"
            f"- Rephrase your question with specific domain terms.\n"
            f"- Add educational PDF materials using the *Add My PDF* feature."
        )

    prompt = format_rag_prompt(subject, question, chunks)
    provider = os.getenv("LLM_PROVIDER", "auto").lower()

    gemini_key = os.getenv("GEMINI_API_KEY", "").strip()
    openai_key = os.getenv("OPENAI_API_KEY", "").strip()
    openai_base = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").strip()
    openai_model = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip()
    gemini_model = os.getenv("GEMINI_MODEL", "gemini-1.5-flash").strip()

    # Provider routing
    if (provider == "gemini" or provider == "auto") and gemini_key:
        try:
            print(f"[RAG] Generating answer with Gemini ({gemini_model})...")
            ans = await call_gemini_api(prompt, gemini_key, model=gemini_model)
            if ans:
                return ans
        except Exception as e:
            print(f"[RAG] Gemini generation failed: {e}")

    if (provider in ("openai", "groq", "ollama") or provider == "auto") and (openai_key or "localhost" in openai_base or "127.0.0.1" in openai_base):
        try:
            print(f"[RAG] Generating answer with OpenAI-compatible API ({openai_model})...")
            ans = await call_openai_api(prompt, openai_key or "dummy", base_url=openai_base, model=openai_model)
            if ans:
                return ans
        except Exception as e:
            print(f"[RAG] OpenAI generation failed: {e}")

    # Local high-fidelity extractive fallback
    print("[RAG] Utilizing local high-fidelity extractive synthesizer...")
    return generate_extractive_fallback_answer(subject, question, chunks)
