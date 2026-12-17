import json
import logging
import os
import re
import subprocess
import sys
import threading
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urljoin, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from lxml import html

from ..db.postgres import Postgres
from ..db.store import audit, db, digest, now
from ..retrieval.search import embed

FEEDS = {
    "RBI": "https://www.rbi.org.in/Scripts/NotificationUser.aspx",
    "SEBI": "https://www.sebi.gov.in/sebiweb/home/HomeAction.do?doListing=yes&sid=1&ssid=7&smid=0",
}
LIMIT = 15 * 1024 * 1024
lock = threading.Lock()
parser_limit = threading.BoundedSemaphore(1)


def clean(s):
    return " ".join(s.split())


def validate(url):
    u = urlsplit(url)
    if u.scheme != "https" or re.search(r"[\s\\#]", url) or len(url) > 1500:
        raise ValueError("Use an official HTTPS circular link")
    if (
        u.netloc in ("www.rbi.org.in", "rbi.org.in")
        and re.fullmatch(r"/scripts/notificationuser.aspx", u.path, re.IGNORECASE)
        and re.fullmatch(r"id=\d+(&mode=0)?", u.query, re.IGNORECASE)
    ):
        return "RBI"
    if (
        u.netloc == "rbidocs.rbi.org.in"
        and re.fullmatch(r"/rdocs/[\w/-]+\.pdf", u.path, re.IGNORECASE)
        and not u.query
    ):
        return "RBI"
    if (
        u.netloc in ("www.sebi.gov.in", "sebi.gov.in")
        and re.fullmatch(
            r"/(legal/circulars/[\w/-]+\.html|sebi_data/attachdocs/[\w/-]+\.pdf)",
            u.path,
            re.IGNORECASE,
        )
        and not u.query
    ):
        return "SEBI"
    raise ValueError(
        "Use an RBI notification, SEBI circular or official attachment URL"
    )


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def fetch(url):
    opener = build_opener(NoRedirect)
    for _ in range(4):
        if url not in FEEDS.values():
            validate(url)
        try:
            with opener.open(
                Request(
                    url, headers={"User-Agent": "RICE/1.0 Regulatory document monitor"}
                ),
                timeout=35,
            ) as resp:
                data = resp.read(LIMIT + 1)
                if len(data) > LIMIT:
                    raise ValueError("Source exceeds 15 MiB")
                return data
        except HTTPError as e:
            if e.code in (301, 302, 303, 307, 308) and e.headers.get("Location"):
                url = urljoin(url, e.headers["Location"])
                continue
            raise ValueError(f"Regulator returned HTTP {e.code}") from e
        except (URLError, OSError) as e:
            raise ValueError("Regulator connection failed") from e
    raise ValueError("Too many redirects")


def discover(agency):
    base = FEEDS[agency]
    tree = html.fromstring(fetch(base).decode("utf-8", "replace"))
    result = {}
    for a in tree.xpath("//a[@href]"):
        url = urljoin(base, a.get("href"))
        try:
            tag = validate(url)
        except ValueError:
            continue
        if tag == agency and ".pdf" not in url.lower() and clean(a.text_content()):
            result[url] = clean(a.text_content())
    if not result:
        raise ValueError("No circular links found. Check regulator page layout.")
    return result


