# PaperChat 🚀 - RAG-based Document Q&A App

PaperChat is a production-ready, full-stack Document Q&A web application powered by Retrieval-Augmented Generation (RAG). It allows users to upload PDF documents, extract and chunk text, index embeddings in a local vector database, and perform interactive, context-aware conversations with Google Gemini, complete with page-level citations.

---

## 🎨 Design & Features
*   **Premium Glassmorphism Design:** A modern dark-mode user interface utilizing backdrop-filters, subtle borders, and cosmic glow accents.
*   **Drag & Drop File Ingestion:** Seamless PDF drag-and-drop zone with interactive progress loaders.
*   **High-Speed Vector Search:** On-demand indexing and querying using **FAISS** (Facebook AI Similarity Search) and `models/gemini-embedding-001`.
*   **Intelligent Chat Panel:** Styled chat bubbles for users and Gemini with dynamic typing indicators.
*   **Interactive Source Citations:** Inline citation badges (e.g. `[1]`) that dynamically expand to show the exact source text snippet when clicked.
*   **Fully Responsive Layout:** Optimized side-by-side view for desktops that collapses gracefully into stacked sections on tablets and mobile screens.

---

## 📂 Project Structure

```
PaperChat/
├── backend/
│   ├── app/
│   │   ├── routes/
│   │   │   ├── document.py       # PDF Upload, chunking, and FAISS indexing routes
│   │   │   └── chat.py           # Context retrieval and LLM synthesis routes
│   │   ├── services/
│   │   │   ├── pdf_parser.py     # PDF extraction and overlapping chunking logic
│   │   │   ├── embeddings.py     # Batch Gemini embeddings client
│   │   │   ├── vector_store.py   # FAISS Index Flat indexer (disk-based storage)
│   │   │   └── rag.py            # RAG prompt construction and execution
│   │   ├── config.py             # Settings and validation configurations
│   │   └── main.py               # FastAPI initialization and CORS policies
│   ├── storage/                  # Subdirectories for document FAISS indices (created at runtime)
│   ├── tests/
│   │   └── test_rag.py           # Comprehensive backend unit & integration tests
│   ├── .env.example              # Sample configuration settings
│   ├── requirements.txt          # Python dependency list
│   └── dummy.pdf                 # Dummy PDF file for testing
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── UploadZone.jsx    # File drag-and-drop and upload handling
│   │   │   └── ChatWindow.jsx    # Interactive chat layout and citations renderer
│   │   ├── App.jsx               # App container and state coordinator
│   │   ├── index.css             # Glassmorphism styling and keyframe animations
│   │   └── main.jsx              # React mounting file
│   ├── package.json              # Frontend package definitions
│   ├── vite.config.js            # Vite configurations
│   └── vercel.json               # Vercel deployment redirect configuration
└── README.md                     # Main project manual
```

---

## ⚙️ Local Setup Instructions

### 1. Prerequisites
*   Python 3.10+
*   Node.js 18+
*   Google Gemini API Key (Obtain from [Google AI Studio](https://aistudio.google.com/))

### 2. Backend Installation & Run
1.  Navigate to the backend directory:
    ```bash
    cd backend
    ```
2.  Create a virtual environment:
    ```bash
    python -m venv .venv
    ```
3.  Activate the virtual environment:
    *   **Windows (PowerShell):**
        ```powershell
        .venv\Scripts\Activate.ps1
        ```
    *   **macOS / Linux:**
        ```bash
        source .venv/bin/activate
        ```
4.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```
5.  Create and configure environment variables:
    ```bash
    cp .env.example .env
    ```
    Open `.env` and fill in your Gemini API Key:
    ```env
    GEMINI_API_KEY=your_actual_gemini_api_key_here
    ```
6.  Run backend tests to verify logic:
    ```bash
    python tests/test_rag.py
    ```
7.  Start the FastAPI development server:
    ```bash
    python -m uvicorn app.main:app --reload --port 8000
    ```
    The backend API docs will be accessible at `http://localhost:8000/docs`.

### 3. Frontend Installation & Run
1.  Navigate to the frontend directory:
    ```bash
    cd ../frontend
    ```
2.  Install packages:
    ```bash
    npm install
    ```
3.  Start the Vite dev server:
    ```bash
    npm run dev
    ```
    The frontend client will spin up at `http://localhost:5173/` (or the next available port).

---

## 🚀 Deployment Guide

### Frontend (Vite on Vercel)
1.  Create a new project on [Vercel](https://vercel.com).
2.  Link your GitHub repository containing the project.
3.  Set the **Root Directory** to `frontend`.
4.  Vercel automatically detects the Vite config.
5.  Configure Environment Variables:
    *   Add `VITE_API_URL` pointing to your deployed backend (e.g., `https://paperchat-api.onrender.com`).
6.  Click **Deploy**.

### Backend (FastAPI on Render)
1.  Create a new **Web Service** on [Render](https://render.com).
2.  Link your GitHub repository.
3.  Configure environment details:
    *   **Root Directory:** `backend`
    *   **Runtime:** `Python3`
    *   **Build Command:** `pip install -r requirements.txt`
    *   **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
4.  Configure Environment Variables:
    *   Add `GEMINI_API_KEY` with your Google AI Studio API key.
    *   Set `STORAGE_DIR` to `/tmp/storage` or configure a persistent disk mount (recommended since Render containers are ephemeral and will clear FAISS indices on container restarts).
5.  Click **Deploy Web Service**.
