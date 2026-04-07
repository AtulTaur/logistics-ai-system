"""
Logistics AI System - Main Application
POC for document Q&A with RAG, guardrails, and structured extraction
"""
import os
import json
import uuid
from typing import Optional, Dict, Any, List
from datetime import datetime
from pathlib import Path

from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from document_processor import DocumentProcessor
from vector_store import VectorStoreManager
from rag_pipeline import RAGPipeline
from structured_extractor import StructuredExtractor

# Initialize FastAPI app
app = FastAPI(
    title="Logistics AI System",
    description="AI-powered document Q&A for Transportation Management",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global state
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

# Document storage (in production, use a database)
document_store: Dict[str, Dict[str, Any]] = {}

# Initialize components
doc_processor = DocumentProcessor()
vector_manager = VectorStoreManager()
rag_pipeline = RAGPipeline(vector_manager)
structured_extractor = StructuredExtractor()


# Pydantic Models
class QuestionRequest(BaseModel):
    document_id: str = Field(..., description="ID of uploaded document")
    question: str = Field(..., description="User question")
    confidence_threshold: float = Field(0.5, description="Minimum confidence threshold")


class AnswerResponse(BaseModel):
    answer: str
    sources: List[Dict[str, Any]]
    confidence: float
    metadata: Dict[str, Any]


class ExtractionRequest(BaseModel):
    document_id: str = Field(..., description="ID of uploaded document")


class ShipmentData(BaseModel):
    shipment_id: Optional[str] = None
    shipper: Optional[str] = None
    consignee: Optional[str] = None
    pickup_datetime: Optional[str] = None
    delivery_datetime: Optional[str] = None
    equipment_type: Optional[str] = None
    mode: Optional[str] = None
    rate: Optional[str] = None
    currency: Optional[str] = None
    weight: Optional[str] = None
    carrier_name: Optional[str] = None


# Health check
@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "Logistics AI System",
        "version": "1.0.0",
        "documents_loaded": len(document_store)
    }


@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    """
    Upload and process a logistics document
    
    Supported formats: PDF, DOCX, TXT
    
    Returns:
        document_id: Unique identifier for the document
        filename: Original filename
        chunks_created: Number of text chunks
        status: Processing status
    """
    try:
        # Validate file type
        allowed_extensions = ['.pdf', '.docx', '.txt']
        file_ext = Path(file.filename).suffix.lower()
        
        if file_ext not in allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file type. Allowed: {', '.join(allowed_extensions)}"
            )
        
        # Generate unique document ID
        doc_id = str(uuid.uuid4())
        
        # Save uploaded file
        file_path = UPLOAD_DIR / f"{doc_id}_{file.filename}"
        content = await file.read()
        
        with open(file_path, "wb") as f:
            f.write(content)
        
        # Process document
        print(f"Processing document: {file.filename}")
        extracted_text = doc_processor.extract_text(str(file_path))
        
        if not extracted_text or len(extracted_text.strip()) < 10:
            raise HTTPException(
                status_code=400,
                detail="Could not extract text from document or document is too short"
            )
        
        # Chunk text intelligently
        chunks = doc_processor.chunk_text(extracted_text)
        print(f"Created {len(chunks)} chunks")
        
        # Create embeddings and store in vector index
        vector_manager.add_document(doc_id, chunks)
        
        # Store document metadata
        document_store[doc_id] = {
            "id": doc_id,
            "filename": file.filename,
            "file_path": str(file_path),
            "upload_time": datetime.now().isoformat(),
            "text": extracted_text,
            "chunks": chunks,
            "chunk_count": len(chunks)
        }
        
        return JSONResponse({
            "document_id": doc_id,
            "filename": file.filename,
            "chunks_created": len(chunks),
            "text_length": len(extracted_text),
            "status": "success"
        })
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing document: {str(e)}")


@app.post("/ask", response_model=AnswerResponse)
async def ask_question(request: QuestionRequest):
    """
    Ask a question about an uploaded document
    
    Uses RAG to retrieve relevant context and generate answer with confidence score.
    Implements guardrails to prevent hallucination.
    
    Returns:
        answer: Generated answer
        sources: Supporting text chunks from document
        confidence: Confidence score (0-1)
        metadata: Additional information about the response
    """
    try:
        # Validate document exists
        if request.document_id not in document_store:
            raise HTTPException(status_code=404, detail="Document not found")
        
        doc_info = document_store[request.document_id]
        
        # Use RAG pipeline to answer question
        result = rag_pipeline.answer_question(
            document_id=request.document_id,
            question=request.question,
            confidence_threshold=request.confidence_threshold
        )
        
        # Apply guardrails
        if result["confidence"] < request.confidence_threshold:
            return AnswerResponse(
                answer="I cannot answer this question with sufficient confidence. The information may not be present in the document or the question is ambiguous.",
                sources=result["sources"],
                confidence=result["confidence"],
                metadata={
                    "guardrail_triggered": "low_confidence",
                    "threshold": request.confidence_threshold,
                    "document": doc_info["filename"]
                }
            )
        
        if not result["sources"]:
            return AnswerResponse(
                answer="Not found in document. I could not locate relevant information to answer this question.",
                sources=[],
                confidence=0.0,
                metadata={
                    "guardrail_triggered": "no_relevant_context",
                    "document": doc_info["filename"]
                }
            )
        
        return AnswerResponse(
            answer=result["answer"],
            sources=result["sources"],
            confidence=result["confidence"],
            metadata={
                "document": doc_info["filename"],
                "retrieval_method": "semantic_search",
                "chunks_retrieved": len(result["sources"])
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error answering question: {str(e)}")


@app.post("/extract", response_model=ShipmentData)
async def extract_structured_data(request: ExtractionRequest):
    """
    Extract structured shipment data from document
    
    Extracts predefined fields:
    - shipment_id, shipper, consignee
    - pickup_datetime, delivery_datetime
    - equipment_type, mode, rate, currency
    - weight, carrier_name
    
    Returns JSON with null values for missing fields
    """
    try:
        # Validate document exists
        if request.document_id not in document_store:
            raise HTTPException(status_code=404, detail="Document not found")
        
        doc_info = document_store[request.document_id]
        
        # Extract structured data
        extracted_data = structured_extractor.extract_shipment_data(
            text=doc_info["text"],
            document_id=request.document_id
        )
        
        return ShipmentData(**extracted_data)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error extracting data: {str(e)}")


@app.get("/documents")
async def list_documents():
    """List all uploaded documents"""
    return {
        "count": len(document_store),
        "documents": [
            {
                "id": doc["id"],
                "filename": doc["filename"],
                "upload_time": doc["upload_time"],
                "chunks": doc["chunk_count"]
            }
            for doc in document_store.values()
        ]
    }


@app.delete("/documents/{document_id}")
async def delete_document(document_id: str):
    """Delete a document and its vector embeddings"""
    if document_id not in document_store:
        raise HTTPException(status_code=404, detail="Document not found")
    
    # Remove from vector store
    vector_manager.remove_document(document_id)
    
    # Remove file
    doc_info = document_store[document_id]
    file_path = Path(doc_info["file_path"])
    if file_path.exists():
        file_path.unlink()
    
    # Remove from store
    del document_store[document_id]
    
    return {"status": "deleted", "document_id": document_id}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8009)