def remote(url, title):
    agency = validate(url)
    data = fetch(url)
    if data.startswith(b"%PDF-"):
        return title or url.split("/")[-1], url, data, None
    tree = html.fromstring(data.decode("utf-8", "replace"))
    if agency == "SEBI":
        for iframe in tree.xpath("//iframe[@src]"):
            files = parse_qs(urlsplit(iframe.get("src")).query).get("file", [])
            if files:
                target = urljoin(url, files[0])
                if validate(target) != agency:
                    raise ValueError("Unexpected PDF host")
                return (
                    title or clean(tree.xpath("string(//h1)")),
                    target,
                    fetch(target),
                    None,
                )
    else:
        body = tree.xpath("//tr[@class='tablecontent2']//table[@class='td']")
        links = tree.xpath(
            "//table[@class='tablebg']//a[starts-with(@id,'APDF')]/@href"
        )
        if body:
            title = title or clean(
                body[0].xpath(
                    "string(ancestor::tr[@class='tablecontent2']/preceding-sibling::tr[1])"
                )
            )
        if links:
            pdf = urljoin(url, links[0])
            try:
                if validate(pdf) == agency:
                    raw = fetch(pdf)
                    if raw.startswith(b"%PDF-"):
                        return title, pdf, raw, None
            except ValueError:
                pass
        if body:
            text = "\n".join(
                clean(p.text_content())
                for p in body[0].xpath(
                    ".//p|.//li|.//td[not(.//p or .//li or .//table)]"
                )
            )
            if len(text) > 150 and "RBI/" in text:
                return title, url, data, [text]
    raise ValueError("Could not establish authoritative document content")


def parse_pdf(raw):
    if not raw.startswith(b"%PDF-") or len(raw) > LIMIT:
        raise ValueError("A PDF of at most 15 MiB is required")
    with parser_limit:
        try:
            p = subprocess.run(
                [sys.executable, str(Path(__file__).with_name("parse.py"))],
                env={
                    k: v
                    for k, v in os.environ.items()
                    if k
                    in (
                        "PATH",
                        "TESSDATA_PREFIX",
                        "SYSTEMROOT",
                        "LANG",
                        "LD_LIBRARY_PATH",
                    )
                },
                input=raw,
                capture_output=True,
                timeout=110,
                check=True,
            )
            return json.loads(p.stdout)
        except (subprocess.SubprocessError, ValueError) as e:
            raise ValueError(
                "Cannot read PDF. Check encryption, page count or OCR quality."
            ) from e


def blocks(pages):
    for page, text in enumerate(pages, 1):
        for part in re.split(
            r"\n\s*(?=(?:\d{1,3}[.)]|[a-z]\)|\([a-zivx]+\))\s)|\n\s*\n", text
        ):
            words = part.split()
            for offset in range(0, len(words), 130):
                yield page, " ".join(words[offset : offset + 145])


def reference(header):
    match = re.search(
        r"\b(?:RBI/(?:[A-Z]+/)?\d{4}-\d{2}/\d+|SEBI/[\w./ -]{1,95}?/\d{4}/\d+|(?:SEBI/)?HO/[\w()/.-]+/I/\d+/\d{4})",
        header,
    )
    return match[0] if match else None


