# 🧠 DocuMind AI — Enterprise Document Intelligence & Hybrid RAG System

[![FastAPI](https://img.shields.io/badge/FastAPI-0.104%2B-009688.svg?style=flat-square&logo=fastapi)](https://fastapi.tiangolo.com)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg?style=flat-square&logo=python)](https://python.org)
[![RAG Engine](https://img.shields.io/badge/RAG-Hybrid%20Dense%20%2B%20BM25-indigo.svg?style=flat-square)](https://github.com)
[![UI](https://img.shields.io/badge/Frontend-Glassmorphic%20SPA-06B6D4.svg?style=flat-square)](https://github.com)
[![Docker Compose](https://img.shields.io/badge/Docker%20Compose-Ready-2496ED.svg?style=flat-square&logo=docker)](https://docker.com)
[![Tests](https://img.shields.io/badge/Tests-Pytest%20Passing-brightgreen.svg?style=flat-square)](https://pytest.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](LICENSE)

An enterprise-ready **AI Product** and **Retrieval-Augmented Generation (RAG) platform** designed to transform complex engineering SOPs, industrial equipment manuals, safety protocols, and SLA contracts into an instant, verified conversational knowledge assistant with exact citations and confidence scoring.

---

## 🌟 Key Features

- **Hybrid Dense + Lexical Fusion (RRF)**: Merges semantic vector space embeddings with exact BM25 keyword matching to eliminate hallucinations.
- **Context-Aware Semantic Chunker**: Automatically detects Markdown headers and hierarchical document structures for zero context fragmentation.
- **Granular Citation Attribution**: Every AI response includes sentence-level references, document IDs, section headers, and percentage relevance scores.
- **Interactive Glassmorphic Dark UI**: Real-time typewriter response streaming, document upload drawer, search mode selector, and live system latency telemetry.
- **Enterprise REST API**: Async FastAPI endpoints supporting file uploads, dynamic chunk querying, and health analytics.
- **Self-Seeding Knowledge Base**: Pre-loaded with realistic industrial equipment manuals and SLA agreements for immediate out-of-the-box demonstration.

---

## 🏛️ System Architecture

```
                                    User Query
                                        │
                                        ▼
                     ┌──────────────────────────────────────┐
                     │          FastAPI Gateway             │
                     │    • Request Validation & Rate Limit │
                     │    • Mode Selection (Hybrid/Dense)   │
                     └──────────────────┬───────────────────┘
                                        │
                 ┌──────────────────────┴──────────────────────┐
                 ▼                                             ▼
  ┌─────────────────────────────┐               ┌─────────────────────────────┐
  │   Dense Semantic Search     │               │   Lexical BM25 Overlap      │
  │   (TF-IDF / N-gram Vector)  │               │   (Exact Keyword Frequency) │
  └──────────────┬──────────────┘               └──────────────┬──────────────┘
                 │                                             │
                 └──────────────────────┬──────────────────────┘
                                        ▼
                     ┌──────────────────────────────────────┐
                     │    Reciprocal Rank Fusion (RRF)      │
                     │    • Top-K Context Selection         │
                     │    • Confidence Scoring Threshold    │
                     └──────────────────┬───────────────────┘
                                        │
                                        ▼
                     ┌──────────────────────────────────────┐
                     │       Context Synthesis Engine       │
                     │    • Verified Response Generation    │
                     │    • Granular Citation Extraction    │
                     └──────────────────┬───────────────────┘
                                        │
                                        ▼
                           Typewriter Stream & UI
```

---

## 🚀 Quickstart Guide

### 1. Local Environment Setup

```bash
# Clone the repository
git clone https://github.com/your-username/documind-enterprise-rag.git
cd documind-enterprise-rag

# Create virtual environment
python -m venv venv
# Linux/macOS: source venv/bin/activate
# Windows: .\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Launch the Application Server

```bash
# Start FastAPI backend with automatic frontend mounting
uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --reload
```

Open your browser and navigate to:
👉 **`http://localhost:8000`** (Interactive Glassmorphic UI)  
👉 **`http://localhost:8000/docs`** (Interactive Swagger OpenAPI documentation)

---

## 🐳 Docker Deployment

```bash
# Start using Docker Compose
docker-compose up --build
```

---

## 📡 API Reference & Examples

### 1. Execute RAG Query
`POST /api/v1/query`

**Request Body:**
```json
{
  "query": "What is the critical acoustic emission threshold for turbofan bearing inspection?",
  "top_k": 3,
  "search_mode": "hybrid",
  "include_citations": true
}
```

**Response Payload:**
```json
{
  "query": "What is the critical acoustic emission threshold for turbofan bearing inspection?",
  "answer": "Based on Industrial Turbofan Maintenance Standard Operating Procedure (Section: High-Pressure Spindle Bearing Inspection):\n\nNormal acoustic baseline is 30 dB to 42 dB. Warning threshold: > 58 dB indicates micro-spalling in the inner race. Critical threshold: > 75 dB mandates immediate spindle disassembly and rotor re-balancing within 4 operating cycles.",
  "confidence_score": 0.95,
  "retrieval_mode": "hybrid",
  "latency_ms": 14.8,
  "tokens_estimated": 182,
  "citations": [
    {
      "doc_id": "8f3b12a1",
      "doc_title": "Industrial Turbofan Maintenance Standard Operating Procedure",
      "section_header": "High-Pressure Spindle Bearing Inspection",
      "snippet": "Critical threshold: > 75 dB mandates immediate spindle disassembly and rotor re-balancing within 4 operating cycles.",
      "relevance_score": 0.96
    }
  ],
  "retrieved_chunk_count": 3
}
```

### 2. Upload Document
`POST /api/v1/documents/upload` (Multipart Form Data with `file` and `title`).

### 3. System Telemetry & Analytics
`GET /api/v1/analytics`

---

## 🧪 Test Suite

Run unit and integration tests using `pytest`:

```bash
pytest tests/ -v
```

---

## 📤 Push to Your GitHub Repository

```bash
git init
git add .
git commit -m "feat: initial commit - documind ai enterprise rag platform"
git branch -M main
git remote add origin https://github.com/<YOUR-USERNAME>/documind-enterprise-rag.git
git push -u origin main
```

---

## 📄 License
Distributed under the MIT License. See `LICENSE` for details.
