"""Reproducible live retrieval check on public regulator documents, isolated from user data."""

import os
import tempfile
from pathlib import Path

from backend.app.db.store import db, init
from backend.app.ingestion.sources import discover, ingest
from backend.app.retrieval.search import rank

CASES = [
    (
        "RBI",
        "https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=12866",
        "periodic KYC notices",
        "three advance intimations",
    ),
    (
        "SEBI",
        "https://www.sebi.gov.in/legal/circulars/jun-2025/extension-towards-adoption-and-implementation-of-cybersecurity-and-cyber-resilience-framework-cscrf-for-sebi-regulated-entities-res-_94902.html",
        "extension deadline",
        "August 31, 2025",
    ),
]

if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        os.environ.pop("DATABASE_URL", None)
        os.environ.pop("RENDER", None)
        os.environ["RICE_DB"] = str(Path(folder) / "eval.sqlite")
        init()
        for regulator, url, query, expected in CASES:
            print(regulator, len(discover(regulator)), "discovered")
            doc = ingest("evaluation", regulator, url=url)
            with db() as c:
                hits = rank(c, query, doc, k=5)
                pos = next(
                    (i for i, h in enumerate(hits, 1) if expected in h["body"]), None
                )
                print(query, "first matching rank", pos)
                if not pos:
                    raise SystemExit(
                        "Expected phrase missing in top five. Check for revisions."
                    )
