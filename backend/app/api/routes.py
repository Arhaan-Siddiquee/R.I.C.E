import difflib
import os
import threading
from typing import Annotated, Literal
from urllib.parse import quote

from fastapi import APIRouter, Body, Depends, HTTPException, Query, Request, Response
from pydantic import BaseModel

from ..agents.analysis import analyze, configured
from ..core.auth import Account, Name, encode, identity, login, require
from ..db.store import allrows, audit, db, digest
from ..ingestion import sources
from ..retrieval.search import embed, rank
from ..workflow import review
from ..workflow.review import Decision, Draft, EvidenceDecision, Text, one

router = APIRouter(prefix="/api")
User = Annotated[dict, Depends(identity)]
router.post("/login")(login)


@router.post("/logout")
def logout(request: Request, response: Response, user: User):
    with db(True) as c:
        c.execute(
            "delete from sessions where token=?",
            (digest(request.cookies["rice"].encode()),),
        )
    response.delete_cookie("rice")
    return {"ok": True}


@router.post("/users")
def add_user(account: Account, user: User):
    actor = require(user, "admin")
    password = encode(account.password)
    with db(True) as c:
        c.execute(
            "insert into users(name,role,password) values(?,?,?)",
            (account.name, account.role, password),
        )
        audit(c, actor, "created_user", account.name, {"role": account.role})


@router.post("/users/{name}/reset")
def reset(
    name: Name,
    user: User,
    password: Annotated[str, Body(embed=True, min_length=12, max_length=200)],
):
    actor = require(user, "admin")
    value = encode(password)
    with db(True) as c:
        if not c.execute(
            "update users set password=? where name=?", (value, name)
        ).rowcount:
            raise HTTPException(404, "Unknown account")
        c.execute("delete from sessions where name=?", (name,))
        audit(c, actor, "credential_reset", name)


@router.get("/workspace")
def workspace(user: User):
    with db() as c:
        owner = user["role"] == "owner"
        params = [user["name"]] if owner else []
        tasks = allrows(
            c,
            "select * from tasks "
            + ("where owner=? " if owner else "")
            + "order by due",
            *params,
        )
        findings = allrows(
            c,
            """select f.*,h.doc,h.page,d.title,d.format,d.reference,d.latest,p.body as policy_text,
          p.doc as policy_doc,p.page as policy_page from findings f join chunks h on h.id=f.citation
          join documents d on d.id=h.doc left join chunks p on p.id=f.policy """
            + (
                "where f.id in (select finding from tasks where owner=?) "
                if owner
                else ""
            )
            + "order by f.id desc",
            *params,
        )
        return {
            "user": user,
            "ai": configured(),
            "internal": os.getenv("RICE_INCLUDE_INTERNAL") == "1",
            "users": allrows(c, "select name,role from users where active=1")
            if user["role"] == "admin"
            else [],
            "documents": allrows(
                c,
                "select id,title,agency,kind,origin,url,reference,issued,at,hash,format,previous,ocr,latest from documents order by id desc",
            ),
            "controls": allrows(
                c,
                "select id,name,owner,product,process,system,description from controls",
            ),
            "findings": findings,
            "tasks": tasks,
            "evidence": allrows(
                c,
                "select id,task,author,at,name,hash,decision,feedback,reviewer from evidence "
                + (
                    "where task in (select id from tasks where owner=?) "
                    if owner
                    else ""
                )
                + "order by id desc",
                *params,
            ),
            "monitored": c.execute("select count(*) from sources").fetchone()[0],
            "errors": allrows(
                c, "select url,title,error,checked from sources where error is not null"
            ),
            "feeds": allrows(c, "select * from feeds"),
            "syncing": sources.lock.locked(),
            "schedule": os.getenv("RICE_SYNC", "1") == "1",
        }


class Control(BaseModel):
    name: Text
    owner: Name
    product: Text
    process: Text
    system: Text
    description: Text


@router.post("/controls")
def control(data: Control, user: User):
    actor = require(user, "admin")
    v = next(embed([" ".join(data.model_dump().values())]))
    with db(True) as c:
        one(
            c,
            "select name from users where name=? and role='owner' and active=1",
            data.owner,
        )
        cid = c.execute(
            """insert into controls(name,owner,product,process,system,description,vector)
          values(:name,:owner,:product,:process,:system,:description,:vector) returning id""",
            dict(**data.model_dump(), vector=v.tobytes()),
        ).fetchone()[0]
        audit(c, actor, "registered_control", cid, data.model_dump())


