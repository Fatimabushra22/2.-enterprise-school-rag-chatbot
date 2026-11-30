# 🏫 Greenwood International — School Management AI System

An enterprise school chatbot and analytics portal built with **FastAPI**, **LangGraph**, **RAG**, **Role-Based Access Control (RBAC)**, **SQLite**, and **Streamlit**.

## 🏗️ System Architecture

```text
┌─────────────────────┐      HTTP / JSON      ┌──────────────────────────────┐
│  Streamlit Frontend │ ◄───────────────────► │       FastAPI Backend        │
│      (app.py)       │                       │          (main.py)           │
└─────────────────────┘                       └──────────────┬───────────────┘
                                                             │
                         ┌───────────────────────────────────┴───────────────────────────────────┐
                         ▼                                                                       ▼
         ┌───────────────────────────────┐                                       ┌───────────────────────────────┐
         │   LangGraph RAG & Tool Agent  │                                       │      SQLite Enterprise DB     │
         │        (agent_rag.py)         │                                       │         (database.py)         │
         └───────────────┬───────────────┘                                       └───────────────────────────────┘
                         │
                         ▼
         ┌───────────────────────────────┐
         │     Vector Store & Embeddings │
         │      (vector_store.json)      │
         └───────────────────────────────┘
```

## 🚀 Key Features

* **FastAPI REST Backend (`main.py`):** Decouples the AI engine and database logic from the user interface, exposing `/chat`, `/dashboard`, and `/vectors` endpoints with interactive Swagger documentation at `/docs`.
* **Policy RAG Engine (`agent_rag.py`):** Searches structured school policy chunks using Gemini embeddings (`gemini-embedding-001`) and generates grounded answers via Groq.
* **Dynamic Tool Routing:** Automatically switches between vector search, fee and late-fine calculators, and SQLite database queries based on user intent.
* **Role-Based Access Control (RBAC):** Separates permissions across **Director**, **Teacher**, and **Parent / Student** portals to protect sensitive school financial records.
* **Vector & Audit Inspector (`app.py`):** Lets users inspect individual embedding chunks and tracks chatbot tool usage in real time.

## ⚙️ Quick Start (VS Code)

### 1. Setup Environment
```bash
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure API Keys
Create a `.env` file in the root directory and add your keys:
```env
GOOGLE_API_KEY=your_google_api_key
GROQ_API_KEY=your_groq_api_key
```

### 3. Run the Application (Two Terminals)
* **Terminal 1 — Start FastAPI Server:**
  ```bash
  uvicorn main:app --reload
  ```
  *(Interactive API Docs available at `http://127.0.0`)*

* **Terminal 2 — Start Streamlit Portal:**
  ```bash
  python -m streamlit run app.py
  ```
  *(Web Portal available at `http://localhost:8501`)*
