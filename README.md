# 🚚 Logistics AI System - POC

AI-powered document Q&A system for Transportation Management with RAG, confidence scoring, and structured extraction.

## 🎯 Overview

This POC demonstrates an AI assistant for logistics operations that can:
- Parse and understand logistics documents (PDF, DOCX, TXT)
- Answer natural language questions with high accuracy
- Provide confidence scores and source citations
- Apply guardrails to prevent hallucinations
- Extract structured shipment data automatically

## ✨ Features

### 1. Document Upload & Processing
- **Supported Formats**: PDF, DOCX, TXT
- **Intelligent Chunking**: Context-preserving text segmentation
- **Vector Embeddings**: Semantic search using sentence-transformers
- **FAISS Index**: Fast similarity search

### 2. Question Answering (RAG)
- **Retrieval-Augmented Generation** using Claude Sonnet 4
- **Confidence Scoring** based on:
  - Retrieval similarity scores
  - Chunk agreement analysis
  - Answer quality heuristics
- **Source Citations**: Shows supporting text from document
- **Grounded Responses**: Only answers from document context

### 3. Guardrails
- **Low Confidence Detection**: Refuses to answer if confidence < threshold
- **Context Validation**: Returns "Not found in document" when appropriate
- **Hallucination Prevention**: Strict prompting to avoid fabrication
- **Multi-factor Confidence**: Combines retrieval, answer quality, and coverage

### 4. Structured Extraction
Extracts predefined shipment fields:
- `shipment_id`, `shipper`, `consignee`
- `pickup_datetime`, `delivery_datetime`
- `equipment_type`, `mode`
- `rate`, `currency`, `weight`
- `carrier_name`

Returns JSON with null values for missing fields.

### 5. Web UI
- Clean, responsive interface
- Drag-and-drop file upload
- Real-time question answering
- Visual confidence indicators
- Source highlighting
- Structured data display

## 🛠️ Tech Stack

- **Backend**: FastAPI (Python)
- **LLM**: Ollama with Llama 3.1 / Mistral (FREE, open-source, no API key!)
- **Embeddings**: sentence-transformers (all-MiniLM-L6-v2)
- **Vector Store**: FAISS
- **Document Parsing**: PyPDF2, python-docx
- **Frontend**: React (vanilla, no build step)

## 📋 Prerequisites

