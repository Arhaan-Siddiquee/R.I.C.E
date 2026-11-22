# RegTrace Architecture

RegTrace is an AI-powered regulatory-change impact platform. It converts RBI/SEBI circulars into structured, source-cited impact assessments and routes remediation work through a human-governed workflow.

## Core Principle

**AI proposes. Humans govern. Compliance remains non-negotiable.**

RegTrace does not allow an organization to bypass regulation. The AI extracts obligations, maps impact, and drafts remediation actions. A compliance officer reviews and approves the interpretation, ownership, priorities, and implementation plan.

If an obligation is not remediated, it remains open, escalates, and produces an audit-ready exception record.

## High-Level Flow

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

## System Components

| Component | Responsibility |
|---|---|
| Backend API | Exposes REST endpoints for circulars, obligations, tasks, reviews, and audit records |
| Ingestion service | Parses PDFs and URLs, extracts metadata, chunks documents, and generates embeddings |
| Retrieval service | Performs hybrid keyword and semantic search, reranks results, and resolves citations |
| AI agent layer | Extracts obligations and maps regulatory impact using grounded prompts |
| Workflow engine | Manages review, approval, rejection, escalation, tasks, deadlines, and evidence |
| Audit service | Records source documents, AI outputs, human decisions, and evidence events |
| Frontend | Provides upload, review, dashboard, task-management, and audit-trail interfaces |
| Evaluation harness | Measures retrieval quality, groundedness, citation validity, and extraction accuracy |

## Data Flow

1. A compliance analyst uploads an RBI/SEBI circular or provides its URL.
2. The ingestion service extracts text, preserves page-level references, and attaches metadata.
3. The document is split into clause-aware chunks and embedded into a vector store.
4. The retrieval service searches both the circular and internal policy/control documents.
5. The AI agent produces a structured impact assessment.
6. Every obligation, control mapping, deadline, and recommendation includes a source citation.
7. A compliance officer reviews, edits, approves, rejects, or escalates the output.
8. Approved items create remediation tasks with owners, deadlines, and evidence requirements.
9. The audit service records every material action and decision.

## Grounding Rules

- Every AI-generated claim must cite a retrieved source.
- Citations must include the document ID, page number, and supporting text where available.
- Unsupported claims are marked `Needs Human Review`.
- The system does not autonomously declare compliance or approve regulatory exceptions.
- Deadlines are either extracted from the source or explicitly marked as `Not Specified`.
- Internal owners are selected from the configured control register, not invented by the model.

## Workflow States

```text
NEW → AI_ANALYZED → PENDING_REVIEW → APPROVED → TASKS_CREATED
                                ↓
                          REJECTED / ESCALATED

APPROVED → IN_PROGRESS → EVIDENCE_SUBMITTED → CLOSED
```

An overdue task becomes `OVERDUE` and remains open until evidence is validated.

## Security Model

- Role-based access control for analysts, reviewers, control owners, and administrators.
- Human-in-the-loop approval for high-impact compliance decisions.
- Tenant-aware data separation.
- No real customer data in the repository.
- Synthetic internal documents for demonstration and testing.
- Audit logging for AI outputs and human decisions.
- Prompt-injection defenses: document content is treated as untrusted input.

## Prototype Boundary

RegTrace is an MVP/prototype. It is not production-certified, regulator-approved, or deployed in a production enterprise environment. It does not provide legal advice or guarantee regulatory compliance.