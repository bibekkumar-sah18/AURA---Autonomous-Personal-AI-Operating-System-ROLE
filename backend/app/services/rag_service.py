import os
import math
import re
from pathlib import Path
from typing import List, Dict, Any, Tuple
from sqlalchemy.orm import Session
from app.models.models import Document, DocumentChunk
from app.core.config import settings

# PDF & DOCX imports
try:
    import pypdf
except ImportError:
    pypdf = None

try:
    import docx
except ImportError:
    docx = None

def extract_text_from_file(file_path: str, file_type: str) -> str:
    path = Path(file_path)
    file_type_lower = file_type.lower().strip('.')

    if file_type_lower in ["txt", "md", "markdown"]:
        return path.read_text(encoding="utf-8", errors="ignore")

    elif file_type_lower == "pdf":
        if pypdf is None:
            raise RuntimeError("pypdf package is not installed.")
        reader = pypdf.PdfReader(str(path))
        text = ""
        for page in reader.pages:
            t = page.extract_text()
            if t:
                text += t + "\n"
        return text

    elif file_type_lower == "docx":
        if docx is None:
            raise RuntimeError("python-docx package is not installed.")
        doc = docx.Document(str(path))
        return "\n".join([p.text for p in doc.paragraphs if p.text])

    else:
        # Fallback to plain text reader
        return path.read_text(encoding="utf-8", errors="ignore")

def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
    cleaned_text = re.sub(r'\s+', ' ', text).strip()
    if not cleaned_text:
        return []

    chunks = []
    start = 0
    while start < len(cleaned_text):
        end = start + chunk_size
        chunk = cleaned_text[start:end]
        chunks.append(chunk)
        start += (chunk_size - overlap)
    return chunks

def tokenize(text: str) -> List[str]:
    return re.findall(r'\w+', text.lower())

def compute_tf_idf_vector(tokens: List[str], vocabulary: List[str]) -> List[float]:
    term_counts = {}
    for t in tokens:
        term_counts[t] = term_counts.get(t, 0) + 1
    
    total = len(tokens) or 1
    vector = []
    for word in vocabulary:
        vector.append(term_counts.get(word, 0) / total)
    return vector

def cosine_similarity(v1: List[float], v2: List[float]) -> float:
    dot = sum(a * b for a, b in zip(v1, v2))
    norm1 = math.sqrt(sum(a * a for a in v1))
    norm2 = math.sqrt(sum(b * b for b in v2))
    if norm1 == 0 or norm2 == 0:
        return 0.0
    return dot / (norm1 * norm2)

def process_and_store_document(db: Session, user_id: int, filename: str, file_path: str, file_type: str, file_size: int) -> Document:
    # 1. Extract text
    raw_text = extract_text_from_file(file_path, file_type)
    
    # 2. Chunk text
    text_chunks = chunk_text(raw_text)
    
    # 3. Create Document DB entry
    doc = Document(
        user_id=user_id,
        filename=filename,
        file_type=file_type,
        file_size=file_size,
        file_path=file_path,
        chunk_count=len(text_chunks)
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)
    
    # 4. Save Chunks
    for idx, content in enumerate(text_chunks):
        chunk_entry = DocumentChunk(
            document_id=doc.id,
            chunk_index=idx,
            content=content,
            embedding_json=None
        )
        db.add(chunk_entry)
    
    db.commit()
    return doc

def search_documents(db: Session, user_id: int, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
    # Retrieve all document chunks for user
    chunks = db.query(DocumentChunk).join(Document).filter(Document.user_id == user_id).all()
    if not chunks:
        return []

    query_tokens = tokenize(query)
    if not query_tokens:
        return []

    vocabulary = list(set(query_tokens))
    query_vec = compute_tf_idf_vector(query_tokens, vocabulary)

    scored_results = []
    for chunk in chunks:
        chunk_tokens = tokenize(chunk.content)
        chunk_vec = compute_tf_idf_vector(chunk_tokens, vocabulary)
        score = cosine_similarity(query_vec, chunk_vec)
        
        # Boost keyword exact matches
        if any(token in chunk.content.lower() for token in query_tokens):
            score += 0.2

        if score > 0.01:
            scored_results.append({
                "document_id": chunk.document_id,
                "filename": chunk.document.filename,
                "chunk_index": chunk.chunk_index,
                "content": chunk.content,
                "score": round(score, 4)
            })

    # Sort by relevance score
    scored_results.sort(key=lambda x: x["score"], reverse=True)
    return scored_results[:top_k]

def build_rag_context(db: Session, user_id: int, query: str) -> Tuple[str, List[Dict[str, Any]]]:
    results = search_documents(db, user_id, query, top_k=3)
    if not results:
        return "", []

    context_str = ""
    citations = []
    for r in results:
        context_str += f"[Source: {r['filename']} | Chunk {r['chunk_index']}]:\n\"{r['content']}\"\n\n"
        citations.append({
            "document_id": r["document_id"],
            "filename": r["filename"],
            "chunk_index": r["chunk_index"],
            "snippet": r["content"][:150] + "..."
        })

    return context_str.strip(), citations
