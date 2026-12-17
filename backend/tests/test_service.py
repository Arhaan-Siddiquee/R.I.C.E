"""Isolated database tests. Set RICE_TEST_PDF to run the live-document case."""

import hashlib
import json
import os
import secrets
import sqlite3
from pathlib import Path

import psycopg
import pytest
from fastapi.testclient import TestClient
from psycopg.conninfo import make_conninfo

from backend.app.agents.analysis import unsupported
from backend.app.db.store import db, digest
from backend.app.ingestion.sources import blocks, validate
from backend.app.main import app
from backend.app.workflow.review import Draft


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("RENDER", raising=False)
    test_url = os.getenv("RICE_TEST_POSTGRES")
    if test_url:
        schema = "rice_test_" + secrets.token_hex(8)
        with psycopg.connect(test_url) as conn:
            conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
            conn.execute(
                psycopg.sql.SQL("CREATE SCHEMA {}").format(
                    psycopg.sql.Identifier(schema)
                )
            )
        monkeypatch.setenv(
            "DATABASE_URL",
            make_conninfo(test_url, options=f"-c search_path={schema},public"),
        )
    monkeypatch.setenv("RICE_DB", str(tmp_path / "isolated.sqlite"))
    monkeypatch.setenv("RICE_SYNC", "0")
    monkeypatch.setenv("RICE_ADMIN_PASSWORD", secrets.token_hex(24))
    monkeypatch.delenv("RICE_INSECURE_LOCAL", raising=False)
    with TestClient(
        app, base_url="https://testserver", headers={"x-rice": "1"}
    ) as client:
        try:
            yield client
        finally:
            if test_url:
                with psycopg.connect(test_url) as conn:
                    conn.execute(
                        psycopg.sql.SQL("DROP SCHEMA {} CASCADE").format(
                            psycopg.sql.Identifier(schema)
                        )
                    )


def login(client, name="admin"):
    result = client.post(
        "/api/login", json={"name": name, "password": os.environ["RICE_ADMIN_PASSWORD"]}
    )
    assert result.status_code == 200, result.text
    assert (
        "HttpOnly" in result.headers["set-cookie"]
        and "Secure" in result.headers["set-cookie"]
    )


