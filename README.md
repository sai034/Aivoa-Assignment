# AIVOA — AI-Powered Customer Complaint Management System

> Round 1 Full-Stack Developer Assessment · Pharmaceutical Quality Management System (QMS) for **API** (Active Pharmaceutical Ingredient) & **FDF** (Finished Dosage Form) manufacturers.

A **Customer Complaint** module for a pharma QMS, driven by the **AIVOA Copilot** — a
stateful **LangGraph** agent on **Groq `gemma2-9b-it`**. A quality officer simply talks
to the Copilot: paste a customer email or attach a PDF and it **parses the complaint,
populates the structured form, and generates an initial risk assessment**. They can then
**correct any field conversationally** ("*ah sorry, the batch number is BMX240602 and the
affected quantity is 48 capsules*") and the agent updates exactly those fields — before
committing the record to the QMS ledger.

<p align="center"><em>React + Redux · FastAPI · LangGraph · Groq · MySQL/PostgreSQL · Tailwind CSS · Google Inter</em></p>

---

## ✨ Features (follows the demo workflow)

- **Chat-first intake (AIVOA Copilot).** Paste a raw complaint email/text, or attach a **PDF / DOCX / TXT / EML** — the Copilot extracts every field and fills the form on the left.
- **Initial risk assessment**, generated with the parse: **Severity**, **Suggested Next Action**, and an **Initial Risk Assessment** narrative — shown in a dedicated panel in the form.
- **Conversational correction (stateful).** Follow-up messages like "*change the quantity to 50 kg (2 HDPE Drum)*" update only the mentioned fields; the changed fields **highlight** and the Copilot confirms what it changed.
- **Ask questions** about the on-screen complaint (risk, completeness, next steps).
- **Status workflow** — `Pending Triage` → `● Ready to Commit` after parsing → **Commit to QMS Ledger** → `Committed`, browsable in the Complaints drawer.
- **Bonus AI tools:** **duplicate detection** (flags near-duplicate saved complaints by batch/product/description), a **completeness note** folded into the parse reply, and **AI risk classification / CAPA-style next action**.

### The QMS complaint record
| Section | Fields |
|--------|--------|
| Origin & Customer | Complaint Source, Customer Name |
| Product & Batch | Product Name, Product Strength/Grade, Batch/Lot Number, Affected Quantity, Manufacturing Date, Expiry Date |
| Facility & Material Impact | Originating Site Block, Impacted Non-Product Materials (NPM) |
| Defect Analysis | Complaint Category, Complaint Description |
| **AI Copilot Risk Assessment** | Severity (Suggested), Suggested Next Action, Initial Risk Assessment |

---

## 🏗️ Architecture

```
┌────────────────────────────┐         ┌──────────────────────────────────────────┐
│   React + Redux Toolkit     │  HTTP   │            FastAPI (Python)                │
│   (Vite, TypeScript,        │ ──────► │  /api/complaints    CRUD (SQLAlchemy)      │
│    Tailwind, Inter)         │         │  /api/ai/copilot      ┐                     │
│  • ComplaintForm            │ ◄────── │  /api/ai/copilot-file ┴─► LangGraph agent  │
│  • CopilotPanel (chat)      │  JSON   │  /api/vocabulary          (Groq gemma2-9b) │
│  • Redux slices + thunks    │         │                                            │
└────────────────────────────┘         └───────────────┬────────────────────────────┘
                                                        │
                          ┌─────────────────────────────▼─────────────────────────────┐
                          │            AIVOA Copilot — LangGraph StateGraph            │
                          │                                                            │
                          │                    ┌──► parse   (extract + risk assess)    │
                          │   START ─► route ──┼──► update  (apply field correction)   │
                          │                    └──► answer  (answer a question)  ─► END │
                          └─────────────────────────────┬─────────────────────────────┘
                                                        │
                                       ┌────────────────▼─────────────────┐
                                       │  Groq LLM  ⟷  deterministic mock  │
                                       │  (graceful fallback, no key req.) │
                                       └───────────────────────────────────┘
                                                        │
                                              MySQL / PostgreSQL / SQLite
```

### The Copilot LangGraph (`backend/app/ai/graph.py`)
A compiled **`StateGraph`** with **conditional routing** on the user's intent:

- **`route`** — classifies each turn as `parse`, `update`, or `question`, then branches via `add_conditional_edges`.
- **`parse`** — extracts the full complaint record **and** the risk assessment from the message/document.
- **`update`** — merges a conversational correction into the current record and reports exactly which fields changed (this is the stateful part — the agent receives the form's current state each turn).
- **`answer`** — answers a question about the complaint on screen.

Every node first attempts a real **Groq** call and **gracefully falls back to
deterministic heuristics** (`app/ai/mock.py`) when no key is set or a call fails — so the
*entire* workflow (parse → correct → commit) is demonstrable offline. Duplicate detection
lives in `app/ai/assistant.py`. If `langgraph` can't be imported, a sequential runner with
the same `.invoke()` contract keeps the API working.

> **Live vs. Demo mode** — the Copilot header shows **`● Live LLM`** when a Groq key is
> configured and **`● Demo mode`** otherwise.

---

## 🧰 Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18, **Redux Toolkit**, TypeScript, Vite, **Tailwind CSS**, **Google Inter**, lucide-react |
| Backend | **Python**, **FastAPI**, SQLAlchemy 2.0, Pydantic v2 |
| AI | **LangGraph**, **langchain-groq**, **Groq `gemma2-9b-it`** (also supports `llama-3.3-70b-versatile`) |
| Database | **MySQL / PostgreSQL** (SQLite by default for zero-config local dev) |
| Docs parsing | pypdf, python-docx, stdlib `email` |

---

## 🚀 Getting Started

**Prerequisites:** Python 3.11+ (tested through 3.14) and Node.js 18+.

### 1) Backend
```bash
cd backend
python -m venv .venv
# Windows:  .venv\Scripts\activate       macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env          # then edit .env (see below)
uvicorn app.main:app --reload --port 8000
```
Backend runs at **http://localhost:8000** — interactive API docs at **/docs**.

#### Configure `.env`
```env
GROQ_API_KEY=          # https://console.groq.com/keys — blank = deterministic DEMO mode
GROQ_MODEL=gemma2-9b-it
DATABASE_URL=sqlite:///./complaints.db
# PostgreSQL:  postgresql+psycopg://user:pass@localhost:5432/aivoa
# MySQL:       mysql+pymysql://user:pass@localhost:3306/aivoa
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```
> Using Postgres/MySQL? Uncomment the matching driver in `requirements.txt`
> (`psycopg[binary]` or `PyMySQL`) and set `DATABASE_URL`. Tables auto-create on startup.

### 2) Frontend
```bash
cd frontend
npm install
npm run dev
```
Open **http://localhost:5173**. Vite proxies `/api` to the backend (no CORS setup in dev).

### 3) Try the demo flow
1. In the Copilot, click **“Try: discoloration complaint”** (or paste your own), then send.
   → the form fills and the status flips to **● Ready to Commit**.
2. Send a correction: *“ah sorry the batch number is BMX240602 and affected quantity is 48 capsules”*.
   → those two fields update and highlight.
3. Or drag **`backend/samples/complaint_foreign_matter_report.docx`** onto the Copilot to parse a document.
4. Click **Commit to QMS Ledger**, then open **Complaints**.

---

## 📁 Project Structure
```
backend/
  app/
    main.py            # FastAPI app + CORS + startup
    config.py          # env settings (pydantic-settings)
    database.py        # SQLAlchemy engine/session (DB-agnostic)
    models.py          # Complaint ORM model
    schemas.py         # Pydantic schemas + controlled vocabularies + FIELD_KEYS
    routers/
      complaints.py    # CRUD + /vocabulary
      ai.py            # /ai/copilot, /ai/copilot-file, /ai/status
    ai/
      graph.py         # ⭐ Copilot LangGraph (route → parse/update/answer)
      llm.py           # Groq client + robust JSON parsing
      prompts.py       # router / parse / update / answer prompts
      mock.py          # deterministic offline fallback (parse/update/answer)
      assistant.py     # duplicate detection
      document_parser.py  # PDF/DOCX/TXT/EML → text
  samples/             # realistic pharma complaint email + .docx report
frontend/src/
  App.tsx              # layout, header, toast, drawer
  store/               # Redux Toolkit slices + thunks (complaint, ai)
  api/client.ts        # typed API client
  components/          # ComplaintForm, CopilotPanel, Field, SavedComplaintsDrawer, Toast
```

---

## 🔌 API Reference (summary)
| Method | Endpoint | Purpose |
|--------|----------|---------|
| `GET`  | `/api/vocabulary` | Controlled lists for the dropdowns |
| `GET`  | `/api/complaints` | List committed complaints |
| `POST` | `/api/complaints` | Commit a complaint (auto `CMP-YYYY-NNNN`) |
| `POST` | `/api/ai/copilot` | One Copilot turn (routes to parse / update / question) |
| `POST` | `/api/ai/copilot-file` | Parse an uploaded complaint document |
| `GET`  | `/api/ai/status` | AI mode, model, and graph backend |

---

## 🧭 Key Design Decisions
- **A routing LangGraph, not a linear pipeline.** Modelling intent (`parse`/`update`/`question`) as a `route` node with conditional edges is what makes the *conversational correction* workflow possible and keeps the agent easy to extend.
- **Stateful by contract.** The current form state is sent to the agent every turn, so an `update` is a precise, minimal merge — mirrored in the UI by highlighting only the changed fields.
- **Graceful degradation everywhere.** No Groq key, a failed LLM call, or a missing `langgraph` install never breaks the demo; the app switches to deterministic logic and labels the mode in the UI.
- **Controlled vocabularies + `FIELD_KEYS`** are a single source of truth shared across extraction, dropdowns, and validation.
- **Responsive, accessible Tailwind UI** — equal-height two-panel desktop layout that stacks cleanly to 320px, smooth transitions, reduced-motion support, and change-provenance highlighting.

---

## 📹 Demo Video & Notes
- The walkthrough covers all AI tools, the frontend workflow, the code/architecture, the LangGraph implementation, and key design decisions.
- Production-grade OCR is out of scope; scanned-image PDFs yield little text — paste the text instead.
- AI outputs (severity, next action, risk assessment) are decision-support suggestions and are labelled as requiring QA confirmation.
