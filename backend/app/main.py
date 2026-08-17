"""
DocuMind AI Enterprise REST API & Application Server.
Provides high-performance endpoints for multimodal document ingestion,
hybrid semantic retrieval, and contextual query synthesis.
"""

import os
from typing import List
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from .models import (
    DocumentMetadata,
    DocumentChunk,
    QueryRequest,
    QueryResponse,
    SystemAnalytics
)
from .database import db
from .document_parser import DocumentParser
from .rag_engine import rag_engine

app = FastAPI(
    title="DocuMind AI - Enterprise Document Intelligence API",
    description="Production-grade RAG and document intelligence platform for industrial & enterprise knowledge bases.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Seed Sample Documents on Startup
SAMPLE_DOCS = [
    {
        "filename": "industrial_turbofan_maintenance_sop.md",
        "title": "Industrial Turbofan Maintenance SOP & Inspection Protocol",
        "content": """# Industrial Turbofan Maintenance Standard Operating Procedure

## 1. Safety Prerequisites & Lockout-Tagout
Before initiating any inspection on the GE-90X turbofan stage, verify all 480V primary electrical feeds are locked out (LOTO). Discharge residual hydraulic accumulators using valve HV-104. Wear Kevlar cut-resistant gloves and hearing protection.

## 2. High-Pressure Spindle Bearing Inspection
The high-pressure spindle bearing assembly must undergo ultrasonic acoustic emission testing every 500 operating hours. 
- Normal acoustic baseline: 30 dB to 42 dB.
- Warning threshold: > 58 dB indicates micro-spalling in the inner race.
- Critical threshold: > 75 dB mandates immediate spindle disassembly and rotor re-balancing within 4 operating cycles.

## 3. Thermal Runaway & Lubrication Protocol
Apply Aeroshell Turbine Oil 560 at 120 PSI. If operating temperature exceeds 85°C continuously for more than 15 minutes, initiate Stage-2 cooling purge. If temperature reaches 98°C, execute emergency automatic shutdown (ESD-3) to prevent bearing seizure.

## 4. Hydraulic Actuator Calibration
Test hydraulic valve back-pressure at 120 bar nominal. Pressure drops below 95 bar during high-load cycles indicate cavitation or seal deterioration. Replace O-ring kit Part #HYD-7720 if leakage exceeds 5 mL/hour."""
    },
    {
        "filename": "enterprise_sla_and_operations.md",
        "title": "Enterprise Cloud & Edge Infrastructure SLA Agreement",
        "content": """# Enterprise Infrastructure Service Level Agreement (SLA)

## 1. System Uptime Guarantees
The Platform provides a 99.95% monthly uptime commitment for all Edge AI telemetry ingestion gateways and RAG query endpoints. Uptime calculations exclude scheduled maintenance windows announced 72 hours in advance.

## 2. Response Time & Latency Metrics
- Edge Telemetry WebSocket Stream: < 15ms packet transit latency.
- RAG Query Execution (Hybrid Search): < 250ms p95 response latency.
- Batch Anomaly Detection Pipeline: < 5.0 seconds per 10,000 sensor telemetry records.

## 3. Incident Severity Levels & Resolution Timelines
- Severity 1 (Critical Outage / Core Pipeline Down): Immediate response within 15 minutes, full mitigation within 2 hours.
- Severity 2 (Degraded Performance / Non-blocking): Response within 1 hour, resolution within 8 hours.
- Severity 3 (Minor UI / Reporting Inconvenience): Response within 24 hours."""
    },
    {
        "filename": "robotic_cell_safety_standards.md",
        "title": "Robotic Workcell ISO 10218-1 Safety Standard",
        "content": """# Automated Robotic Workcell ISO 10218-1 Safety Guidelines

## 1. Optical Perimeter Safeguarding
All 6-axis articulated robotic arms must operate within an enclosed light-curtain zone (Category 4 / PL e safety rating). Interruption of optical beam arrays initiates immediate Category 0 emergency stop within 80 milliseconds.

## 2. Collaborative Speed and Separation Monitoring (SSM)
When operators enter the monitored collaborative zone, robot velocity is automatically throttled from 2.5 m/s to 0.25 m/s. If the operator approaches within 0.75 meters, all actuator motion is locked with electro-mechanical brakes.

## 3. Torque Limiters & Collision Detection
Joint torque sensors must trigger collision recovery if resistive torque exceeds 15 Nm over nominal profile for > 20 ms. Recovery mode moves the end-effector in reverse trajectory by 50 mm to prevent pinch injuries."""
    }
]


def seed_sample_knowledge_base():
    """Populates repository with enterprise documents if empty."""
    if len(db.documents) == 0:
        for doc in SAMPLE_DOCS:
            meta, chunks = DocumentParser.parse_document(
                raw_text=doc["content"],
                filename=doc["filename"],
                title=doc["title"]
            )
            db.add_document(meta, chunks)
        rag_engine.rebuild_index()
        print(f"[DocuMind Startup] Seeded {len(SAMPLE_DOCS)} industrial knowledge documents into vector index.")


@app.on_event("startup")
async def on_startup():
    seed_sample_knowledge_base()


@app.get("/api/v1/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "DocuMind AI Enterprise RAG Engine",
        "documents_indexed": len(db.documents),
        "chunks_indexed": len(db.chunks)
    }


@app.get("/api/v1/documents", response_model=List[DocumentMetadata])
async def list_documents():
    """Returns metadata for all indexed documents."""
    return db.list_documents()


@app.post("/api/v1/documents/upload", response_model=DocumentMetadata)
async def upload_document(
    file: UploadFile = File(...),
    title: str = Form(default="")
):
    """Uploads and indexes a new document (Markdown, TXT, or PDF)."""
    try:
        content_bytes = await file.read()
        raw_text = content_bytes.decode("utf-8", errors="ignore")
        
        if not raw_text.strip():
            raise HTTPException(status_code=400, detail="Document content cannot be empty.")

        meta, chunks = DocumentParser.parse_document(
            raw_text=raw_text,
            filename=file.filename,
            title=title
        )
        db.add_document(meta, chunks)
        rag_engine.rebuild_index()
        return meta
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process document: {str(e)}")


@app.get("/api/v1/documents/{doc_id}/chunks", response_model=List[DocumentChunk])
async def get_document_chunks(doc_id: str):
    """Retrieves all chunk fragments for a document."""
    chunks = db.get_chunks_for_doc(doc_id)
    if not chunks:
        raise HTTPException(status_code=404, detail="Document chunks not found.")
    return chunks


@app.delete("/api/v1/documents/{doc_id}")
async def delete_document(doc_id: str):
    """Deletes a document and its chunks from the vector index."""
    success = db.delete_document(doc_id)
    if not success:
        raise HTTPException(status_code=404, detail="Document not found.")
    rag_engine.rebuild_index()
    return {"message": "Document successfully deleted.", "doc_id": doc_id}


@app.post("/api/v1/query", response_model=QueryResponse)
async def query_knowledge_base(request: QueryRequest):
    """Executes a hybrid RAG query with citation synthesis."""
    try:
        return rag_engine.answer_query(request)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Query failed: {str(e)}")


@app.get("/api/v1/analytics", response_model=SystemAnalytics)
async def get_analytics():
    """Returns live telemetry, query counts, and latency percentiles."""
    return rag_engine.get_analytics()


# Serve Frontend Static UI
possible_frontend_paths = [
    os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "frontend"),
    os.path.join(os.getcwd(), "frontend"),
    os.path.abspath("frontend"),
]
frontend_path = next((p for p in possible_frontend_paths if os.path.exists(p)), None)

if frontend_path and os.path.exists(frontend_path):
    @app.get("/", include_in_schema=False)
    async def serve_index():
        return FileResponse(os.path.join(frontend_path, "index.html"))

    app.mount("/", StaticFiles(directory=frontend_path, html=True), name="frontend")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.app.main:app", host="0.0.0.0", port=8080, reload=True)
