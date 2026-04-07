# 🚀 Quick Setup Guide - 5 Minutes to Running System

## Prerequisites Check

Before starting, ensure you have:
- ✅ Python 3.8 or higher
- ✅ Ollama installed ([Free download](https://ollama.ai/) - No API key needed!)
- ✅ 8GB free RAM (16GB recommended)
- ✅ 5GB disk space for AI model
- ✅ Internet connection (for initial model download)

## Step-by-Step Setup

### Step 1: Install Python Dependencies (2 minutes)

```bash
cd logistics-ai-system
pip install -r requirements.txt
```

**What's being installed:**
- FastAPI (web framework)
- Claude SDK (LLM integration)
- sentence-transformers (embeddings)
- FAISS (vector search)
- Document parsers (PyPDF2, python-docx)

### Step 2: Install Ollama (2 minutes) - 100% FREE!

**macOS / Linux:**
```bash
curl -fsSL https://ollama.ai/install.sh | sh
```

**Windows:**
1. Download from https://ollama.ai/
2. Run the installer
3. Open Command Prompt

**Pull the AI model:**
```bash
# Recommended: Llama 3.1 (4.7GB, best quality)
ollama pull llama3.1

# Or for faster responses:
ollama pull mistral

# Or for minimal resources:
ollama pull phi3
```

**Verify installation:**
```bash
ollama list
# Should show your downloaded model
```

**Why Ollama?**
- ✅ 100% FREE - no API costs ever
- ✅ No API keys needed
- ✅ No rate limits
- ✅ Privacy - runs on your computer
- ✅ Works offline after initial download

### Step 3: Start the Server (30 seconds)

**Option A: Using startup script (recommended)**
```bash
./start.sh
```

**Option B: Direct Python**
```bash
python main.py
```

You should see:
```
INFO:     Started server process
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### Step 4: Open the UI (30 seconds)

**Option A: Double-click**
- Simply double-click `frontend.html` in your file explorer

**Option B: Command line**
```bash
# macOS
open frontend.html

# Linux
xdg-open frontend.html

# Windows
start frontend.html
```

### Step 5: Test the System (1 minute)

1. **Create a test document**
   ```bash
   python test_api.py
   # This creates sample_rate_confirmation.txt
   ```

2. **Upload the document**
   - Drag `sample_rate_confirmation.txt` into the UI
   - Wait for "Upload successful"

3. **Ask a question**
   - Type: "What is the carrier rate?"
   - Click "Ask Question"
   - See answer with confidence score

4. **Extract data**
   - Click "Extract Shipment Data"
   - View all extracted fields

## Alternative: Docker Setup (Even Faster!)

If you have Docker installed:

```bash
# Build and start
docker-compose up -d

# Open UI
open frontend.html

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

## Verify Installation

### Check 1: API Health
```bash
curl http://localhost:8000/
```

Should return:
```json
{
  "status": "healthy",
  "service": "Logistics AI System",
  "version": "1.0.0",
  "documents_loaded": 0
}
```

### Check 2: Interactive Docs
Open in browser: http://localhost:8000/docs

You should see the Swagger UI with all API endpoints.

### Check 3: Run Test Suite
```bash
python test_api.py
```

Should complete all 5 tests successfully.

## Troubleshooting

### Problem: "ModuleNotFoundError"
**Solution:** Install dependencies
```bash
pip install -r requirements.txt
```

### Problem: "ANTHROPIC_API_KEY not set"
**Solution:** Check your .env file
```bash
cat .env
# Make sure it contains: ANTHROPIC_API_KEY=sk-ant-...
```

### Problem: "Port 8000 already in use"
**Solution:** Kill existing process or change port
```bash
# Find process
lsof -i :8000

# Kill it
kill -9 <PID>

# Or change port in main.py
# uvicorn.run(app, host="0.0.0.0", port=8001)
```

### Problem: "Could not extract text from document"
**Solution:** Try a different document or format
- Ensure PDF is not password-protected
- Try converting to TXT first
- Check file is not corrupted

### Problem: Frontend not connecting to API
**Solution:** Check CORS and server
```javascript
// In frontend.html, verify API_BASE is correct:
const API_BASE = "http://localhost:8000";
```

## Usage Tips

### Best Questions to Ask
- ✅ "What is the [specific field]?" (rate, shipment ID, etc.)
- ✅ "When is [pickup/delivery]?"
- ✅ "Who is the [shipper/consignee/carrier]?"
- ❌ Avoid: "Tell me everything" (too broad)
- ❌ Avoid: "What should I do?" (not in document)

### Confidence Scores
- **0.7+**: Highly reliable answer
- **0.5-0.7**: Reasonable confidence
- **< 0.5**: Answer rejected (not shown)

### Document Types
Works best with:
- ✅ Rate Confirmations
- ✅ Bills of Lading
- ✅ Shipping Instructions
- ✅ Load Tenders
- ✅ Freight Invoices

## Next Steps

Once running:

1. **Test with your documents**: Upload real logistics docs
2. **Adjust confidence**: Change threshold in code or UI
3. **Customize extraction**: Modify fields in `structured_extractor.py`
4. **Add features**: Extend based on your needs
5. **Deploy**: Use Docker for production

## Production Deployment

For production use:

```bash
# 1. Build Docker image
docker build -t logistics-ai:latest .

# 2. Run with environment file
docker run -d \
  --name logistics-ai \
  -p 8000:8000 \
  --env-file .env \
  logistics-ai:latest

# 3. Use docker-compose for full stack
docker-compose -f docker-compose.prod.yml up -d
```

## Getting Help

- **API Documentation**: http://localhost:8000/docs
- **Code Comments**: Extensive inline documentation
- **README.md**: Complete reference guide
- **ARCHITECTURE.md**: Technical deep dive

## Success Checklist

Before moving to production, verify:

- [ ] Server starts without errors
- [ ] Can upload documents
- [ ] Questions return answers with confidence
- [ ] Extraction returns JSON
- [ ] UI is accessible and functional
- [ ] API endpoints respond correctly
- [ ] Test suite passes
- [ ] Logs show no errors

## Environment Variables Reference

```env
# Required
ANTHROPIC_API_KEY=your_api_key_here

# Optional (defaults shown)
HOST=0.0.0.0
PORT=8000
EMBEDDING_MODEL=all-MiniLM-L6-v2
LLM_MODEL=claude-sonnet-4-20250514
DEFAULT_CONFIDENCE_THRESHOLD=0.5
CHUNK_SIZE=500
CHUNK_OVERLAP=100
TOP_K_CHUNKS=5
```

## Common Commands

```bash
# Start server
python main.py

# Run tests
python test_api.py

# Check logs
tail -f logs/app.log  # if logging enabled

# Rebuild Docker
docker-compose build --no-cache

# Reset everything
rm -rf uploads/*
docker-compose down -v
docker-compose up -d
```

---

**Time to first answer: < 5 minutes**  
**Setup difficulty: Easy**  
**Support: Comprehensive docs included**
