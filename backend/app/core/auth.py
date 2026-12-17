import hashlib
import hmac
import os
import secrets
import time
from typing import Annotated, Literal

from fastapi import HTTPException, Request, Response
from pydantic import BaseModel, Field, StringConstraints

from ..db.store import audit, db, digest

Name = Annotated[str, StringConstraints(pattern=r"^[a-z0-9][a-z0-9_.@-]{1,79}$")]


class Login(BaseModel):
    name: Name
    password: str = Field(min_length=12, max_length=200)


class Account(Login):
    role: Literal["admin", "analyst", "owner", "reviewer"]


def encode(password, salt=None):
    salt = salt or secrets.token_hex(16)
    key = hashlib.scrypt(
        password.encode(), salt=salt.encode(), n=2**15, r=8, p=3, maxmem=64 * 1024**2
    )
    return salt + "." + key.hex()


def bootstrap():
    with db(True) as c:
        if c.execute("select 1 from users").fetchone():
            return
        if not 12 <= len(os.getenv("RICE_ADMIN_PASSWORD", "")) <= 200:
            raise RuntimeError("Set RICE_ADMIN_PASSWORD to bootstrap the workspace")
        user = Account(
            name=os.getenv("RICE_ADMIN", "admin"),
            password=os.getenv("RICE_ADMIN_PASSWORD", ""),
            role="admin",
        )
        c.execute(
            "insert into users(name,role,password) values(?,?,?)",
            (user.name, user.role, encode(user.password)),
        )
        audit(c, "scheduler", "bootstrap", user.name)


def login(data: Login, request: Request, response: Response):
    ip = request.client.host
    ts = int(time.time())
    with db(True) as c:
        c.execute("delete from attempts where at<?", (ts - 300,))
        if (
            c.execute("select count(*) from attempts where ip=?", (ip,)).fetchone()[0]
            >= 12
        ):
            raise HTTPException(429, "Too many attempts. Wait five minutes.")
        attempt = c.execute(
            "insert into attempts(ip,at) values(?,?) returning rowid", (ip, ts)
        ).fetchone()[0]
        row = c.execute(
            "select * from users where name=? and active=1", (data.name,)
        ).fetchone()
    actual = encode(data.password, row["password"].split(".")[0] if row else None)
    if not row or not hmac.compare_digest(row["password"], actual):
        raise HTTPException(401, "Sign-in failed")
    token = secrets.token_urlsafe(40)
    with db(True) as c:
        c.execute("delete from attempts where rowid=?", (attempt,))
        if not c.execute(
            "select 1 from users where name=? and active=1 and password=?",
            (data.name, actual),
        ).fetchone():
            raise HTTPException(401, "Credentials changed. Sign in again.")
        c.execute("delete from sessions where expires<=?", (ts,))
        c.execute(
            "insert into sessions values(?,?,?)",
            (digest(token.encode()), data.name, ts + 28800),
        )
        audit(c, data.name, "sign_in", data.name)
    response.set_cookie(
        "rice",
        token,
        httponly=True,
        samesite="strict",
        secure=os.getenv("RICE_INSECURE_LOCAL") != "1",
        max_age=28800,
    )
    return {"name": data.name, "role": row["role"]}


def identity(request: Request):
    with db() as c:
        user = c.execute(
            "select users.name,role from sessions join users using(name) where active=1 and token=? and expires>?",
            (digest(request.cookies.get("rice", "").encode()), int(time.time())),
        ).fetchone()
    if user is None:
        raise HTTPException(401, "Sign in to continue")
    return dict(user)


def require(user, *roles):
    if user["role"] not in roles:
        raise HTTPException(403, "Insufficient permissions")
    return user["name"]
