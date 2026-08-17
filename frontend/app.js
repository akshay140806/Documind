/**
 * DocuMind AI Enterprise RAG Frontend Engine
 */

const API_BASE = window.location.origin.includes("localhost") || window.location.origin.includes("127.0.0.1") 
  ? "" 
  : "http://localhost:8000";

// DOM Elements
const documentsListEl = document.getElementById("documents-list");
const chatStreamEl = document.getElementById("chat-stream");
const queryFormEl = document.getElementById("query-form");
const queryInputEl = document.getElementById("query-input");
const searchModeSelectEl = document.getElementById("search-mode-select");
const statTotalChunksEl = document.getElementById("stat-total-chunks");
const statAvgLatencyEl = document.getElementById("stat-avg-latency");

// Modals
const uploadModal = document.getElementById("upload-modal");
const btnOpenUpload = document.getElementById("btn-open-upload");
const btnCloseUpload = document.getElementById("btn-close-upload");
const btnCancelUpload = document.getElementById("btn-cancel-upload");
const uploadForm = document.getElementById("upload-form");

const analyticsModal = document.getElementById("analytics-modal");
const btnOpenAnalytics = document.getElementById("btn-open-analytics");
const btnCloseAnalytics = document.getElementById("btn-close-analytics");
const analyticsContent = document.getElementById("analytics-content");

// Initialize Application
document.addEventListener("DOMContentLoaded", () => {
  fetchDocuments();
  fetchAnalytics();
  setupEventListeners();
});

function setupEventListeners() {
  // Query submission
  queryFormEl.addEventListener("submit", handleQuerySubmit);

  // Quick Prompt Pills
  document.querySelectorAll(".prompt-pill").forEach(pill => {
    pill.addEventListener("click", () => {
      queryInputEl.value = pill.getAttribute("data-query");
      handleQuerySubmit(new Event("submit"));
    });
  });

  // Modal Triggers
  btnOpenUpload.addEventListener("click", () => uploadModal.classList.remove("hidden"));
  btnCloseUpload.addEventListener("click", () => uploadModal.classList.add("hidden"));
  btnCancelUpload.addEventListener("click", () => uploadModal.classList.add("hidden"));

  btnOpenAnalytics.addEventListener("click", openAnalyticsModal);
  btnCloseAnalytics.addEventListener("click", () => analyticsModal.classList.add("hidden"));

  // Upload Form
  uploadForm.addEventListener("submit", handleDocumentUpload);
}

// Fetch and render indexed documents
async function fetchDocuments() {
  try {
    const res = await fetch(`${API_BASE}/api/v1/documents`);
    const docs = await res.json();
    
    if (!docs || docs.length === 0) {
      documentsListEl.innerHTML = '<div class="doc-loading">No documents indexed yet.</div>';
      return;
    }

    let totalChunks = 0;
    documentsListEl.innerHTML = docs.map(doc => {
      totalChunks += doc.total_chunks;
      return `
        <div class="doc-card" data-id="${doc.id}">
          <div class="doc-card-title">${doc.title}</div>
          <div class="doc-card-meta">
            <span>${doc.total_chunks} chunks</span>
            <span>.${doc.file_type}</span>
          </div>
        </div>
      `;
    }).join("");

    statTotalChunksEl.innerText = `${totalChunks}`;
  } catch (err) {
    console.error("Failed to load documents:", err);
    documentsListEl.innerHTML = '<div class="doc-loading">Error loading knowledge base.</div>';
  }
}

// Fetch system analytics
async function fetchAnalytics() {
  try {
    const res = await fetch(`${API_BASE}/api/v1/analytics`);
    const data = await res.json();
    statAvgLatencyEl.innerText = `${data.average_latency_ms || 12} ms`;
  } catch (err) {
    console.error("Failed to load analytics:", err);
  }
}

async function openAnalyticsModal() {
  analyticsModal.classList.remove("hidden");
  try {
    const res = await fetch(`${API_BASE}/api/v1/analytics`);
    const data = await res.json();

    analyticsContent.innerHTML = `
      <div class="analytics-card">
        <div class="analytics-card-title">Total Indexed Documents</div>
        <div class="analytics-card-val">${data.total_documents}</div>
      </div>
      <div class="analytics-card">
        <div class="analytics-card-title">Vectorized Chunks</div>
        <div class="analytics-card-val">${data.total_chunks}</div>
      </div>
      <div class="analytics-card">
        <div class="analytics-card-title">Total Queries Served</div>
        <div class="analytics-card-val">${data.total_queries}</div>
      </div>
      <div class="analytics-card">
        <div class="analytics-card-title">Average p95 Latency</div>
        <div class="analytics-card-val">${data.average_latency_ms} ms</div>
      </div>
      <div class="analytics-card">
        <div class="analytics-card-title">Retrieval Confidence</div>
        <div class="analytics-card-val">${Math.round(data.average_confidence * 100)}%</div>
      </div>
      <div class="analytics-card">
        <div class="analytics-card-title">System Status</div>
        <div class="analytics-card-val" style="color: #10b981; font-size: 1.1rem;">${data.uptime_status}</div>
      </div>
    `;
  } catch (err) {
    analyticsContent.innerHTML = `<p style="color: #f43f5e">Failed to load live metrics: ${err.message}</p>`;
  }
}

