import os
import shutil
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.core.deps import get_current_user
from app.core.config import settings
from app.models.models import User, Document
from app.schemas.schemas import DocumentOut, DocumentSearchResponse, DocumentSearchResult
from app.services import rag_service

router = APIRouter(prefix="/documents", tags=["Document Intelligence RAG"])

@router.post("/upload", response_model=DocumentOut)
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    filename = file.filename
    ext = os.path.splitext(filename)[1].lower()

    if ext not in [".pdf", ".docx", ".txt", ".md"]:
        raise HTTPException(status_code=400, detail="Unsupported file format. Please upload PDF, DOCX, TXT, or MD files.")

    # Save to uploads directory
    saved_path = settings.UPLOADS_DIR / f"{current_user.id}_{filename}"
    with open(saved_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    file_size = saved_path.stat().st_size

    # Ingest document, extract text, chunk, and save in DB
    try:
        doc = rag_service.process_and_store_document(
            db=db,
            user_id=current_user.id,
            filename=filename,
            file_path=str(saved_path),
            file_type=ext.replace('.', ''),
            file_size=file_size
        )
        return doc
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process document: {str(e)}")

@router.get("/", response_model=List[DocumentOut])
def list_documents(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(Document).filter(Document.user_id == current_user.id).order_by(Document.created_at.desc()).all()

@router.get("/search", response_model=DocumentSearchResponse)
def search_documents(q: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    raw_results = rag_service.search_documents(db, current_user.id, q, top_k=5)
    formatted = [
        DocumentSearchResult(
            document_id=r["document_id"],
            filename=r["filename"],
            chunk_index=r["chunk_index"],
            content=r["content"],
            score=r["score"]
        ) for r in raw_results
    ]
    return DocumentSearchResponse(query=q, results=formatted)

@router.delete("/{document_id}")
def delete_document(document_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    doc = db.query(Document).filter(Document.id == document_id, Document.user_id == current_user.id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    
    if os.path.exists(doc.file_path):
        try:
            os.remove(doc.file_path)
        except Exception:
            pass

    db.delete(doc)
    db.commit()
    return {"message": "Document deleted successfully"}
