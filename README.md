# Craft Prompt

> Transform weak, vague prompts into precision-engineered, production-ready AI prompts using a 5-agent LangGraph pipeline.

[![Python](https://img.shields.io/badge/Python-3.11+-blue?logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18+-61DAFB?logo=react&logoColor=black)](https://react.dev)
[![LangGraph](https://img.shields.io/badge/LangGraph-Multi--Agent-purple)](https://langchain-ai.github.io/langgraph/)
[![ChromaDB](https://img.shields.io/badge/ChromaDB-VectorStore-orange)](https://www.trychroma.com/)
[![License](https://img.shields.io/badge/License-Apache%202.0-yellow)](LICENSE)

---

## 🚀 Overview

**Prompt Enhancer** is a full-stack agentic application that accepts a raw user prompt — along with optional context files (PDF, Markdown, TXT) — and runs it through a multi-agent pipeline to produce a significantly better, professionally engineered prompt.

Unlike single-shot prompt rewriters, this system uses **five specialized AI agents** that collaborate in a LangGraph pipeline: analysing your intent, selecting the right prompt engineering technique, enhancing the prompt, reviewing quality, and iterating until a high-quality output is achieved.

The enhanced prompt is returned with a full explanation of what changed, why it works better, and which technique was applied — along with a quality score from the reviewer agent.

---

## ✨ Features

- **5-Agent LangGraph Pipeline** — Context → Planner → Enhancer → Reviewer → Output, with an automatic loop-back if the review score is below threshold
- **File Context Ingestion** — Upload PDFs, Markdown, or TXT files; content is chunked, embedded, and retrieved per session via ChromaDB
- **5 Prompt Engineering Techniques** — The Planner agent intelligently selects the best technique for your prompt:
  - **Role Prompting** — assigns an expert persona
  - **Few-Shot Prompting** — anchors output with examples
  - **Chain of Thought (CoT)** — enforces step-by-step reasoning
  - **Prompt Chaining** — decomposes complex tasks into sequential sub-prompts
  - **Constraints & Formatting** — adds explicit output format and length controls
- **Session Memory** — full conversation history persists across enhancement turns in the same session
- **Multi-file Support** — drag-and-drop multiple files; all ingested into the same session's vector store
- **Quality Reviewer** — scores enhanced prompts across 6 dimensions and provides targeted improvement feedback
- **Interactive Architecture Viewer** — a beautiful, responsive React Flow diagram visualizing the backend system structure
- **Live Agent Status Bar** — watch the LangGraph state machine progress step-by-step
- **React Frontend** — dark-themed UI resembling modern LLM interfaces with clean formatting and copy-to-clipboard

---

## 🧠 Architecture

```
User Input (raw prompt + files)
        │
        ▼
[1. Context Agent]      ← Queries ChromaDB for relevant file chunks
        │                  Summarises context via LLM
        ▼
[2. Planner Agent]      ← Detects intent (creative / technical / research / etc.)
        │                  Selects best technique + builds enhancement plan
        ▼
[3. Enhancer Agent]     ← Applies selected technique with file context injected
        │                  Produces enhanced prompt v1
        ▼
[4. Reviewer Agent]     ← Scores quality (threshold: 0.75)
        │                  Generates targeted feedback if below threshold
        │
        ├── Score < 0.75 AND iterations remaining → loop back to Enhancer
        │
        └── Score ≥ 0.75 OR max iterations reached
                │
                ▼
[5. Output Agent]       ← Formats final prompt
                           Saves turn to session memory
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| **Backend Framework** | FastAPI + Uvicorn |
| **Agent Orchestration** | LangGraph |
| **LLM Provider** | Groq (`openai/gpt-oss-120b`) via ChatGroq |
| **Document Ingestion** | LlamaIndex (PDF, Markdown, TXT readers) |
| **Vector Store** | ChromaDB (persistent, local) |
| **Embeddings** | `all-MiniLM-L6-v2` via sentence-transformers |
| **Session Memory** | In-memory singleton store (UUID-keyed sessions) |
| **Frontend** | React 18 + Vite + Tailwind CSS |
| **Architecture Viewer**| React Flow + Dagre + Zustand |
| **File Upload UI** | react-dropzone |
| **HTTP Client** | Axios |
| **Markdown Render** | react-markdown |
| **Icons** | lucide-react |

---

## 📁 Project Structure

```
prompt-enhancer/
├── README.md
├── requirements.txt
├── .env
├── docker-compose.yml
├── Dockerfile
├── config.yaml
│
├── backend/
│   ├── main.py                     # FastAPI app, CORS, middleware, router
│   └── src/
│       ├── agents/
│       │   ├── context_agent.py    # Vector retrieval + LLM summarisation
│       │   ├── planner_agent.py    # Intent detection + technique selection
│       │   ├── enhancer_agent.py   # Technique application + prompt generation
│       │   ├── reviewer_agent.py   # Quality scoring + feedback generation
│       │   └── output_agent.py     # Final formatting + session memory write
│       ├── graph/
│       │   ├── state.py            # AgentState TypedDict (shared pipeline state)
│       │   └── pipeline.py         # LangGraph StateGraph + router logic
│       ├── ingestion/
│       │   ├── file_loader.py      # PDF/MD/TXT → LlamaIndex Documents
│       │   └── chunker.py          # SentenceSplitter chunking
│       ├── memory/
│       │   └── session_store.py    # In-memory session store singleton
│       ├── prompts/
│       │   ├── planner_prompts.py  # Intent + technique selection prompts
│       │   ├── enhancer_prompts.py # 5 technique-specific enhancement templates
│       │   └── reviewer_prompts.py # Scoring, feedback, output formatting prompts
│       ├── vectorstore/
│       │   └── chroma_store.py     # ChromaDB wrapper
│       ├── api/
│       │   ├── routes.py           # /enhance /upload /session /sessions
│       │   ├── schemas.py          # Pydantic request/response models
│       │   └── middleware.py       # Request logger
│       └── utils/
│           ├── config_loader.py    # YAML + .env config singleton
│           ├── logger.py           # Loguru setup
│           └── helpers.py          # Helpers
│   ├── tests/
│   └── logs/
│
└── frontend/
    ├── src/
    │   ├── components/
    │   │   ├── Layout.jsx           # Header + navigation
    │   │   ├── FileDropzone.jsx     # react-dropzone with validation
    │   │   ├── FileList.jsx         # Uploaded files list
    │   │   ├── PromptInput.jsx      # Textarea + optional context
    │   │   ├── AgentStatusBar.jsx   # Animated 5-stage pipeline progress
    │   │   ├── EnhancedOutput.jsx   # Result display
    │   │   ├── ChatWindow.jsx       # Session history conversation view
    │   │   ├── TechniqueTag.jsx     # Coloured badge per technique
    │   │   └── architecture/        # Interactive React Flow Viewer
    │   │       ├── Canvas.jsx
    │   │       ├── ArchitectureEditor.jsx
    │   │       ├── initialData.js
    │   │       ├── Legend.jsx
    │   │       └── nodes/           # Custom React Flow Nodes
    │   ├── pages/
    │   │   ├── Home.jsx             # Chat and Enhancement Interface
    │   │   └── Session.jsx          # Dedicated session routes
    │   ├── store/
    │   │   └── architectureStore.js # Zustand store for diagram
    │   ├── api/
    │   │   └── enhancerApi.js       # Axios client
    │   └── utils/
    │       └── formatters.js        # formatting logic
```

---

## ⚙️ Prerequisites

- Python 3.11+
- Node.js 18+
- A **Groq API key** ([get one here](https://console.groq.com/keys))
- Docker + Docker Compose (optional)

---

## 🚀 Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/j-anurag/craft-prompt.git
cd craft-prompt
```

### 2. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env`:

```env
GROQ_API_KEY=your_groq_api_key_here
ENVIRONMENT=development
LOG_LEVEL=INFO
CHROMA_PERSIST_DIR=./chroma_db
MAX_FILE_SIZE_MB=10
MAX_ITERATIONS=3
```

### 3. Backend setup

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

cd backend
uvicorn main:app --reload --port 8000
```

### 4. Frontend setup

```bash
cd frontend
npm install
npm run dev
```

Frontend will be live at `http://localhost:3000`.

---

## 🐳 Docker Setup

```bash
# Build and start
docker-compose up --build
```

---

## 🛠️ Configuration

Edit `config.yaml` to tune pipeline behaviour:

```yaml
llm:
  provider: groq
  model: openai/gpt-oss-120b   # LLM model mapping
  temperature: 0.7             # Enhancer creativity

ingestion:
  chunk_size: 512              # Token chunk size for document splitting
  chunk_overlap: 64            # Overlap between chunks

agents:
  max_review_iterations: 3     # Max enhancer→reviewer loops before forced exit
```
