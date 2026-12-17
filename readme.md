# R.I.C.E. · Regulatory Change Impact Agent

R.I.C.E. implements the RegTrace workflow for Indian financial services teams. Track RBI notifications and SEBI circulars, compare text, retrieve policy clauses and turn cited findings into reviewed tasks. A reviewer must validate evidence before closure.

**Decision support only.** No model can approve a plan or declare compliance. Verify scope, exceptions, effective dates and later amendments with the regulator and qualified counsel. This repository makes no production certification or regulator approval claim.

## Run the service

Use one container and one persistent volume per organization. React and FastAPI share an origin. The database, search index, originals, evidence and audit log live together in SQLite WAL mode. A separate vector service is unnecessary for this single-node design.

1. Set a unique initial `RICE_ADMIN_PASSWORD` of at least 12 characters in a secret manager. Default account name is admin. Only the first start creates the account. There is no public registration.
2. Set a model as described below. Without one, monitoring, search and manual reviews work and AI generation is unavailable.
3. Build and run from the repository root. Use an HTTPS reverse proxy for remote access. For loopback HTTP only, include the local flag shown below.

```bash
docker build -t rice .
docker run --rm -p 127.0.0.1:8000:8000 -v rice-data:/data \
  -e RICE_ADMIN_PASSWORD -e OPENAI_API_KEY -e RICE_INSECURE_LOCAL=1 rice
```

Open http://127.0.0.1:8000. Use the Controls tab to create separate analyst, reviewer and owner accounts. Register controls with product, system, process and owner. Use unique initial passwords and distribute them securely. Resetting an account password revokes its sessions.

### Local development

Python 3.12, Node 24, SQLite with FTS5 and English Tesseract data are required. Run the following with the initial administrator secret exported in your shell.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r backend/requirements.lock
python scripts/models.py
(cd frontend && npm ci && npm run build)
RICE_INSECURE_LOCAL=1 uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

### Model and data handling

- For hosted structured generation set OPENAI_API_KEY. RICE_MODEL defaults to gpt-4.1-mini. The application sends the focus and up to eight retrieved circular passages to the Chat Completions endpoint with storage disabled.
- For a trusted private llama-cpp-python server set RICE_LOCAL_URL to the base URL including /v1 and set RICE_MODEL to its model alias. This takes precedence, never forwards the OpenAI key and uses one top passage per focused request for smaller models. The server must support JSON grammar. Keep this endpoint on a trusted network.
- RICE_INCLUDE_INTERNAL defaults to 0. Enabling it sends up to three matching policy passages and four control records to the selected model. Review data transfer rules first. Uploaded circulars are eligible even with this option off. No automatic PII redaction. Evidence files never enter model prompts.
- MiniLM embeddings run locally using the [Xenova ONNX conversion](https://huggingface.co/Xenova/all-MiniLM-L6-v2) with checksum checks at build time. Keep regulatory and internal documents out of Git. Review third-party software and document licenses before distribution.

## Working with sources

The scheduler checks the current [RBI notifications](https://www.rbi.org.in/Scripts/NotificationUser.aspx) and [SEBI circulars](https://www.sebi.gov.in/sebiweb/home/HomeAction.do?doListing=yes&sid=1&ssid=7&smid=0) lists every 15 minutes. Each pass processes up to four due sources per regulator. New links enter a durable queue. Successful links become eligible for refresh after 24 hours and failures after one hour. Check Overview for failures. Set RICE_SYNC=0 for manual checks. This is bounded polling of public listings. It cannot guarantee full historical coverage or immediate detection. Backfill missing items by official link or PDF.

- In Documents, import an official URL or a PDF of up to 15 MiB and 300 pages. Use Internal for policies and SOPs. Verify extracted identifiers and dates against the original. OCR is English and used for image pages with little extractable text. HTML fallback for RBI is labelled HTML.
- The same link with changed indexed content creates a revision. Select a baseline to compare separate publications. A text diff does not establish legal supersession. Select Replaces for a new version of a user upload. Old sources and existing tasks remain reviewable.
- Search uses BM25 and semantic similarity. Analyze a focused question or draft from a specific passage. Repeat for other topics. Retrieval is selective and can miss annexures, qualifications and cross-references. AI drafts retain the source wording. Map controls and edit proposed work during review. Unsupported references and invalid timing are withheld. A matching quote alone cannot establish semantic correctness.
- Only reviewers can approve, reject or escalate a draft. Approval requires a registered control and internal due date. Regulatory timing stays separate. The control owner submits PDF evidence. A reviewer can return it with feedback or validate it. Overdue tasks create an in-app escalation event based on India time. No external notifications are sent.

## Railway and operations

Deploy this private GitHub repository from its root with the Dockerfile and railway.toml. Mount an encrypted persistent volume at /data **before first start**. Set the bootstrap and model secrets as service variables, enable HTTPS and keep one always-on replica. Leave RICE_INSECURE_LOCAL unset. Check /health and sign-in after rollout. Do not run multiple writers or an ephemeral production volume.

Back up with SQLite's online backup API, including the originals stored as blobs. Encrypt backups outside the service and test restore on an isolated volume. Monitor capacity, HTTP errors, queue failures and overdue records. The audit table rejects updates and deletes and links records by SHA-256. Protect and export independent backups because a privileged database operator can still rewrite history. Before sensitive use enforce perimeter access, malware controls, retention and independent security and privacy review. Authorized workspace members share the document corpus. Isolate organizations by deployment.

## Verification

```bash
python -m pip install pytest==9.2.0 httpx2==2.18.1
python -m pytest -q backend/tests
python -m eval.check
```

The first command after installation runs offline unit and API tests after building the UI and fetching model assets. Two further cases require the unmodified [March 2025 PDF](https://www.sebi.gov.in/sebi_data/attachdocs/mar-2025/1743165410313.pdf) and [June 2025 PDF](https://www.sebi.gov.in/sebi_data/attachdocs/jun-2025/1751286353420.pdf) in RICE_TEST_BASE and RICE_TEST_PDF respectively. These use a disposable database. The live evaluation checks retrieval against [RBI/2025-26/51](https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=12866) and SEBI's June extension. Two historical examples are smoke checks only. They are insufficient to estimate legal accuracy or recall.

## Contributors

[Sushil](https://github.com/Sushil2k4) · AI, retrieval and evaluation
[Arhaan](https://github.com/Arhaan-Siddiquee) · Backend, workflow, dashboard and deployment
