"""Run the native PDF parser outside the API process."""

import json
import re
import sys

import pymupdf


def extract(raw):
    with pymupdf.open(stream=raw, filetype="pdf") as pdf:
        if pdf.needs_pass or not 1 <= len(pdf) <= 300:
            raise ValueError()
        pages = []
        ocr = []
        for i, page in enumerate(pdf, 1):
            text = page.get_text(sort=True)
            if len(text.strip()) < 25 and page.get_images():
                if page.rect.get_area() > 1500000:
                    raise ValueError()
                text = page.get_text(
                    textpage=page.get_textpage_ocr(dpi=200, full=True, language="eng")
                )
                ocr.append(i)
                if len(text.strip()) < 25:
                    raise ValueError()
            pages.append(text)
        if len("".join(pages)) > 1500000 or not re.search(
            "[a-zA-Z]{4}", "".join(pages)
        ):
            raise ValueError()
        return pages, ocr


if __name__ == "__main__":
    if sys.platform == "linux":
        import resource

        resource.setrlimit(resource.RLIMIT_AS, (1536 * 1024**2,) * 2)
        resource.setrlimit(resource.RLIMIT_CPU, (90, 90))
    print(json.dumps(extract(sys.stdin.buffer.read())))