def ingest(actor, agency, title="", kind="circular", url=None, raw=None, prior=None):
    origin = url
    pages = None
    if url:
        title, url, raw, pages = remote(url, title)
    fmt = "html" if pages else "pdf"
    sha = digest(raw)
    with db() as c:
        if origin:
            old = c.execute(
                "select id,hash,format from documents where origin=? and latest=1",
                (origin,),
            ).fetchone()
            if old and old["hash"] == sha:
                return old["id"]
            if old and old["format"] == "pdf" and pages:
                raise ValueError("Original PDF unavailable. Retaining last PDF.")
            prior = old["id"] if old else None
        else:
            same = c.execute(
                "select id from documents where hash=? and kind=? and agency=? and origin is null and latest=1",
                (sha, kind, agency),
            ).fetchone()
            if same:
                return same[0]
    ocr = []
    if not pages:
        pages, ocr = parse_pdf(raw)
    pieces = list(blocks(pages))
    if not pieces or len(pieces) > 6000:
        raise ValueError("Unsupported document length")
    header = clean(pages[0])[:900]
    ref = reference(header)
    issued = re.search(
        r"\b(?:[A-Z][a-z]{2,8} \d{1,2},? \d{4}|\d{1,2} [A-Z][a-z]{2,8},? \d{4})\b",
        header,
    )
    if prior:
        with db() as c:
            if (
                [
                    r[0]
                    for r in c.execute(
                        "select body from chunks where doc=? order by id", (prior,)
                    )
                ]
                == [p[1] for p in pieces]
                and origin
                and fmt == old["format"]
            ):
                return prior
    vectors = list(embed([p[1] for p in pieces]))
    with db(True) as c:
        if (
            prior
            and not c.execute(
                "update documents set latest=0 where id=? and kind=? and agency=? and origin is not distinct from ? and latest=1",
                (prior, kind, agency, origin),
            ).rowcount
        ):
            raise ValueError(
                "Select a current version with matching type and regulator"
            )
        if (
            origin
            and c.execute(
                "select 1 from documents where origin=? and latest=1", (origin,)
            ).fetchone()
        ):
            raise ValueError("Source changed concurrently. Retry.")
        doc = c.execute(
            "insert into documents(title,agency,kind,origin,url,reference,issued,at,hash,raw,format,previous,ocr) values(?,?,?,?,?,?,?,?,?,?,?,?,?) returning id",
            (
                title or url,
                agency,
                kind,
                origin,
                url,
                ref,
                issued[0] if issued else None,
                now(),
                sha,
                raw,
                fmt,
                prior,
                json.dumps(ocr),
            ),
        ).fetchone()[0]
        if isinstance(c, Postgres):
            c.executemany(
                "insert into chunks(doc,page,body,vector) values(?,?,?,?::vector)",
                (
                    (doc, page, body, str(v.tolist()))
                    for (page, body), v in zip(pieces, vectors)
                ),
            )
        else:
            save_sqlite_chunks(c, doc, pieces, vectors)

        audit(
            c,
            actor,
            "revision" if prior else "ingested",
            doc,
            {"sha256": sha, "previous": prior, "url": url, "ocr": ocr},
        )
        if origin:
            c.execute(
                "insert into sources(url,agency,title,checked,next) values(?,?,?,?,?) on conflict(url) do nothing",
                (origin, agency, title, now(), time.time() + 86400),
            )
        return doc


def sync(batch=4):
    if not lock.acquire(False):
        return
    try:
        for agency in FEEDS:
            error = None
            try:
                items = discover(agency)
                with db(True) as c:
                    c.executemany(
                        "insert into sources(url,agency,title) values(?,?,?) on conflict(url) do nothing",
                        [(url, agency, title) for url, title in items.items()],
                    )
            except Exception as exc:
                logging.getLogger(__name__).exception("Discovery failed")
                error = str(exc)[:200]
            with db(True) as c:
                c.execute(
                    "insert into feeds values(?,?,?) on conflict(agency) do update set checked=excluded.checked,error=excluded.error",
                    (agency, now(), error),
                )
            with db() as c:
                pending = c.execute(
                    "select * from sources where agency=? and next<=? order by next,rowid limit ?",
                    (agency, time.time(), batch),
                ).fetchall()
            for row in pending:
                error = None
                try:
                    ingest("scheduler", agency, row["title"], url=row["url"])
                except Exception as exc:
                    logging.getLogger(__name__).exception("Source failed")
                    error = (
                        str(exc)[:200]
                        if isinstance(exc, ValueError)
                        else "Processing failed"
                    )
                with db(True) as c:
                    c.execute(
                        "update sources set checked=?,error=?,next=? where url=?",
                        (
                            now(),
                            error,
                            time.time() + (3600 if error else 86400),
                            row["url"],
                        ),
                    )
    finally:
        lock.release()


def save_sqlite_chunks(c, doc, pieces, vectors):
    for (page, body), v in zip(pieces, vectors):
        cid = c.execute(
            "insert into chunks(doc,page,body,vector) values(?,?,?,?)",
            (doc, page, body, v.tobytes()),
        ).lastrowid
        c.execute("insert into terms(rowid,body) values(?,?)", (cid, body))
