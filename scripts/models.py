"""Fetch only pinned MiniLM assets for offline inference."""

import hashlib
import shutil
from pathlib import Path
from urllib.request import urlopen

ASSETS = {
    "onnx/model_quantized.onnx": "afdb6f1a0e45b715d0bb9b11772f032c399babd23bfc31fed1c170afc848bdb1",
    "tokenizer.json": "da0e79933b9ed51798a3ae27893d3c5fa4a201126cef75586296df9b4d2c62a0",
}
for name, digest in ASSETS.items():
    path = Path("models") / Path(name).name
    path.parent.mkdir(exist_ok=True)
    if not path.exists():
        with (
            urlopen(
                "https://huggingface.co/Xenova/all-MiniLM-L6-v2/resolve/main/" + name,
                timeout=90,
            ) as response,
            path.open("wb") as target,
        ):
            shutil.copyfileobj(response, target)
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Invalid checksum for {path}")
