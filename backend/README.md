# RegTrace Backend

The backend is a FastAPI service that powers document ingestion, retrieval-augmented analysis, compliance workflow management, and audit logging.

## Responsibilities

- Upload and process regulatory circulars.
- Extract document metadata and page-level text.
- Generate embeddings and store searchable document chunks.
- Retrieve relevant regulatory clauses and internal controls.
- Use an LLM to produce structured obligation and impact assessments.
- Manage human review, approval, task creation, and evidence collection.
- Maintain an audit trail for AI outputs and human decisions.

## Core Modules

| Module | Purpose |
|---|---|
| `app/api/` | REST API routes for circulars, obligations, tasks, reviews, and audit records |
| `app/core/` | Application configuration, security, authentication, and role-based access control |
| `app/db/` | Database models, sessions, migrations, and persistence logic |
| `app/ingestion/` | PDF/URL parsing, metadata extraction, chunking, and embedding generation |
| `app/retrieval/` | Hybrid search, reranking, citation resolution, and context assembly |
| `app/agents/` | Obligation-extraction and impact-mapping prompts, chains, and schemas |
| `app/workflow/` | State machine, task management, escalation, and evidence rules |
| `app/audit/` | Append-only audit logging services |

## API Overview

| Endpoint group | Purpose |
|---|---|
| `/circulars` | Upload, list, and inspect regulatory circulars |
| `/obligations` | View and manage extracted regulatory obligations |
| `/reviews` | Submit human review, approval, rejection, or escalation |
| `/tasks` | Create, assign, update, and close remediation tasks |
| `/evidence` | Upload and validate evidence for remediation tasks |
| `/audit` | Retrieve audit history for traceability |

## Design Rules

- AI output is a draft, not a final compliance decision.
- Every material AI claim must be traceable to a source.
- Human approval applies to the impact assessment and remediation plan, not to bypassing regulation.
- The workflow prevents silent closure of unresolved obligations.
- All state transitions and human decisions are recorded in the audit log.