- Python 3.8+
- Ollama installed ([Free download](https://ollama.ai/) - No API key needed!)
- 8GB RAM minimum (16GB recommended)
- 5GB disk space for models
- Internet connection for initial model download

## 🚀 Quick Start

### 1. Clone and Setup

```bash
# Navigate to project directory
cd logistics-ai-system

# Install dependencies
pip install -r requirements.txt
```

### 2. Install Ollama (FREE - No API Key!)

```bash
# macOS / Linux
curl -fsSL https://ollama.ai/install.sh | sh

# Windows: Download from https://ollama.ai/

# Pull the AI model (one-time, ~5GB)
ollama pull llama3.1
```

**Why Ollama?**
- ✅ 100% FREE - no API costs
- ✅ No API keys needed
- ✅ Privacy - runs locally
- ✅ No usage limits

See [OLLAMA_SETUP.md](OLLAMA_SETUP.md) for detailed instructions.

### 3. Configure Environment

```bash
# Copy environment template
cp .env.template .env

# Edit .env (optional - defaults work fine)
# Set OLLAMA_MODEL=llama3.1 (or mistral, phi3, etc.)
```

### 4. Start the Server

```bash
# Start FastAPI server
python main.py

# Server will run on http://localhost:8000
```

### 5. Open the UI

```bash
# Open frontend in browser
open frontend.html

# Or navigate to: file:///path/to/logistics-ai-system/frontend.html
```

1. **Upload a document**: Drag and drop a logistics PDF/DOCX
2. **Ask questions**: 
   - "What is the carrier rate?"
   - "When is pickup scheduled?"
   - "Who is the consignee?"
3. **View results**: See answer, confidence, and sources
4. **Extract data**: Click "Extract Shipment Data"

## 📡 API Endpoints

### POST /upload
Upload and process a document.

**Request:**
```bash
curl -X POST http://localhost:8000/upload \
  -F "file=@sample_bol.pdf"
```

**Response:**
```json
{
  "document_id": "abc-123",
  "filename": "sample_bol.pdf",
  "chunks_created": 12,
  "text_length": 4521,
  "status": "success"
}
```

### POST /ask
Ask a question about a document.

**Request:**
```bash
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{
    "document_id": "abc-123",
    "question": "What is the carrier rate?",
    "confidence_threshold": 0.5
  }'
```

**Response:**
```json
{
  "answer": "The carrier rate is $2,450.00 for the shipment.",
  "sources": [
    {
      "text": "Rate Confirmation: $2,450.00...",
      "similarity": 0.89,
      "chunk_index": 3
    }
  ],
  "confidence": 0.87,
  "metadata": {
    "document": "sample_bol.pdf",
    "retrieval_method": "semantic_search",
    "chunks_retrieved": 3
  }
}
```

### POST /extract
Extract structured shipment data.

**Request:**
```bash
curl -X POST http://localhost:8000/extract \
  -H "Content-Type: application/json" \
  -d '{
    "document_id": "abc-123"
  }'
```

**Response:**
```json
{
  "shipment_id": "SHIP-2024-001",
  "shipper": "Acme Manufacturing Inc",
  "consignee": "Beta Distribution Center",
  "pickup_datetime": "2024-01-15 08:00",
  "delivery_datetime": "2024-01-17 17:00",
  "equipment_type": "53' Dry Van",
  "mode": "Truck",
  "rate": "2450.00",
  "currency": "USD",
  "weight": "45000 lbs",
  "carrier_name": "Premium Freight Lines"
}
```

### GET /documents
List all uploaded documents.

### DELETE /documents/{document_id}
Delete a document and its embeddings.

## 🔧 Configuration

Edit `.env` to customize:

```env
# AI Model (choose one)
OLLAMA_MODEL=llama3.1    # Best quality (recommended)
# OLLAMA_MODEL=mistral   # Faster
# OLLAMA_MODEL=phi3      # Smallest, fastest
# OLLAMA_MODEL=qwen2     # Good for structured data

# Confidence threshold (0.0 - 1.0)
DEFAULT_CONFIDENCE_THRESHOLD=0.5

# Number of chunks to retrieve
TOP_K_CHUNKS=5

# Chunk size for text splitting
CHUNK_SIZE=500
CHUNK_OVERLAP=100

# Embedding model
EMBEDDING_MODEL=all-MiniLM-L6-v2
```

### Available Models

| Model | Size | Speed | Quality | Best For |
|-------|------|-------|---------|----------|
| llama3.1 | 4.7GB | Medium | ⭐⭐⭐⭐⭐ | General use (default) |
| mistral | 4.1GB | Fast | ⭐⭐⭐⭐ | Quick responses |
| phi3 | 2.3GB | Very Fast | ⭐⭐⭐ | Low resources |
| qwen2 | 4.4GB | Medium | ⭐⭐⭐⭐ | Structured extraction |

## 📊 Confidence Scoring

The system uses a multi-factor confidence score:

1. **Retrieval Confidence (60%)**
   - Top chunk similarity
   - Inter-chunk agreement
   - Number of relevant chunks

2. **Answer Confidence (40%)**
   - Answer length and detail
   - Uncertainty phrase detection
   - Context overlap

**Confidence Levels:**
- 🟢 **High (0.7+)**: Reliable answer
- 🟡 **Medium (0.5-0.7)**: Proceed with caution
- 🔴 **Low (<0.5)**: Answer rejected

## 🛡️ Guardrails

### 1. Low Confidence Rejection
```python
if confidence < threshold:
    return "I cannot answer this question with sufficient confidence."
```

### 2. Missing Context Detection
```python
if not retrieved_chunks:
    return "Not found in document."
```

### 3. Strict LLM Prompting
```
"Answer ONLY based on provided context.
If information not in context, say 'Not found in document'."
```

## 🧪 Testing

### Sample Questions
- "What is the shipment ID?"
- "Who is the carrier?"
- "What is the total rate?"
- "When is the pickup scheduled?"
- "What type of equipment is required?"

### Sample Documents
Test with typical logistics documents:
- Rate Confirmations
- Bills of Lading (BOL)
- Shipping Instructions
- Load Tenders
- Freight Invoices

## 🏗️ Architecture

```
┌─────────────┐
│   Frontend  │ (React UI)
│  HTML/JS    │
└─────┬───────┘
      │
      │ HTTP REST API
      │
┌─────▼──────────────────────────────┐
│        FastAPI Backend             │
├────────────────────────────────────┤
│  ┌──────────────────────────────┐  │
│  │  Document Processor          │  │
│  │  - PDF/DOCX/TXT parsing      │  │
│  │  - Intelligent chunking      │  │
│  └──────────────────────────────┘  │
│                                    │
│  ┌──────────────────────────────┐  │
│  │  Vector Store Manager        │  │
│  │  - Sentence transformers     │  │
│  │  - FAISS similarity search   │  │
│  └──────────────────────────────┘  │
│                                    │
│  ┌──────────────────────────────┐  │
│  │  RAG Pipeline                │  │
│  │  - Context retrieval         │  │
│  │  - Claude Sonnet 4           │  │
│  │  - Confidence scoring        │  │
│  └──────────────────────────────┘  │
│                                    │
│  ┌──────────────────────────────┐  │
│  │  Structured Extractor        │  │
│  │  - Field extraction          │  │
│  │  - JSON formatting           │  │
│  └──────────────────────────────┘  │
└────────────────────────────────────┘
```

## 📈 Performance

- **Document Processing**: 1-3 seconds per document
- **Question Answering**: 2-5 seconds per query
- **Structured Extraction**: 3-7 seconds per document
- **Embedding Generation**: ~0.5 seconds per chunk

## 🔒 Security Notes

- API keys stored in environment variables
- No document data sent to external servers (except Claude API)
- Files stored locally in `uploads/` directory
- Consider adding authentication for production use

## 🚧 Production Considerations

For production deployment, consider:

1. **Database**: Replace in-memory storage with PostgreSQL
2. **Vector DB**: Use Pinecone, Weaviate, or Qdrant
3. **Caching**: Add Redis for frequent queries
4. **Authentication**: Implement JWT or OAuth
5. **Rate Limiting**: Protect API endpoints
6. **Monitoring**: Add logging and error tracking
7. **Scalability**: Deploy with Docker/Kubernetes
8. **Model Hosting**: Consider hosting your own LLM

## 📝 Code Structure

```
logistics-ai-system/
├── main.py                    # FastAPI application
├── document_processor.py      # Text extraction & chunking
├── vector_store.py           # Embeddings & FAISS
├── rag_pipeline.py           # RAG with Claude
├── structured_extractor.py   # Field extraction
├── frontend.html             # React UI
├── requirements.txt          # Python dependencies
├── .env.template            # Environment config
└── README.md                # This file
```

## 🤝 Contributing

This is a POC. For improvements:
1. Fork the repository
2. Create a feature branch
3. Submit a pull request

## 📄 License

MIT License - Feel free to use for any purpose

## 🆘 Troubleshooting

### "Error calling Ollama API"
- Check Ollama is installed: `ollama --version`
- Check Ollama is running: `ollama list`
- Check model is pulled: `ollama pull llama3.1`
- Try: `ollama serve` to start Ollama service

### "Model not found"
- Pull the model: `ollama pull llama3.1`
- Check available models: `ollama list`
- Try alternative: `ollama pull mistral`

### Ollama too slow
- Use faster model: `OLLAMA_MODEL=mistral`
- Close other applications
- Use GPU if available (automatic)
- Try smallest model: `ollama pull phi3`

### "Could not extract text from document"
- Ensure document is not password-protected
- Check file is not corrupted
- Try converting to different format

### "No relevant chunks found"
- Document may be too short
- Try rephrasing your question
- Check document actually contains the information

## 📧 Contact

For questions or issues, please open a GitHub issue.

---

**Built with ❤️ for logistics professionals**
