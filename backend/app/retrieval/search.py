"""Local sentence embeddings plus database full-text search with reciprocal rank fusion."""

import re
import threading

import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

from ..db.postgres import Postgres

ort.disable_telemetry_events()
options = ort.SessionOptions()
options.intra_op_num_threads = 2
model = ort.InferenceSession(
    "models/model_quantized.onnx", options, providers=["CPUExecutionProvider"]
)
tokenizer = Tokenizer.from_file("models/tokenizer.json")
tokenizer.enable_truncation(max_length=256)
tokenizer.enable_padding()
gate = threading.BoundedSemaphore(1)


def embed(strings):
    with gate:
        for start in range(0, len(strings), 4):
            tokens = tokenizer.encode_batch(strings[start : start + 4])
            ids = np.array([t.ids for t in tokens], dtype=np.int64)
            mask = np.array([t.attention_mask for t in tokens], dtype=np.int64)
            out = model.run(
                None,
                {
                    "input_ids": ids,
                    "attention_mask": mask,
                    "token_type_ids": np.zeros_like(ids),
                },
            )[0]
            pooled = (out * mask[:, :, None]).sum(axis=1)
            normalized = pooled / np.maximum(
                np.linalg.norm(pooled, axis=1, keepdims=True), 1e-9
            )
            yield from normalized.astype("float32")


def rank(c, q, doc=None, kind=None, k=8):
    filters = "1=1" if doc else "d.latest=1"
    args = []
    if doc:
        filters += " and d.id=?"
        args.append(doc)
    if kind:
        filters += " and d.kind=?"
        args.append(kind)
    join = " from chunks h join documents d on h.doc=d.id "
    tokens = list(dict.fromkeys(re.findall(r"\w{3,}", q.lower())))[:50]
    expr = " OR ".join('"' + word + '"' for word in tokens)
    v = next(embed([q]))
    if isinstance(c, Postgres):
        query = " | ".join(tokens)
        lex = (
            [
                r[0]
                for r in c.execute(
                    "select h.id"
                    + join
                    + "cross join to_tsquery('english',?) q where "
                    + filters
                    + " and to_tsvector('english',h.body) @@ q order by ts_rank_cd(to_tsvector('english',h.body),q) desc,h.id limit 60",
                    [query, *args],
                )
            ]
            if tokens
            else []
        )
        rows = c.execute(
            "select h.id,1-(h.vector <=> ?::vector) as score"
            + join
            + "where "
            + filters
            + " order by score desc,h.id limit 60",
            [str(v.tolist()), *args],
        )
        top = [(r[1], r[0]) for r in rows if r[1] > 0.28]
    else:
        lex = (
            [
                r[0]
                for r in c.execute(
                    "select h.id"
                    + join
                    + "join terms on terms.rowid=h.id where terms match ? and "
                    + filters
                    + " order by bm25(terms) limit 60",
                    [expr, *args],
                )
            ]
            if expr
            else []
        )
        cursor = c.execute("select h.id,h.vector" + join + "where " + filters, args)
        top = []
        while rows := cursor.fetchmany(1024):
            scores = (
                np.frombuffer(b"".join(r[1] for r in rows), dtype=np.float32).reshape(
                    len(rows), -1
                )
                @ v
            )
            top = sorted(
                top
                + [
                    (float(score), row[0])
                    for score, row in zip(scores, rows)
                    if score > 0.28
                ],
                reverse=True,
            )[:60]
    fused = {}
    for order in [lex, [i for _, i in top]]:
        for n, i in enumerate(order):
            fused[i] = fused.get(i, 0) + 1 / (20 + n)
    results = []
    for i in sorted(fused, key=fused.get, reverse=True)[:k]:
        results.append(
            dict(
                c.execute(
                    "select h.id,h.doc,h.page,h.body,d.title,d.kind,d.agency,d.url,d.format,d.reference"
                    + join
                    + "where h.id=?",
                    (i,),
                ).fetchone()
            )
        )
    return results


def controls(c, q):
    v = next(embed([q]))
    rows = []
    for row in c.execute("select * from controls"):
        item = dict(row)
        sim = float(np.frombuffer(item.pop("vector"), dtype=np.float32) @ v)
        if sim > 0.3:
            rows.append((sim, item))
    return [item for _, item in sorted(rows, key=lambda x: -x[0])[:4]]
