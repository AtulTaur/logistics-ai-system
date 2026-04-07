# 📘 API Quick Reference

## Base URL
```
http://localhost:8000
```

## Endpoints

### 1. Health Check
```bash
GET /
```

**Response:**
```json
{
  "status": "healthy",
  "service": "Logistics AI System",
  "version": "1.0.0",
  "documents_loaded": 0
}
```

---

### 2. Upload Document
```bash
POST /upload
Content-Type: multipart/form-data
```

**Parameters:**
- `file`: Document file (PDF, DOCX, or TXT)

**Example:**
```bash
curl -X POST http://localhost:8000/upload \
  -F "file=@rate_confirmation.pdf"
```

**Response:**
```json
{
  "document_id": "abc123-def456-ghi789",
  "filename": "rate_confirmation.pdf",
  "chunks_created": 15,
  "text_length": 5432,
  "status": "success"
}
```

---

### 3. Ask Question
```bash
POST /ask
Content-Type: application/json
```

**Body:**
```json
{
  "document_id": "abc123-def456-ghi789",
  "question": "What is the carrier rate?",
  "confidence_threshold": 0.5
}
```

**Example:**
```bash
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{
    "document_id": "abc123",
    "question": "What is the carrier rate?",
    "confidence_threshold": 0.5
  }'
```

**Response:**
```json
{
  "answer": "The carrier rate is $2,450.00",
  "sources": [
    {
      "text": "Base Rate: $2,450.00...",
      "similarity": 0.892,
      "chunk_index": 3
    }
  ],
  "confidence": 0.874,
  "metadata": {
    "document": "rate_confirmation.pdf",
    "retrieval_method": "semantic_search",
    "chunks_retrieved": 3
  }
}
```

---

### 4. Extract Structured Data
```bash
POST /extract
Content-Type: application/json
```

**Body:**
```json
{
  "document_id": "abc123-def456-ghi789"
}
```

**Example:**
```bash
curl -X POST http://localhost:8000/extract \
  -H "Content-Type: application/json" \
  -d '{"document_id": "abc123"}'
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

---

### 5. List Documents
```bash
GET /documents
```

**Response:**
```json
{
  "count": 2,
  "documents": [
    {
      "id": "abc123",
      "filename": "rate_confirmation.pdf",
      "upload_time": "2024-01-15T10:30:00",
      "chunks": 15
    }
  ]
}
```

---

### 6. Delete Document
```bash
DELETE /documents/{document_id}
```

**Example:**
```bash
curl -X DELETE http://localhost:8000/documents/abc123
```

**Response:**
```json
{
  "status": "deleted",
  "document_id": "abc123"
}
```

---

## Python Client Example

```python
import requests

# Upload document
with open("bol.pdf", "rb") as f:
    response = requests.post(
        "http://localhost:8000/upload",
        files={"file": f}
    )
    doc_id = response.json()["document_id"]

# Ask question
response = requests.post(
    "http://localhost:8000/ask",
    json={
        "document_id": doc_id,
        "question": "What is the shipper name?",
        "confidence_threshold": 0.5
    }
)
answer = response.json()

print(f"Answer: {answer['answer']}")
print(f"Confidence: {answer['confidence']:.2%}")

# Extract data
response = requests.post(
    "http://localhost:8000/extract",
    json={"document_id": doc_id}
)
data = response.json()

print(f"Shipment ID: {data['shipment_id']}")
print(f"Rate: {data['rate']} {data['currency']}")
```

---

## JavaScript/Fetch Example

```javascript
// Upload document
const formData = new FormData();
formData.append('file', fileInput.files[0]);

const uploadResponse = await fetch('http://localhost:8000/upload', {
  method: 'POST',
  body: formData
});

const { document_id } = await uploadResponse.json();

// Ask question
const askResponse = await fetch('http://localhost:8000/ask', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    document_id: document_id,
    question: 'What is the delivery date?',
    confidence_threshold: 0.5
  })
});

const answer = await askResponse.json();
console.log('Answer:', answer.answer);
console.log('Confidence:', answer.confidence);
```

---

## Error Responses

### 400 Bad Request
```json
{
  "detail": "Unsupported file type. Allowed: .pdf, .docx, .txt"
}
```

### 404 Not Found
```json
{
  "detail": "Document not found"
}
```

### 500 Internal Server Error
```json
{
  "detail": "Error processing document: [error message]"
}
```

---

## Sample Questions

**General Information:**
- "What is the shipment ID?"
- "Who is the carrier?"
- "What is the total rate?"

**Dates and Times:**
- "When is the pickup scheduled?"
- "What is the delivery date and time?"

**Parties:**
- "Who is the shipper?"
- "What is the consignee's address?"

**Equipment and Mode:**
- "What type of equipment is required?"
- "What is the transportation mode?"

**Rates and Charges:**
- "What is the base rate?"
- "What is the fuel surcharge?"
- "What is the total cost?"

**Freight Details:**
- "What is the shipment weight?"
- "What commodity is being shipped?"
- "How many pallets are there?"

---

## Interactive API Documentation

Visit http://localhost:8000/docs for interactive Swagger UI documentation.
