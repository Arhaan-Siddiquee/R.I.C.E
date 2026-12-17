from datetime import date, datetime
from typing import Annotated, Literal
from zoneinfo import ZoneInfo

from fastapi import HTTPException
from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from ..db.store import audit, db, digest, now

Text = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=3, max_length=2000)
]


class Draft(BaseModel):
    model_config = ConfigDict(extra="forbid")
    citation: int
    quote: Text
    obligation: Text
    timing: Text
    impact: Text
    action: Text
    requirement: Text
    control: int | None
    policy: int | None


class Decision(BaseModel):
    decision: Literal["approve", "reject", "escalate"]
    reason: Text
    plan: Draft | None = None
    due: date | None = None
    priority: Literal["high", "medium", "low"] = "medium"


class EvidenceDecision(BaseModel):
    decision: Literal["validate", "return"]
    reason: Text
    evidence: int = Field(gt=0)


def one(c, sql, *params):
    r = c.execute(sql, params).fetchone()
    if not r:
        raise HTTPException(404, "Record not found")
    return dict(r)


def validate(c, plan):
    r = c.execute(
        "select body from chunks join documents d on doc=d.id where chunks.id=? and d.kind='circular'",
        (plan.citation,),
    ).fetchone()
    if not r or len(plan.quote) < 20 or plan.quote not in r[0]:
        raise ValueError("A verbatim clause of at least 20 characters is required")
    if plan.timing != "Not Specified" and plan.timing not in plan.quote:
        raise ValueError(
            "Timing must be quoted from the cited passage or Not Specified"
        )
    if (
        plan.policy is not None
        and not c.execute(
            "select 1 from chunks join documents d on doc=d.id where chunks.id=? and d.kind='policy' and latest=1",
            (plan.policy,),
        ).fetchone()
    ):
        raise ValueError("Select a current policy passage")
    if (
        plan.control is not None
        and not c.execute(
            "select 1 from controls where id=?", (plan.control,)
        ).fetchone()
    ):
        raise ValueError("Unknown control")


def submit(c, actor, plan, model=None):
    validate(c, plan)
    result = c.execute(
        """insert into findings(citation,quote,obligation,timing,impact,action,requirement,control,policy,status,author,model,created)
    values(:citation,:quote,:obligation,:timing,:impact,:action,:requirement,:control,:policy,'PENDING_REVIEW',:author,:model,:created)
    on conflict(citation,quote) do nothing returning id""",
        dict(**plan.model_dump(), author=actor, model=model, created=now()),
    )
    if row := result.fetchone():
        audit(
            c,
            actor,
            "draft",
            row[0],
            {"plan": plan.model_dump(), "model": model},
        )
        return row[0]


def today():
    return datetime.now(ZoneInfo("Asia/Kolkata")).date().isoformat()


def expire():
    with db(True) as c:
        for row in c.execute(
            "select * from tasks where status!='CLOSED' and overdue=0 and due<?",
            (today(),),
        ).fetchall():
            c.execute("update tasks set overdue=1 where id=?", (row["id"],))
            audit(c, "scheduler", "overdue_escalation", row["id"], dict(row))


def decide(actor, fid, decision):
    with db(True) as c:
        item = one(c, "select * from findings where id=?", fid)
        if item["status"] == "APPROVED":
            raise HTTPException(409, "Plan already approved")
        if decision.decision == "approve":
            plan = decision.plan
            if actor == item["author"]:
                raise HTTPException(403, "Another reviewer must approve this draft")
            if not plan or not plan.control or not decision.due:
                raise ValueError("A plan, control and due date are required")
            if plan.citation != item["citation"]:
                raise ValueError("Review cannot replace the source")
            validate(c, plan)
            owner = one(
                c,
                "select owner from controls join users on users.name=owner where controls.id=? and active=1",
                plan.control,
            )["owner"]
            c.execute(
                """update findings set quote=:quote, obligation=:obligation,timing=:timing,impact=:impact,
            action=:action,requirement=:requirement,control=:control,policy=:policy,status='APPROVED' where id=:id""",
                dict(**plan.model_dump(), id=fid),
            )
            task = c.execute(
                "insert into tasks(finding,due,owner,priority,status,reviewer) values(?,?,?,?,'IN_PROGRESS',?) returning id",
                (fid, decision.due.isoformat(), owner, decision.priority, actor),
            ).fetchone()[0]
            audit(c, actor, "task_created", task, {"finding": fid, "owner": owner})
        else:
            state = {"reject": "REJECTED", "escalate": "ESCALATED"}[decision.decision]
            c.execute("update findings set status=? where id=?", (state, fid))
        audit(c, actor, decision.decision, fid, decision.model_dump(mode="json"))
    expire()


def evidence(actor, tid, name, raw):
    with db(True) as c:
        task = one(c, "select * from tasks where id=?", tid)
        if actor != task["owner"]:
            raise HTTPException(403, "Only the assigned owner can submit evidence")
        if task["status"] != "IN_PROGRESS":
            raise HTTPException(409, "Task is not accepting evidence")
        sha = digest(raw)
        eid = c.execute(
            "insert into evidence(task,author,at,name,hash,raw) values(?,?,?,?,?,?) returning id",
            (tid, actor, now(), name, sha, raw),
        ).fetchone()[0]
        c.execute("update tasks set status='EVIDENCE_SUBMITTED' where id=?", (tid,))
        audit(
            c,
            actor,
            "evidence_submitted",
            tid,
            {"id": eid, "name": name, "sha256": sha},
        )


def resolve(actor, tid, decision):
    with db(True) as c:
        task = one(c, "select * from tasks where id=?", tid)
        last = c.execute(
            "select max(id) from evidence where task=?", (tid,)
        ).fetchone()[0]
        if task["status"] != "EVIDENCE_SUBMITTED" or last != decision.evidence:
            raise HTTPException(409, "Review the latest submitted evidence first")
        if actor == task["owner"]:
            raise HTTPException(403, "Independent review required")
        state = "CLOSED" if decision.decision == "validate" else "IN_PROGRESS"
        c.execute("update tasks set status=? where id=?", (state, tid))
        c.execute(
            "update evidence set decision=?,feedback=?,reviewer=? where id=?",
            (decision.decision, decision.reason, actor, last),
        )
        audit(c, actor, "evidence_" + decision.decision, tid, decision.model_dump())