// Query Execution
async function handleQuerySubmit(e) {
  e.preventDefault();
  const query = queryInputEl.value.trim();
  if (!query) return;

  const welcomeCard = document.getElementById("welcome-card");
  if (welcomeCard) welcomeCard.style.display = "none";

  // Append User Message
  appendUserMessage(query);
  queryInputEl.value = "";

  // Append AI Placeholder Message
  const aiMsgBox = appendAiPlaceholder();

  const searchMode = searchModeSelectEl.value;

  try {
    const res = await fetch(`${API_BASE}/api/v1/query`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        query: query,
        search_mode: searchMode,
        top_k: 3,
        include_citations: true
      })
    });

    if (!res.ok) throw new Error("RAG query failed");
    const data = await res.json();

    // Stream typewriter answer
    streamTypewriter(aiMsgBox, data);
    fetchAnalytics();
  } catch (err) {
    aiMsgBox.querySelector(".message-body").innerText = `⚠️ Retrieval Error: ${err.message}`;
  }
}

function appendUserMessage(text) {
  const msgEl = document.createElement("div");
  msgEl.className = "message-bubble message-user";
  msgEl.innerHTML = `
    <div class="message-avatar">U</div>
    <div class="message-content">
      <div class="message-header">
        <span class="message-author">Engineer / Operator</span>
        <span class="message-meta">Just now</span>
      </div>
      <div class="message-body">${escapeHtml(text)}</div>
    </div>
  `;
  chatStreamEl.appendChild(msgEl);
  chatStreamEl.scrollTop = chatStreamEl.scrollHeight;
}

function appendAiPlaceholder() {
  const msgEl = document.createElement("div");
  msgEl.className = "message-bubble message-ai";
  msgEl.innerHTML = `
    <div class="message-avatar">⚡</div>
    <div class="message-content">
      <div class="message-header">
        <span class="message-author">DocuMind AI</span>
        <div class="message-meta">
          <span class="badge-confidence">Synthesizing...</span>
        </div>
      </div>
      <div class="message-body">Scanning vectorized knowledge base...</div>
      <div class="citations-box" style="display:none;"></div>
    </div>
  `;
  chatStreamEl.appendChild(msgEl);
  chatStreamEl.scrollTop = chatStreamEl.scrollHeight;
  return msgEl;
}

function streamTypewriter(msgElement, data) {
  const bodyEl = msgElement.querySelector(".message-body");
  const metaEl = msgElement.querySelector(".message-meta");
  const citationsBox = msgElement.querySelector(".citations-box");

  metaEl.innerHTML = `
    <span class="badge-confidence">${Math.round(data.confidence_score * 100)}% Confidence</span>
    <span style="color: var(--text-dim);">${data.latency_ms}ms</span>
  `;

  bodyEl.innerText = "";
  const fullText = data.answer;
  let index = 0;
  const speed = 12; // ms per char

  function type() {
    if (index < fullText.length) {
      bodyEl.innerText += fullText.charAt(index);
      index++;
      chatStreamEl.scrollTop = chatStreamEl.scrollHeight;
      setTimeout(type, speed);
    } else {
      // Show Citations when typing completes
      if (data.citations && data.citations.length > 0) {
        citationsBox.style.display = "block";
        citationsBox.innerHTML = `
          <div class="citations-title">Verified Knowledge Citations</div>
          <div>
            ${data.citations.map(c => `
              <span class="citation-chip" title="${escapeHtml(c.snippet)}">
                📄 <strong>${escapeHtml(c.doc_title)}</strong> › ${escapeHtml(c.section_header)} (${Math.round(c.relevance_score * 100)}%)
              </span>
            `).join("")}
          </div>
        `;
        chatStreamEl.scrollTop = chatStreamEl.scrollHeight;
      }
    }
  }

  type();
}

async function handleDocumentUpload(e) {
  e.preventDefault();
  const title = document.getElementById("upload-title").value.trim();
  const fileInput = document.getElementById("upload-file");
  
  if (!fileInput.files || fileInput.files.length === 0) return;

  const formData = new FormData();
  formData.append("file", fileInput.files[0]);
  formData.append("title", title);

  try {
    const res = await fetch(`${API_BASE}/api/v1/documents/upload`, {
      method: "POST",
      body: formData
    });

    if (!res.ok) throw new Error("Upload failed");
    await res.json();

    uploadModal.classList.add("hidden");
    uploadForm.reset();
    fetchDocuments();
    fetchAnalytics();
    alert("✅ Document ingested and indexed into RAG memory successfully!");
  } catch (err) {
    alert(`❌ Upload Error: ${err.message}`);
  }
}

function escapeHtml(text) {
  const div = document.createElement("div");
  div.innerText = text;
  return div.innerHTML;
}
