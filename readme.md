<!--
  Maintainer note: items marked "Planned" or "In Progress" are intentionally conservative.
  Update the Status columns and evaluation table as features ship and results are measured.
  Replace placeholder GitHub usernames and the repository URL before publishing.
-->

<div align="center">

# 🛡️ RegTrace

### Regulatory Change Impact Agent

**Turn RBI / SEBI circulars into source-cited impact assessments, human-approved remediation plans, and audit-ready evidence.**

> **AI proposes. Humans govern. Compliance remains non-negotiable.**

<br />

![Python](https://img.shields.io/badge/Python-3.11+-0B1F3A?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-14B8A6?style=for-the-badge&logo=fastapi&logoColor=white)
![React / Next.js](https://img.shields.io/badge/React%20%2F%20Next.js-Frontend-2F6BFF?style=for-the-badge&logo=nextdotjs&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Database-336791?style=for-the-badge&logo=postgresql&logoColor=white)
![RAG](https://img.shields.io/badge/RAG-Source--Grounded-7C3AED?style=for-the-badge)
![LLM](https://img.shields.io/badge/LLM-Structured%20Outputs-7C3AED?style=for-the-badge)
![Docker](https://img.shields.io/badge/Docker-Containerized-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![License: MIT](https://img.shields.io/badge/License-MIT-14B8A6?style=for-the-badge)
![Status: Prototype](https://img.shields.io/badge/Status-Prototype%20%2F%20MVP-F59E0B?style=for-the-badge)

<br />

<div align="center">
  <img src="docs/assets/regtrace-banner.gif" alt="RegTrace animated product banner" width="100%" />
</div>

<br />

[Why RegTrace](#-why-regtrace-exists) •
[Walkthrough](#-product-walkthrough) •
[Capabilities](#-key-capabilities) •
[How It Works](#%EF%B8%8F-how-it-works) •
[Getting Started](#-getting-started) •
[Evaluation](#-evaluation) •
[Roadmap](#-roadmap)

</div>

---

## 🎯 Why RegTrace Exists

Compliance teams in banks, NBFCs, and fintechs receive a continuous stream of **circulars, amendments, FAQs, master directions, and consultation papers** from regulators such as the RBI and SEBI.

For every new document, a compliance team must manually work out:

- **What changed** compared to the existing rules
- **Which products, processes, and controls** are affected
- **Who owns** the remediation
- **What evidence** is required to prove compliance
- **When the work is due**

This work is **slow, fragmented, error-prone, and difficult to audit**. It typically lives across PDFs, emails, spreadsheets, and chat threads, with little traceability from a regulatory clause to the control that addresses it.

### How RegTrace helps

RegTrace converts a new circular into a **structured, source-cited impact assessment** and a **draft remediation workflow**, then routes everything through a compliance officer for review.

| Without RegTrace | With RegTrace |
|---|---|
| Manual reading of long circulars | AI extracts obligations with page-level citations |
| Impact tracked in spreadsheets and email | Structured impact matrix across products, processes, controls, and owners |
| Ownership and deadlines are informal | Tasks with named owners, due dates, and escalation |
| Evidence collected ad hoc | Evidence tied to each obligation and validated before closure |
| Audit trail reconstructed after the fact | Append-only log of sources, AI outputs, human decisions, and evidence |

> **Governance principle**
> RegTrace does **not** allow companies to bypass regulation. AI accelerates analysis and drafts remediation actions. A compliance officer approves the interpretation, ownership, priorities, and implementation plan. If an obligation is not remediated, it **remains open, escalates, and produces an audit-ready exception record**.

> ⚠️ **Status:** RegTrace is a **prototype / MVP**. It is not production-certified, not regulator-approved, and has not been deployed in a production enterprise environment.

---

## 🎬 Product Walkthrough

A guided look at the end-to-end flow, from circular upload to audit-ready closure.

### 1. Upload a circular

<div align="center">
  <img src="docs/assets/upload-circular.gif" alt="Upload a regulatory circular" width="85%" />
  <p><i>Upload an RBI/SEBI circular and let RegTrace extract source-grounded obligations.</i></p>
</div>

### 2. AI extracts obligations with citations

<div align="center">
  <img src="docs/assets/obligation-extraction.gif" alt="AI extracting obligations with page-level citations" width="85%" />
  <p><i>Each obligation links back to the exact page and clause it came from. Unsupported claims are flagged <code>Needs Human Review</code>.</i></p>
</div>

### 3. Generate the impact matrix

<div align="center">
  <img src="docs/assets/impact-analysis.gif" alt="Generating the regulatory impact matrix" width="85%" />
  <p><i>Map each obligation to affected products, processes, controls, systems, and owners.</i></p>
</div>

### 4. Human review and approval of the remediation plan

<div align="center">
  <img src="docs/assets/human-approval.gif" alt="Compliance officer reviewing and approving the remediation plan" width="85%" />
  <p><i>A compliance officer edits, approves, rejects, or escalates the AI-drafted plan.</i></p>
</div>

### 5. Create tasks and upload evidence

<div align="center">
  <img src="docs/assets/task-workflow.gif" alt="Creating remediation tasks and uploading evidence" width="85%" />
  <p><i>Approved plans become tasks with owners and deadlines. Closure requires validated evidence.</i></p>
</div>

### 6. View the audit trail and compliance dashboard

<div align="center">
  <img src="docs/assets/audit-trail.gif" alt="Viewing the immutable audit trail" width="85%" />
  <p><i>Trace every source document, AI output, human decision, and evidence file.</i></p>
</div>

<div align="center">
  <img src="docs/assets/dashboard.gif" alt="Compliance risk dashboard" width="85%" />
  <p><i>Track open obligations, overdue remediation, evidence gaps, and escalations in one place.</i></p>
</div>

> 🎞️ **Note on GIFs:** Walkthrough GIFs should be **short, clean, high-contrast screen recordings of real product flows**, not decorative animations. Keep each under ~15 seconds and ~5 MB, record at a consistent resolution, and use only synthetic demo data.

---

## ✨ Key Capabilities

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>📥 Regulatory Ingestion</h3>
      Upload RBI/SEBI circulars, policies, SOPs, and control registers.
    </td>
    <td width="50%" valign="top">
      <h3>🔎 Source-Grounded RAG</h3>
      Retrieve relevant clauses with page-level citations.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>📌 Obligation Extraction</h3>
      Identify regulatory obligations, effective dates, and required actions.
    </td>
    <td width="50%" valign="top">
      <h3>🗺️ Impact Mapping</h3>
      Map changes to products, processes, controls, systems, and owners.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>🛠️ Remediation Workflow</h3>
      Create tasks, assign owners, set deadlines, and collect evidence.
    </td>
    <td width="50%" valign="top">
      <h3>🧑‍⚖️ Human-in-the-Loop Governance</h3>
      Compliance officers review, edit, approve, reject, or escalate AI output.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>🧾 Audit Trail</h3>
      Maintain an immutable log of source documents, AI outputs, human decisions, and evidence.
    </td>
    <td width="50%" valign="top">
      <h3>📊 Risk Dashboard</h3>
      Track open obligations, overdue remediation, evidence gaps, and escalations.
    </td>
  </tr>
</table>

---

## ⚙️ How It Works

<div align="center">
  <img src="docs/assets/architecture.png" alt="RegTrace architecture" width="90%" />
</div>

### Pipeline

```text
Circular PDF / URL
      ↓
Parse + Metadata Extraction
      ↓
Chunking + Embeddings
      ↓
Hybrid Retrieval + Reranking
      ↓
LLM Obligation Extraction
      ↓
Structured Impact Matrix
      ↓
Human Review / Approval
      ↓
Tasks + Owners + Deadlines
      ↓
Evidence + Audit Trail
```

| Stage | What happens |
|---|---|
| **Parse + Metadata** | Extract text, page numbers, issuing regulator, circular number, date, and subject. |
| **Chunking + Embeddings** | Split documents into clause-aware chunks that retain page and section references. |
| **Hybrid Retrieval + Reranking** | Combine semantic and keyword retrieval, then rerank to surface the most relevant clauses and internal documents. |
| **LLM Obligation Extraction** | Generate structured obligations, effective dates, and required actions from retrieved context. |
| **Structured Impact Matrix** | Map obligations to products, processes, controls, systems, and owners. |
| **Human Review / Approval** | A compliance officer edits, approves, rejects, or escalates. |
| **Tasks + Evidence + Audit** | Approved plans become tracked tasks; evidence and every decision are logged. |

### Grounding rules

> **Every AI-generated claim must cite a source page or an internal document.**
> Claims that cannot be supported by retrieved sources are marked **`Needs Human Review`** and are never presented as compliance conclusions.

---

## 🔄 Core Workflow

```text
NEW → AI ANALYZED → PENDING REVIEW → APPROVED → TASKS CREATED
                             ↓
                       REJECTED / ESCALATED

APPROVED → IN PROGRESS → EVIDENCE SUBMITTED → CLOSED
```

| Principle | Meaning |
|---|---|
| **Approval scope** | Approval means approval of the **impact assessment and remediation plan**. |
| **No bypass** | Approval does **not** mean approval to bypass regulation. |
| **Overdue handling** | Obligations past their deadline become `OVERDUE` and **escalate**. |
| **Closure** | Closure requires **validated evidence**. |

---

## 🧰 Tech Stack

> Items marked **Planned** are not yet implemented. Update this table to match the current codebase.

| Layer | Technology | Status |
|---|---|---|
| **Backend** | Python, FastAPI | Core |
| **Frontend** | React / Next.js | Core |
| **Database** | PostgreSQL / SQLite | Core (PostgreSQL), Dev option (SQLite) |
| **Vector database** | Qdrant / Chroma / pgvector | Core (one backend); others Planned |
| **PDF parsing** | PyMuPDF / Unstructured | Core (PyMuPDF); Unstructured Planned |
| **LLM** | OpenAI / Anthropic / local models | Core (OpenAI); others Planned |
| **Authentication** | JWT / OAuth simulation | JWT: Core; OAuth simulation: Planned |
| **Deployment** | Docker, Render / Railway / Fly.io | Docker: Core; hosted deployment: Planned |
| **Evaluation** | Custom RAG evaluation harness | In Progress |

---

## 🗂️ Project Structure

```text
regtrace/
├── backend/                 # FastAPI application
│   ├── app/
│   │   ├── api/             # REST routes (circulars, obligations, tasks, audit)
│   │   ├── core/            # Config, security, auth, RBAC
│   │   ├── db/              # Models, sessions, migrations
│   │   ├── ingestion/       # PDF/URL parsing, metadata, chunking, embeddings
│   │   ├── retrieval/       # Hybrid search, reranking, citation resolution
│   │   ├── agents/          # Obligation extraction and impact-mapping prompts/chains
│   │   ├── workflow/        # State machine, tasks, escalation, evidence rules
│   │   └── audit/           # Append-only audit log services
│   └── tests/
├── frontend/                # React / Next.js UI
│   ├── app/                 # Routes and pages
│   ├── components/          # Impact matrix, review panel, dashboard, task views
│   └── lib/                 # API client and shared utilities
├── data/
│   ├── raw/                 # Public circulars and synthetic source documents
│   └── processed/           # Parsed text, chunks, and embeddings metadata
├── docs/                    # Documentation and README assets
│   └── assets/              # GIFs, banner, architecture diagram
├── eval/                    # Labeled questions, obligation sets, evaluation harness
├── scripts/                 # Seed data, ingestion, and utility scripts
├── docker/                  # Dockerfiles and compose configuration
├── .env.example
├── LICENSE
└── README.md
```

| Folder | Purpose |
|---|---|
| `backend/` | API, ingestion pipeline, retrieval, LLM chains, workflow engine, and audit services. |
| `frontend/` | Web UI for upload, review, approval, tasks, evidence, and dashboards. |
| `data/raw/` | Public RBI/SEBI circulars and synthetic internal documents. |
| `data/processed/` | Parsed and chunked artifacts generated by the ingestion pipeline. |
| `docs/` | Project documentation, diagrams, and walkthrough GIFs. |
| `eval/` | Labeled evaluation sets and scripts for retrieval and generation quality. |
| `scripts/` | Database seeding, ingestion helpers, and maintenance scripts. |
| `docker/` | Container definitions for local and hosted environments. |

---

## 🚀 Getting Started

### Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL 14+ (or SQLite for quick local development)
- A vector database (for example, Qdrant via Docker)
- An LLM provider API key

### 1. Clone the repository

```bash
git clone https://github.com/Arhaan-Siddiquee/regtrace.git
cd regtrace
```

### 2. Create a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
```

### 3. Install backend dependencies

```bash
pip install -r backend/requirements.txt
```

### 4. Configure environment variables

```bash
cp .env.example .env
```

Example `.env.example` (placeholders only, never commit real secrets):

```env
DATABASE_URL=postgresql://user:password@localhost:5432/regtrace
OPENAI_API_KEY=your_api_key_here
VECTOR_DB_URL=http://localhost:6333
JWT_SECRET=change_this_in_production
```

### 5. Start supporting services (optional, via Docker)

```bash
docker run -p 6333:6333 qdrant/qdrant
```

### 6. Run database migrations

```bash
cd backend
alembic upgrade head
```

### 7. Seed sample data

```bash
python ../scripts/seed_demo_data.py
```

### 8. Start the backend

```bash
uvicorn app.main:app --reload --port 8000
```

### 9. Start the frontend

```bash
cd ../frontend
npm install
npm run dev
```

### 10. Open the app

| Service | URL |
|---|---|
| Frontend | http://localhost:3000 |
| API docs (Swagger) | http://localhost:8000/docs |

---

## 🧪 Demo Data

This repository is designed to be safe to clone and run.

| Data type | Source |
|---|---|
| Regulatory circulars | **Publicly available** RBI / SEBI documents |
| Internal policies | **Synthetic** |
| Control registers | **Synthetic** |
| Product manuals | **Synthetic** |
| Users and tasks | **Synthetic** |

> 🔒 **No real customer data, confidential internal documents, or production credentials are included in this repository.**

---

## 📏 Evaluation

RegTrace treats evaluation as a first-class requirement. Retrieval and generation are measured **separately** so failures can be diagnosed at the right layer.

> Evaluation is currently **in progress**. Results will be published here once measured. No placeholder metrics are shown.

| Metric | What it measures | Result |
|---|---|---|
| **Retrieval Precision@5** | Share of top-5 retrieved chunks that are relevant | `In Progress` |
| **Retrieval Recall@5** | Share of relevant chunks found in the top 5 | `In Progress` |
| **Citation validity rate** | Share of citations that point to a real, supporting page/clause | `In Progress` |
| **Groundedness / faithfulness** | Whether generated statements are supported by retrieved sources | `In Progress` |
| **Answer relevance** | Whether the answer addresses the question asked | `In Progress` |
| **Hallucination rate** | Share of outputs containing unsupported claims | `In Progress` |
| **Obligation extraction quality** | Match against manually labeled obligations | `In Progress` |
| **Average latency** | End-to-end time per analysis request | `In Progress` |

### Methodology

- **20–30 manually labeled questions** with expected source clauses
- **10 manually labeled obligations** as the extraction reference set
- **Human review** of generated impact mappings
- **Separate evaluation** of retrieval quality and generation quality

Evaluation code and labeled sets live in [`eval/`](./eval).
---

## 🔐 Security and Responsible AI

| Area | Approach | Status |
|---|---|---|
| **Role-based access control** | Separate permissions for compliance officers, owners, and reviewers | Prototype |
| **Human-in-the-loop review** | No AI output becomes an approved plan without human action | Prototype |
| **Tenant isolation** | Logical separation of organization data | Planned |
| **PII redaction** | Detect and mask personal data before LLM calls | Planned |
| **Prompt-injection defenses** | Treat document content as untrusted; constrain outputs to structured schemas | Planned |
| **Immutable audit logs** | Append-only records of sources, AI outputs, decisions, and evidence | Prototype |
| **Data minimization** | Send only the minimum necessary context to the model | Planned |
| **Encryption** | TLS in transit; encryption at rest for stored documents and secrets | Planned |
| **No training on customer data** | Customer documents are not used to train or fine-tune models | Design principle |

> ⚠️ **Disclaimer**
> RegTrace is a **prototype**. It **does not provide legal advice** and **does not guarantee regulatory compliance**. All outputs must be reviewed and approved by qualified compliance professionals. Consult official regulator publications and legal counsel for authoritative interpretation.

---

## 💼 Business Case

### Value proposition

| Benefit | Description |
|---|---|
| ⚡ **Faster impact analysis** | Reduce time from circular release to a reviewable impact assessment. |
| ⏰ **Fewer missed deadlines** | Deadlines, owners, and escalations are tracked in one workflow. |
| 👤 **Clear accountability** | Every obligation has a named owner and an approval record. |
| 🧾 **Audit-ready evidence** | Evidence is linked to obligations and validated before closure. |
| 📊 **Better risk visibility** | Dashboards surface open, overdue, and escalated items. |

### Potential business model

- **Paid pilot** for compliance teams
- **Per-user or per-regulated-entity** pricing
- **API licensing** for RegTech, GRC, and financial-services platforms

> RegTrace is an early-stage prototype. No revenue, customers, or market traction are claimed.

---

## 🗺️ Roadmap

| Phase | Focus | Status |
|---|---|---|
| **Phase 1** | Core RAG impact-analysis prototype | 🟢 In Progress |
| **Phase 2** | Regulatory-change subscriptions and alerts | ⚪ Planned |
| **Phase 3** | Obligation graph and control mapping | ⚪ Planned |
| **Phase 4** | Evidence collection and control testing | ⚪ Planned |
| **Phase 5** | GRC and ticketing integrations | ⚪ Planned |
| **Phase 6** | Multi-regulator and multi-jurisdiction support | ⚪ Planned |

```text
Phase 1 ──▶ Phase 2 ──▶ Phase 3 ──▶ Phase 4 ──▶ Phase 5 ──▶ Phase 6
 RAG MVP     Alerts      Obligation   Evidence    GRC /       Multi-
                         graph        + testing   ticketing   regulator
```

---

## 👥 Team

<div align="center">

| | Role & Focus |
|---|---|
| **Sushil** | AI / RAG, retrieval, prompt engineering, evaluation, product narrative |
| **Arhaan** | Backend, database, workflow, dashboard, security, deployment |

[Sushil](https://github.com/Sushil2k4) •
[Arhaan](https://github.com/Arhaan-Siddiquee)

</div>

---

## 🤝 Contributing

Contributions, issues, and ideas are welcome.

1. Fork the repository and create a feature branch.
2. Keep changes focused and include tests where relevant.
3. Run linting and tests before opening a pull request.
4. Describe what changed and why in the pull request.

> 🚫 **Do not upload confidential documents, customer data, or real credentials** to issues, pull requests, or the repository. Use only public regulatory documents and synthetic data.

---

## 📄 License

![License: MIT](https://img.shields.io/badge/License-MIT-14B8A6?style=flat-square)

This project is licensed under the **MIT License**. See [`LICENSE`](LICENSE) for details.

Regulatory documents from the RBI, SEBI, or other sources may have their own usage terms. Use them only in accordance with the source website's terms.

---

<div align="center">

**RegTrace** · Regulatory Change Impact Agent

> **AI proposes. Humans govern. Compliance remains non-negotiable.**

</div>

## 🧠 What Makes RegTrace Different

Most AI compliance tools answer questions about regulations.

RegTrace is designed to support the **operational workflow that follows**.

| Generic RAG chatbot | RegTrace |
|---|---|
| Answers “What does this circular say?” | Identifies what must change, who must act, and by when |
| Produces free-form text | Produces a structured impact matrix and remediation plan |
| Often lacks traceability | Requires page-level or document-level citations |
| Ends at the answer | Creates tasks, owners, deadlines, evidence requirements, and escalation |
| Treats AI output as final | Keeps a human accountable for review and approval |
| Difficult to audit | Maintains a traceable record from source to decision to evidence |

RegTrace is not a compliance oracle. It is a governed compliance workflow layer.