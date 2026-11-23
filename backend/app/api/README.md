# API Layer

The API layer exposes RegTrace’s core capabilities through REST endpoints.

## Responsibilities

- Accept circular uploads and document URLs.
- Trigger ingestion, retrieval, and AI analysis workflows.
- Return structured impact assessments and citations.
- Support human review and approval actions.
- Manage remediation tasks and evidence uploads.
- Expose audit-history endpoints.

## Design Principles

- Keep route handlers thin; delegate business logic to service modules.
- Validate all request payloads with Pydantic schemas.
- Return consistent error responses.
- Enforce authentication and role-based authorization.
- Log significant state changes to the audit service.

## Main Resources

| Resource | Description |
|---|---|
| Circulars | Regulatory documents uploaded for analysis |
| Obligations | Extracted regulatory requirements and impact mappings |
| Reviews | Human decisions on AI-generated impact assessments |
| Tasks | Remediation actions assigned to owners |
| Evidence | Supporting artifacts required for task closure |
| Audit | Traceable history of system and human actions |