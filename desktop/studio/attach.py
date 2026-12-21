"""Turn chat attachments into text, with the standard library only.

Pictures are sent to the model as pictures; documents are read here:
plain text files as-is, and the Office formats (docx, xlsx, pptx) by
parsing the XML inside their zip container. Nothing is written to disk
and nothing is executed.
"""

from __future__ import annotations

import io
import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree

MAX_FILE_BYTES = 4 * 1024 * 1024
MAX_TEXT_CHARS = 60_000

TEXT_SUFFIXES = {
    "", ".txt", ".md", ".markdown", ".csv", ".tsv", ".json", ".jsonl", ".log",
    ".py", ".js", ".mjs", ".ts", ".jsx", ".tsx", ".vue", ".svelte", ".sh",
    ".ps1", ".bat", ".cmd", ".ini", ".cfg", ".toml", ".yaml", ".yml", ".xml",
    ".html", ".css", ".sql", ".rs", ".go", ".java", ".c", ".h", ".cpp", ".hpp",
    ".rb", ".php", ".r", ".m", ".swift", ".kt", ".env", ".gitignore",
}


class AttachError(RuntimeError):
    pass


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _xml(data: bytes) -> ElementTree.Element:
    return ElementTree.fromstring(data)


def _docx(data: bytes) -> str:
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        root = _xml(zf.read("word/document.xml"))
    lines = []
    for para in root.iter():
        if _local(para.tag) != "p":
            continue
        parts = []
        for node in para.iter():
            name = _local(node.tag)
            if name == "t" and node.text:
                parts.append(node.text)
            elif name == "tab":
                parts.append("\t")
            elif name == "br":
                parts.append("\n")
        lines.append("".join(parts))
    return "\n".join(lines)


def _xlsx(data: bytes) -> str:
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        names = set(zf.namelist())
        shared: list[str] = []
        if "xl/sharedStrings.xml" in names:
            for si in _xml(zf.read("xl/sharedStrings.xml")):
                if _local(si.tag) != "si":
                    continue
                shared.append("".join(t.text or "" for t in si.iter() if _local(t.tag) == "t"))
        titles: list[str] = []
        if "xl/workbook.xml" in names:
            titles = [
                node.get("name") or f"Sheet {i + 1}"
                for i, node in enumerate(_xml(zf.read("xl/workbook.xml")).iter())
                if _local(node.tag) == "sheet"
            ]
        sheets = sorted(
            (n for n in names if re.match(r"xl/worksheets/sheet\d+\.xml$", n)),
            key=lambda n: int(re.search(r"(\d+)\.xml$", n).group(1)),
        )
        out = []
        for idx, sheet in enumerate(sheets):
            title = titles[idx] if idx < len(titles) else f"Sheet {idx + 1}"
            rows = []
            for row in _xml(zf.read(sheet)).iter():
                if _local(row.tag) != "row":
                    continue
                cells = []
                for cell in row:
                    if _local(cell.tag) != "c":
                        continue
                    kind = cell.get("t") or ""
                    value = ""
                    if kind == "inlineStr":
                        value = "".join(t.text or "" for t in cell.iter() if _local(t.tag) == "t")
                    else:
                        raw_el = next((x for x in cell if _local(x.tag) == "v"), None)
                        if raw_el is not None:
                            raw = raw_el.text or ""
                            if kind == "s":
                                try:
                                    value = shared[int(raw)]
                                except (ValueError, IndexError):
                                    value = raw
                            else:
                                value = raw
                    cells.append(value.replace("\n", " "))
                if any(cells):
                    rows.append("\t".join(cells))
            out.append(f"## {title}\n" + "\n".join(rows))
        return "\n\n".join(out)


def _pptx(data: bytes) -> str:
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        slides = sorted(
            (n for n in zf.namelist() if re.match(r"ppt/slides/slide\d+\.xml$", n)),
            key=lambda n: int(re.search(r"(\d+)\.xml$", n).group(1)),
        )
        out = []
        for idx, name in enumerate(slides):
            lines = []
            for para in _xml(zf.read(name)).iter():
                if _local(para.tag) != "p":
                    continue
                text = "".join(t.text or "" for t in para.iter() if _local(t.tag) == "t")
                if text.strip():
                    lines.append(text)
            if lines:
                out.append(f"## Slide {idx + 1}\n" + "\n".join(lines))
        return "\n\n".join(out)


OFFICE = {".docx": _docx, ".xlsx": _xlsx, ".pptx": _pptx}


def extract(name: str, data: bytes) -> str:
    """Readable text from an attached document, capped at MAX_TEXT_CHARS."""
    if len(data) > MAX_FILE_BYTES:
        raise AttachError(f"Keep attachments under {MAX_FILE_BYTES // (1024 * 1024)} MB.")

    suffix = Path(name or "file").suffix.lower()
    if suffix in OFFICE:
        try:
            text = OFFICE[suffix](data)
        except (zipfile.BadZipFile, KeyError, ElementTree.ParseError) as exc:
            raise AttachError(
                f"Could not read {name}: it is not a valid {suffix[1:].upper()} file."
            ) from exc
    elif suffix in TEXT_SUFFIXES:
        text = data.decode("utf-8", "replace")
    elif suffix == ".pdf":
        raise AttachError("PDF is not supported yet: export it as text or DOCX first.")
    else:
        raise AttachError(
            f"{suffix} files are not supported. Attach text files or DOCX, XLSX, PPTX; "
            "pictures go in the picture field."
        )

    text = text.strip()
    if not text:
        raise AttachError(f"{name} has no readable text.")
    if len(text) > MAX_TEXT_CHARS:
        text = text[:MAX_TEXT_CHARS] + f"\n\n[...truncated at {MAX_TEXT_CHARS} characters]"
    return text