@router.post("/sync")
def sync(user: User):
    actor = require(user, "admin", "analyst")
    if sources.lock.locked():
        raise HTTPException(409, "Sync running")
    with db(True) as c:
        audit(c, actor, "sync_requested", "feeds")
    threading.Thread(target=sources.sync, daemon=True).start()
    return {"requested": True}


@router.post("/import")
def fetch(user: User, url: Annotated[str, Body(embed=True, max_length=1500)]):
    actor = require(user, "admin", "analyst")
    return sources.ingest(actor, sources.validate(url), url=url)


@router.post("/documents")
def upload(
    user: User,
    title: Annotated[str, Query(min_length=3, max_length=350)],
    agency: Literal["RBI", "SEBI", "Internal"],
    raw: Annotated[bytes, Body(media_type="application/pdf")],
    prior: int | None = None,
):
    actor = require(user, "admin", "analyst")
    return sources.ingest(
        actor,
        agency,
        title,
        "policy" if agency == "Internal" else "circular",
        raw=raw,
        prior=prior,
    )


@router.get("/documents/{doc}")
def document(doc: int, user: User, compare: int | None = None):
    with db() as c:
        current = one(c, "select previous,agency from documents where id=?", doc)
        rows = allrows(
            c, "select id,page,body from chunks where doc=? order by id", doc
        )
        base = compare or current["previous"]
        diff = []
        if base:
            one(
                c,
                "select id from documents where id=? and agency=?",
                base,
                current["agency"],
            )
            before = [
                r[0]
                for r in c.execute(
                    "select body from chunks where doc=? order by id", (base,)
                )
            ]
            diff = list(
                difflib.unified_diff(
                    before,
                    [r["body"] for r in rows],
                    fromfile=str(base),
                    tofile=str(doc),
                    lineterm="",
                )
            )
        return {"passages": rows, "base": base, "diff": diff}


@router.get("/download/{kind}/{item}")
def download(kind: Literal["evidence", "documents"], item: int, user: User):
    with db() as c:
        if kind == "evidence":
            if user["role"] == "owner":
                one(
                    c,
                    "select e.id from evidence e join tasks t on t.id=e.task where e.id=? and t.owner=?",
                    item,
                    user["name"],
                )
            row = one(c, "select raw,name from evidence where id=?", item)
        else:
            row = one(
                c,
                "select raw,title||'.'||format as name from documents where id=?",
                item,
            )
    return Response(
        row["raw"],
        media_type="application/octet-stream",
        headers={
            "Content-Disposition": "attachment; filename*=UTF-8''"
            + quote(row["name"], safe="")
        },
    )


@router.get("/search")
def search(
    user: User,
    q: Annotated[str, Query(min_length=3, max_length=500)],
    doc: int | None = None,
):
    with db() as c:
        return rank(c, q, doc)


@router.post("/analyze/{doc}")
def analysis(
    doc: int,
    user: User,
    focus: Annotated[str, Body(embed=True, min_length=3, max_length=500)],
):
    return analyze(require(user, "analyst", "admin"), doc, focus)


@router.post("/findings")
def draft(plan: Draft, user: User):
    with db(True) as c:
        result = review.submit(c, require(user, "admin", "analyst"), plan)
        if not result:
            raise HTTPException(409, "This clause is already under review")
        return result


@router.post("/reviews/{fid}")
def decision(fid: int, data: Decision, user: User):
    review.decide(require(user, "reviewer"), fid, data)


@router.post("/tasks/{tid}/evidence")
def evidence(
    tid: int,
    user: User,
    name: Annotated[str, Query(min_length=1, max_length=220)],
    raw: Annotated[bytes, Body(media_type="application/pdf")],
):
    actor = require(user, "owner")
    with db() as c:
        one(c, "select id from tasks where id=? and owner=?", tid, actor)
    sources.parse_pdf(raw)
    review.evidence(actor, tid, name, raw)


@router.post("/tasks/{tid}/review")
def resolve(tid: int, data: EvidenceDecision, user: User):
    review.resolve(require(user, "reviewer"), tid, data)


@router.get("/audit")
def history(user: User, before: int = 2**62):
    require(user, "reviewer", "admin", "analyst")
    with db() as c:
        return allrows(
            c, "select * from audit where id<? order by id desc limit 100", before
        )
