# Multi-Agent Autonomous Research System

A system of 4 specialized AI agents that researches any topic autonomously and delivers a structured, fact-checked report.

## Tech Stack

| Layer | Technology |
|-------|-----------|
| **Orchestration** | LangGraph StateGraph with Send() parallel fan-out |
| **LLM** | Google Gemini 2.0 Flash via `langchain-google-genai` |
| **Web Search** | Tavily Search API (free tier: 1,000/month) |
| **Backend** | FastAPI + SQLite persistence via SqliteSaver |
| **Frontend** | React + Tailwind CSS v4 + Vite |
| **Memory** | Lightweight shared context store (Mem0-compatible API) |

## Agent Pipeline

```
Orchestrator → Researcher (×N parallel) → Analyst → Writer → Fact-Checker → Human Approval
                                                        ↑                        ↓
                                                        └──── Rejected ──────────┘
```

## Setup

### 1. API Keys

```bash
cd backend
cp .env.example .env
# Edit .env and add your keys:
# - GOOGLE_API_KEY (from https://aistudio.google.com/)
# - TAVILY_API_KEY (from https://tavily.com — free tier)
```

### 2. Backend

```bash
cd backend
pip install -e .
python main.py
# Server starts at http://localhost:8000
```

### 3. Frontend

```bash
cd frontend
npm install
npm run dev
# Opens at http://localhost:5173
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/research` | Start a new research session |
| GET | `/api/research/{id}/status` | Poll current status |
| POST | `/api/research/{id}/approve` | Approve or reject report |
| GET | `/api/research/{id}/report` | Get final report |
| GET | `/api/research/{id}/recover` | Session recovery |
| GET | `/api/research/sessions/list` | List all past sessions |
| GET | `/health` | Health check |
