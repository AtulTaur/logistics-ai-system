# 🤖 Ollama Setup Guide - FREE Open-Source AI

## What is Ollama?

Ollama is a **100% FREE, open-source** platform to run large language models locally on your computer. No API keys, no usage limits, no costs!

**Benefits:**
- ✅ Completely FREE - no API costs
- ✅ No API keys needed
- ✅ Privacy - your data never leaves your machine
- ✅ No rate limits
- ✅ Works offline
- ✅ Multiple model choices (Llama, Mistral, Phi, etc.)

## Quick Installation (5 Minutes)

### macOS / Linux

```bash
# Install Ollama
curl -fsSL https://ollama.ai/install.sh | sh

# Verify installation
ollama --version

# Pull recommended model (Llama 3.1 - 4.7GB)
ollama pull llama3.1

# That's it! No API key needed.
```

### Windows

1. Download from: https://ollama.ai/download
2. Run the installer
3. Open Command Prompt or PowerShell
4. Run: `ollama pull llama3.1`

### Docker (Alternative)

```bash
# Run Ollama in Docker
docker run -d -v ollama:/root/.ollama -p 11434:11434 --name ollama ollama/ollama

# Pull model
docker exec -it ollama ollama pull llama3.1
```

## Recommended Models

### For Best Quality (Recommended)
```bash
ollama pull llama3.1
# Size: 4.7GB
# Quality: Excellent
# Speed: Medium
# Use case: Best overall performance
```

### For Speed
```bash
ollama pull mistral
# Size: 4.1GB
# Quality: Very Good
# Speed: Fast
# Use case: Quick responses
```

### For Minimal Resources
```bash
ollama pull phi3
# Size: 2.3GB
# Quality: Good
# Speed: Very Fast
# Use case: Low-end hardware
```

### For Structured Tasks
```bash
ollama pull qwen2
# Size: 4.4GB
# Quality: Very Good
# Speed: Medium
# Use case: JSON extraction, structured data
```

## Verify Installation

```bash
# Check if Ollama is running
ollama list

# Test the model
ollama run llama3.1 "What is 2+2?"

# Should respond: "The answer is 4."
```

## Configure Logistics AI System

```bash
# Edit .env file
nano .env

# Set your preferred model
OLLAMA_MODEL=llama3.1

# Or use another model:
# OLLAMA_MODEL=mistral
# OLLAMA_MODEL=phi3
# OLLAMA_MODEL=qwen2
```

## System Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| RAM | 8GB | 16GB+ |
| Disk Space | 5GB | 10GB+ |
| CPU | 4 cores | 8+ cores |
| GPU | Optional | NVIDIA GPU (faster) |

**Note:** GPU is optional but will make responses much faster.

## Performance Comparison

| Model | Size | Speed | Quality | Best For |
|-------|------|-------|---------|----------|
| llama3.1 | 4.7GB | Medium | ⭐⭐⭐⭐⭐ | General use (recommended) |
| mistral | 4.1GB | Fast | ⭐⭐⭐⭐ | Quick responses |
| phi3 | 2.3GB | Very Fast | ⭐⭐⭐ | Low resources |
| qwen2 | 4.4GB | Medium | ⭐⭐⭐⭐ | Structured extraction |

## Troubleshooting

### Problem: "ollama: command not found"
**Solution:** Ollama not installed or not in PATH
```bash
# macOS/Linux - reinstall
curl -fsSL https://ollama.ai/install.sh | sh

# Windows - download from ollama.ai and reinstall
```

### Problem: "failed to pull model"
**Solution:** Check internet connection and disk space
```bash
# Check available space
df -h

# Try pulling again
ollama pull llama3.1
```

### Problem: "connection refused"
**Solution:** Ollama service not running
```bash
# Start Ollama
ollama serve

# Or on macOS, Ollama app should be running in menu bar
```

### Problem: Model too slow
**Solutions:**
1. Use a smaller/faster model: `ollama pull mistral`
2. Close other applications
3. Use GPU if available
4. Try phi3 for fastest responses

### Problem: Out of memory
**Solutions:**
1. Use smaller model: `ollama pull phi3`
2. Close other applications
3. Reduce TOP_K_CHUNKS in .env to 3

## Advanced Configuration

### Use GPU (NVIDIA)

```bash
# Ollama automatically uses GPU if available
# Check GPU usage:
nvidia-smi

# If GPU not detected, ensure NVIDIA drivers installed
```

### Run Multiple Models

```bash
# Pull multiple models
ollama pull llama3.1
ollama pull mistral

# Switch between them in .env
OLLAMA_MODEL=llama3.1  # or mistral
```

### Custom API Endpoint

```bash
# If running Ollama on different machine
export OLLAMA_HOST=http://192.168.1.100:11434
```

## Comparing to Claude API

| Feature | Ollama (Free) | Claude API (Paid) |
|---------|---------------|-------------------|
| Cost | $0 | ~$3-15 per million tokens |
| Setup | 5 minutes | 2 minutes |
| API Key | Not needed | Required |
| Privacy | 100% local | Data sent to Anthropic |
| Rate Limits | None | Yes |
| Quality | Very Good | Excellent |
| Speed | Medium | Fast |
| Internet | Not required | Required |

**Verdict:** Ollama is perfect for:
- POCs and demos
- Privacy-sensitive data
- Cost-conscious projects
- Offline requirements

## Performance Expectations

### Document Processing
- Upload: Same speed (1-3s)
- Embedding: Same speed (<1s)

### Question Answering
- **Ollama**: 3-8 seconds
- **Claude API**: 2-5 seconds

### Structured Extraction
- **Ollama**: 5-10 seconds
- **Claude API**: 3-7 seconds

**Note:** Speed depends on your hardware. GPU makes Ollama much faster.

## Switching Models

You can switch models anytime:

```bash
# Pull new model
ollama pull mistral

# Update .env
OLLAMA_MODEL=mistral

# Restart server
python main.py
```

## Getting Help

- **Ollama Docs**: https://github.com/ollama/ollama
- **Model Library**: https://ollama.ai/library
- **Discord**: https://discord.gg/ollama

## Cost Comparison Example

**Processing 1000 documents with 10 questions each:**

| Provider | Cost |
|----------|------|
| Ollama | $0 (FREE) |
| Claude API | ~$50-150 |
| GPT-4 | ~$100-200 |

**Winner:** Ollama saves you hundreds or thousands of dollars! 💰

---

## Next Steps

1. ✅ Install Ollama
2. ✅ Pull llama3.1 model
3. ✅ Configure .env
4. ✅ Run `python main.py`
5. ✅ Enjoy FREE AI! 🎉

No credit card, no API limits, completely free forever!