def test_ephemeral_disk_guard(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setenv("RENDER", "true")
    with pytest.raises(RuntimeError, match="DATABASE_URL"), db():
        pass


def test_session(client):
    assert client.get("/live").is_success
    assert client.get("/health").is_success
    assert client.get("/api/workspace").status_code == 401
    assert client.post("/api/login", headers={"x-rice": "0"}).status_code == 403
    login(client)
    assert client.get("/api/workspace").json()["documents"] == []
    assert client.post("/api/logout", json={}).is_success
    assert client.get("/api/workspace").status_code == 401


@pytest.mark.parametrize(
    "url",
    [
        "http://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=1",
        "https://www.sebi.gov.in@localhost/legal/circulars/a.html",
        "https://127.0.0.1/a.pdf",
        "https://www.sebi.gov.in/legal/circulars/../a.html",
        "https://www.rbi.org.in.evil.org/Scripts/NotificationUser.aspx?Id=12866",
    ],
)
def test_url_boundary(url):
    with pytest.raises(ValueError):
        validate(url)


def test_official_links():
    assert (
        validate("https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=12866")
        == "RBI"
    )
    assert (
        validate(
            "https://www.sebi.gov.in/sebi_data/attachdocs/jun-2025/1751286353420.pdf"
        )
        == "SEBI"
    )
    assert next(iter(blocks(["", "SEBI/HO/ ITD-1/ITD_CSC_EXT/P/CIR/2025/96"])))[0] == 2


def test_validation_and_trace(client):
    login(client)
    assert (
        client.post(
            "/api/documents?title=Invalid&agency=RBI",
            content=b"%PDF-",
            headers={"content-type": "application/pdf"},
        ).status_code
        == 422
    )
    assert (
        client.post("/api/import", json={"url": "https://localhost/"}).status_code
        == 422
    )
    for statement in ("delete from audit", "update audit set actor=''"):
        with (
            pytest.raises((sqlite3.IntegrityError, psycopg.IntegrityError)),
            db(True) as c,
        ):
            c.execute(statement)
    with db() as c:
        prev = ""
        for row in c.execute("select * from audit order by id"):
            assert prev == row["previous"]
            prev = digest(json.dumps(list(row)[1:-1]).encode())
            assert prev == row["hash"]


@pytest.mark.skipif(
    not os.getenv("RICE_TEST_PDF"), reason="requires SEBI circular 2025/96"
)
def test_real_pdf_workflow(client):
    raw = Path(os.environ["RICE_TEST_PDF"]).read_bytes()

    def post(path, **fields):
        r = client.post("/api/" + path, json=fields)
        assert r.status_code == 200, r.text
        return r.json()

    def state():
        return client.get("/api/workspace").json()

    def upload(path):
        return client.post(
            "/api/" + path, content=raw, headers={"content-type": "application/pdf"}
        )

    login(client)
    for role in ("reviewer", "owner", "analyst"):
        post("users", name=role, role=role, password=os.environ["RICE_ADMIN_PASSWORD"])
    post(
        "controls",
        name="CSCRF implementation",
        owner="owner",
        product="Information security",
        process="Compliance review",
        system="Control register",
        description="Track adoption of CSCRF and collect evidence",
    )
    login(client, "analyst")
    path = "documents?title=CSCRF&agency=SEBI"
    doc = upload(path).json()
    assert doc == upload(path).json()
    assert state()["documents"][0]["hash"] == hashlib.sha256(raw).hexdigest()
    assert client.get(f"/api/download/documents/{doc}").content == raw
    passage = client.get(
        "/api/search", params={"q": "extension deadline", "doc": doc}
    ).json()[0]
    assert passage["page"] == 2 and "extend" in passage["body"]
    plan = {
        "citation": passage["id"],
        "quote": passage["body"],
        "timing": "Not Specified",
        "obligation": passage["body"],
        "impact": "Review CSCRF timeline",
        "action": "Check applicability of extension",
        "requirement": "Retain reviewed circular",
        "policy": None,
        "control": 1,
    }
    assert unsupported(Draft(**{**plan, "action": "A penalty of 98989"}))
    for patch in (
        {"quote": "extension deadline extension deadline"},
        {"timing": "2099-01-01"},
        {"policy": passage["id"]},
        {"control": 999},
    ):
        assert client.post("/api/findings", json={**plan, **patch}).status_code == 422
    fid = post("findings", **plan)
    decision = {
        "decision": "approve",
        "reason": "Review applicability",
        "plan": plan,
        "due": "2025-09-30",
    }
    assert client.post(f"/api/reviews/{fid}", json=decision).status_code == 403
    login(client, "reviewer")
    post(f"reviews/{fid}", decision="escalate", reason="Verify scope")
    assert not state()["tasks"]
    post(f"reviews/{fid}", **decision)
    assert client.post(f"/api/reviews/{fid}", json=decision).status_code == 409
    task = state()["tasks"][0]
    assert task["overdue"] and task["owner"] == "owner"
    tid = task["id"]
    proof = {
        "evidence": 1,
        "reason": "Verified document retained",
        "decision": "validate",
    }
    assert client.post(f"/api/tasks/{tid}/review", json=proof).status_code == 409
    login(client, "owner")
    assert client.get("/api/audit").status_code == 403
    assert upload(f"tasks/{tid}/evidence?name=CSCRF.pdf").is_success
    assert client.post(f"/api/tasks/{tid}/review", json=proof).status_code == 403
    login(client, "reviewer")
    post(f"tasks/{tid}/review", **{**proof, "decision": "return"})
    login(client, "owner")
    assert upload(f"tasks/{tid}/evidence?name=CSCRF.pdf").is_success
    login(client, "reviewer")
    assert client.post(f"/api/tasks/{tid}/review", json=proof).status_code == 409
    post(f"tasks/{tid}/review", **{**proof, "evidence": 2})
    assert state()["tasks"][0]["status"] == "CLOSED"
    assert client.get("/api/download/evidence/2").content == raw
    assert "overdue_escalation" in [a["event"] for a in client.get("/api/audit").json()]


@pytest.mark.skipif(
    not (os.getenv("RICE_TEST_PDF") and os.getenv("RICE_TEST_BASE")),
    reason="requires both SEBI extensions",
)
def test_history_and_diff(client):
    login(client)

    def upload(path, prior=""):
        result = client.post(
            "/api/documents?title=CSCRF&agency=SEBI" + prior,
            content=Path(os.environ[path]).read_bytes(),
            headers={"content-type": "application/pdf"},
        )
        assert result.is_success, result.text
        return result.json()

    before = upload("RICE_TEST_BASE")
    after = upload("RICE_TEST_PDF", f"&prior={before}")
    docs = client.get("/api/workspace").json()["documents"]
    assert [d["latest"] for d in docs] == [1, 0]
    assert docs[0]["previous"] == before
    diff = client.get(f"/api/documents/{after}").json()["diff"]
    assert any(line.startswith("+") and "August 31, 2025" in line for line in diff)
    assert (
        client.get(f"/api/download/documents/{before}").content
        == Path(os.environ["RICE_TEST_BASE"]).read_bytes()
    )
    assert {p["doc"] for p in client.get("/api/search?q=CSCRF").json()} == {after}


def test_sebi_reference_formats():
    from backend.app.ingestion.sources import reference

    assert (
        reference("CIRCULAR HO/47/16/13(18)2026-MRD-POD1/I/27778/2026 December")
        == "HO/47/16/13(18)2026-MRD-POD1/I/27778/2026"
    )
    assert reference("SEBI/HO/ ITD-1/ITD_CSC_EXT/P/CIR/2025/96 June").endswith(
        "2025/96"
    )
    assert reference("RBI/2025-26/51 DOR") == "RBI/2025-26/51"


def test_deadline_and_exception_validation():
    from backend.app.agents.analysis import excluded_conflict, timing_in

    quote = "till August 31, 2025 to all REs, except Market Infrastructure Institutions (MIIs)"
    assert timing_in(quote, "Not Specified") == "till August 31, 2025"
    assert (
        timing_in(quote + " and until June 30, 2025", "Not Specified")
        == "Not Specified"
    )
    draft = Draft.model_construct(
        quote=quote,
        action="Review applicability",
        requirement="Check if all MIIs received extension",
    )
    assert excluded_conflict(draft)
    draft.requirement = "Verify the scope excluding MIIs"
    assert not excluded_conflict(draft)


def test_restart_persistence(client):
    from backend.app.core.auth import bootstrap
    from backend.app.db.store import init

    login(client)
    initial = client.get("/api/audit").json()
    init()
    bootstrap()
    assert client.get("/api/audit").json() == initial
    assert len([a for a in initial if a["event"] == "bootstrap"]) == 1
