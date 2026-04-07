# 🏗️ System Architecture & Design

## Overview

The Logistics AI System is a production-ready POC that demonstrates enterprise-grade document intelligence for Transportation Management Systems (TMS). It combines retrieval-augmented generation (RAG), confidence scoring, and structured extraction to provide reliable, grounded answers from logistics documents.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                         User Interface                          │
│                    (React - frontend.html)                      │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────────────────┐│
│  │   Upload     │ │  Q&A Chat    │ │  Structured Extraction   ││
│  │   Documents  │ │  Interface   │ │       Interface          ││
│  └──────────────┘ └──────────────┘ └──────────────────────────┘│
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ REST API (HTTP/JSON)
                              │
┌─────────────────────────────▼─────────────────────────────────┐
│                      FastAPI Backend                          │
│                         (main.py)                             │
├───────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │              Document Processor                         │ │
│  │            (document_processor.py)                      │ │
│  ├─────────────────────────────────────────────────────────┤ │
│  │ • PDF Parsing (PyPDF2)                                  │ │
│  │ • DOCX Parsing (python-docx)                            │ │
│  │ • TXT Reading                                           │ │
│  │ • Intelligent Chunking (semantic boundaries)            │ │
│  │ • Context Preservation (chunk overlap)                  │ │
│  └─────────────────────────────────────────────────────────┘ │
│                                                               │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │            Vector Store Manager                         │ │
│  │              (vector_store.py)                          │ │
│  ├─────────────────────────────────────────────────────────┤ │
│  │ • Sentence Transformers (all-MiniLM-L6-v2)              │ │
│  │ • FAISS Vector Index (L2 similarity)                    │ │
│  │ • Metadata Management                                   │ │
│  │ • Semantic Search                                       │ │
│  │ • Chunk Agreement Scoring                               │ │
│  └─────────────────────────────────────────────────────────┘ │
│                                                               │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │                RAG Pipeline                             │ │
│  │              (rag_pipeline.py)                          │ │
│  ├─────────────────────────────────────────────────────────┤ │
│  │ • Context Retrieval (top-k semantic search)             │ │
│  │ • Claude Sonnet 4 Integration                           │ │
│  │ • Multi-factor Confidence Scoring                       │ │
│  │ • Guardrail Implementation                              │ │
│  │ • Source Attribution                                    │ │
│  └─────────────────────────────────────────────────────────┘ │
│                                                               │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │           Structured Extractor                          │ │
│  │          (structured_extractor.py)                      │ │
│  ├─────────────────────────────────────────────────────────┤ │
│  │ • Regex Pattern Matching                                │ │
│  │ • Claude-powered Extraction                             │ │
│  │ • JSON Schema Validation                                │ │
│  │ • Field-specific Parsing                                │ │
│  └─────────────────────────────────────────────────────────┘ │
│                                                               │
└───────────────────────────────────────────────────────────────┘
                              │
                              │
                    ┌─────────┴─────────┐
                    │                   │
            ┌───────▼───────┐   ┌──────▼──────┐
            │  Anthropic    │   │   Local     │
            │  Claude API   │   │   Storage   │
            │  (Sonnet 4)   │   │  (uploads/) │
            └───────────────┘   └─────────────┘
```

## Component Details

### 1. Document Processor

**Responsibilities:**
- Extract text from multiple formats (PDF, DOCX, TXT)
- Chunk documents intelligently while preserving context
- Handle edge cases (tables, multi-column layouts)

**Key Features:**
- **Smart Chunking**: Splits on paragraph boundaries, not arbitrary character counts
- **Overlap Strategy**: 100-character overlap between chunks preserves context
- **Section Detection**: Identifies common logistics sections (shipper, rates, etc.)

**Technology:**
- PyPDF2 for PDF text extraction
- python-docx for DOCX parsing
- Regex for text normalization

### 2. Vector Store Manager

**Responsibilities:**
- Generate embeddings for document chunks
- Store and index embeddings efficiently
- Perform semantic similarity search
- Calculate inter-chunk agreement

**Key Features:**
- **Embedding Model**: all-MiniLM-L6-v2 (384 dimensions, fast, good quality)
- **FAISS Index**: L2 distance for similarity (CPU-optimized)
- **Document Isolation**: Searches only within specific documents
- **Agreement Scoring**: Measures semantic consistency across retrieved chunks

**Technology:**
- sentence-transformers for embeddings
- FAISS for vector similarity search
- NumPy for vector operations

### 3. RAG Pipeline

**Responsibilities:**
- Retrieve relevant context for questions
- Generate accurate, grounded answers
- Calculate multi-factor confidence scores
- Apply hallucination guardrails

**Key Features:**

**Retrieval Confidence (60% weight):**
- Top chunk similarity score
- Agreement between retrieved chunks
- Number of relevant chunks (optimal: 2-3)

**Answer Confidence (40% weight):**
- Answer length and detail
- Uncertainty phrase detection
- Context overlap analysis
- Hedging language penalty

**Guardrails:**
1. **Low Confidence Rejection**: Refuses answers below threshold
2. **Missing Context Detection**: Returns "Not found" when appropriate
3. **Strict Prompting**: LLM instructed to only use provided context
4. **Source Citation**: All answers linked to specific chunks

**Technology:**
- Claude Sonnet 4 via Anthropic API
- Custom confidence scoring algorithms
- Heuristic-based guardrails

### 4. Structured Extractor

**Responsibilities:**
- Extract predefined shipment fields
- Handle missing or ambiguous data
- Return standardized JSON output

**Key Features:**
- **Dual Strategy**: Regex patterns + Claude extraction
- **Field Validation**: Type checking for rates, dates, IDs
- **Graceful Degradation**: Returns null for missing fields
- **Context Aware**: Uses full document for extraction

**Extracted Fields:**
```json
{
  "shipment_id": "string",
  "shipper": "string",
  "consignee": "string",
  "pickup_datetime": "string",
  "delivery_datetime": "string",
  "equipment_type": "string",
  "mode": "string",
  "rate": "string",
  "currency": "string",
  "weight": "string",
  "carrier_name": "string"
}
```

**Technology:**
- Regex for pattern matching
- Claude Sonnet 4 for intelligent extraction
- JSON schema validation

## Data Flow

### Upload Flow
```
1. User uploads file (PDF/DOCX/TXT)
2. Backend saves to uploads/ directory
3. DocumentProcessor extracts text
4. DocumentProcessor chunks text (500 chars, 100 overlap)
5. VectorStoreManager generates embeddings
6. Embeddings indexed in FAISS
7. Metadata stored in memory (doc_id → chunks)
8. Return upload confirmation with chunk count
```

### Question Flow
```
1. User asks question about document
2. VectorStoreManager embeds question
3. FAISS searches for top-k similar chunks (k=5)
4. Calculate retrieval confidence
5. If confidence < threshold → reject
6. Prepare context from retrieved chunks
7. Send to Claude with strict prompt
8. Claude generates grounded answer
9. Calculate answer confidence
10. Combine confidence scores
11. Return answer + sources + confidence
```

### Extraction Flow
```
1. User requests structured extraction
2. Run regex patterns on full text
3. Send text to Claude with schema
4. Claude extracts fields → JSON
5. Merge regex + Claude results
6. Validate extracted data
7. Return JSON with nulls for missing fields
```

## Confidence Scoring Formula

```python
retrieval_confidence = (
    top_similarity * 0.6 +
    chunk_agreement * 0.3 +
    chunk_factor * 0.1
)

