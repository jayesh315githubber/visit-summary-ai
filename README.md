# Visit Summary AI

Clinical visit summary feature built with **LangGraph + Python**, mirroring EverBetter's `adk-agent-service` but using LangGraph + GPT-4o instead of Google ADK + Gemini.

## Architecture

```
React (frontend :5173)
      │ HTTP
      ▼
Node.js Express (node-backend :3001)
      │ HTTP
      ▼
Python FastAPI + LangGraph (python-service :8000)
      │
      ▼
GPT-4o-mini (OpenAI)
```

## LangGraph Pipeline (6 nodes)

| Node | Mirrors EverBetter | What it does |
|---|---|---|
| `prepare_input` | ADK message processing | Validates + cleans transcript |
| `route_intent` | `ClinicalOrchestrator.detectIntent()` | LLM classifies query intent |
| `extract_entities` | AWS Comprehend Medical | Extracts diagnoses, meds, symptoms |
| `fetch_data` | ADK `FunctionTool` calls | Fetches encounters, labs, care plan, transcripts |
| `generate_summary` | `ClinicalSummaryAgent` | Generates 5-section SOAP note |
| `validate_output` | Implicit ADK validation | Checks completeness, retries if needed |

## Prerequisites

- Python 3.11+
- Node.js 18+
- OpenAI API key
- LangSmith API key (free at [smith.langchain.com](https://smith.langchain.com))

## Setup & Run

### 1. Python Service

```bash
cd python-service
pip install .
cp .env.example .env
# Edit .env — add OPENAI_API_KEY and LANGCHAIN_API_KEY
python main.py
# Runs on http://localhost:8000
```

### 2. Node.js Backend

```bash
cd node-backend
npm install
cp .env.example .env
npm run dev
# Runs on http://localhost:3001
```

### 3. React Frontend

```bash
cd frontend
npm install
npm run dev
# Runs on http://localhost:5173
```

## Usage

1. Open `http://localhost:5173`
2. Select a patient from the dropdown
3. Paste a clinical transcript OR click "Load sample transcript"
4. Click "Generate Clinical Summary"
5. See the structured SOAP note appear with 5 sections

## Check LangSmith Traces

Every run is traced at [smith.langchain.com](https://smith.langchain.com) under project `visit-summary-ai`.

Each trace shows:
- All 6 nodes with inputs/outputs
- Token usage per node
- Latency per node
- Retry loops when output was incomplete

## Project Structure

```
visit-summary-ai/
├── python-service/         Python FastAPI + LangGraph AI logic
│   ├── app/
│   │   ├── graph.py        StateGraph assembly
│   │   ├── prompts.py      All PromptTemplates
│   │   ├── models/         State, Request, Response models
│   │   ├── nodes/          6 async node functions
│   │   └── tools/          4 LangChain @tool functions
│   ├── mock_data/          Synthetic patient data (JSON)
│   └── main.py             FastAPI entry point
│
├── node-backend/           Node.js Express proxy
│   └── src/
│       ├── routes/         POST /api/summarize
│       └── middleware/     Error handler
│
└── frontend/               React + Vite UI
    └── src/
        ├── components/     TranscriptInput, SummaryOutput, StatusPanel
        ├── hooks/          useSummary (fetch + step tracking)
        └── App.tsx         Two-column layout
```