answer_confidence = (
    length_factor * 0.3 +
    overlap_factor * 0.5 +
    (1.0 - hedge_penalty) * 0.2
)

final_confidence = (
    retrieval_confidence * 0.6 +
    answer_confidence * 0.4
)
```

## Guardrail Logic

```python
# Guardrail 1: No relevant chunks
if not retrieved_chunks:
    return "Not found in document", confidence=0.0

# Guardrail 2: Low retrieval confidence
if retrieval_confidence < threshold:
    return "Insufficient relevant information", confidence=low

# Guardrail 3: Uncertainty in answer
if "not found" in answer.lower():
    return answer, confidence=0.3

# Guardrail 4: Final confidence check
if final_confidence < threshold:
    return "Cannot answer with sufficient confidence"
```

## Performance Characteristics

| Operation | Time | Notes |
|-----------|------|-------|
| Document Upload | 1-3s | Depends on file size |
| Embedding Generation | ~0.5s | Per chunk, parallelized |
| Question Answering | 2-5s | Includes API latency |
| Structured Extraction | 3-7s | Full document processing |
| Semantic Search | <100ms | FAISS optimization |

## Scalability Considerations

**Current POC Limitations:**
- In-memory document storage
- Single-threaded processing
- No persistence between restarts
- Local file storage

**Production Recommendations:**
1. **Database**: PostgreSQL for document metadata
2. **Vector DB**: Pinecone/Weaviate for embeddings
3. **Cache**: Redis for frequent queries
4. **Queue**: Celery for async processing
5. **Storage**: S3/GCS for files
6. **Monitoring**: Prometheus + Grafana

## Security Considerations

1. **API Key Management**: Environment variables only
2. **Input Validation**: File type and size limits
3. **Data Privacy**: Documents stored locally
4. **Rate Limiting**: Should be added for production
5. **Authentication**: Currently none (add JWT/OAuth)

## Technology Choices Rationale

| Technology | Why Chosen | Alternatives |
|------------|------------|--------------|
| FastAPI | Fast, async, auto-docs | Flask, Django |
| Claude Sonnet 4 | Best open-access LLM for accuracy | GPT-4, Llama 3 |
| all-MiniLM-L6-v2 | Fast, good quality, small | BGE, E5 |
| FAISS | Fast, proven, CPU-friendly | Annoy, Hnswlib |
| React (vanilla) | No build step, simple | Vue, Svelte |

## Deployment Options

### Option 1: Local Development
```bash
python main.py
# Access: http://localhost:8000
```

### Option 2: Docker
```bash
docker-compose up -d
# Access: http://localhost:8000
```

### Option 3: Cloud (AWS)
```
EC2 instance + Docker
ALB for load balancing
RDS for database
S3 for file storage
CloudWatch for monitoring
```

## Testing Strategy

1. **Unit Tests**: Each module tested independently
2. **Integration Tests**: Full API workflow tests
3. **Confidence Tests**: Validate scoring accuracy
4. **Guardrail Tests**: Verify hallucination prevention
5. **Performance Tests**: Load testing with ab/wrk

## Future Enhancements

1. **Multi-document Q&A**: Query across multiple documents
2. **Conversation History**: Remember previous questions
3. **Advanced Extraction**: Custom field templates
4. **Batch Processing**: Upload multiple documents
5. **Export Features**: Generate reports from extractions
6. **Webhooks**: Notify external systems
7. **Analytics Dashboard**: Usage metrics and insights
8. **Fine-tuning**: Domain-specific model training

---

**Version**: 1.0.0  
**Last Updated**: 2024-04-02  
**Architecture Status**: Production-ready POC
