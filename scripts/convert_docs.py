"""Chuyển đổi tài liệu gốc trong docs/nguon/ sang Markdown gọn nhẹ tại docs/md/."""

from __future__ import annotations

import argparse
from html.parser import HTMLParser
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET
import zipfile


class _HtmlToMdParser(HTMLParser):
    """Trích xuất nội dung chính từ HTML sang Markdown đơn giản."""

    def __init__(self) -> None:
        super().__init__()
        self._parts: list[str] = []
        self._skip_depth = 0
        self._prefix = ""

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in ("script", "style"):
            self._skip_depth += 1
            return
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self._prefix = "#" * int(tag[1]) + " "
        elif tag == "li":
            self._prefix = "- "

    def handle_endtag(self, tag: str) -> None:
        if tag in ("script", "style") and self._skip_depth > 0:
            self._skip_depth -= 1
            return
        if tag in ("p", "div", "li", "h1", "h2", "h3", "h4", "h5", "h6", "tr"):
            self._parts.append("\n")
            self._prefix = ""

    def handle_data(self, data: str) -> None:
        if self._skip_depth > 0:
            return
        text = " ".join(data.split())
        if not text:
            return
        if self._prefix:
            self._parts.append(self._prefix)
            self._prefix = ""
        self._parts.append(text + " ")

    def result(self) -> str:
        return "".join(self._parts)


def clean_markdown(text: str) -> str:
    """Chuẩn hóa xuống dòng và gom các dòng trống dư thừa."""
    lines = [line.rstrip() for line in text.replace("\r\n", "\n").split("\n")]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip() + "\n"


def _format_docx_table(table: object) -> list[str]:
    """Định dạng một bảng Word thành bảng Markdown."""
    rows = [[cell.text.strip().replace("\n", " ") for cell in row.cells] for row in table.rows]
    if not rows:
        return []
    header = "| " + " | ".join(rows[0]) + " |"
    sep = "| " + " | ".join("---" for _ in rows[0]) + " |"
    body = ["| " + " | ".join(r) + " |" for r in rows[1:]]
    return [header, sep, *body, ""]


def convert_docx(path: Path) -> str:
    """Chuyển file .docx sang Markdown dựa trên python-docx."""
    from docx import Document

    doc = Document(str(path))
    out: list[str] = []
    for para in doc.paragraphs:
        text = para.text.strip()
        if not text:
            continue
        style = (para.style.name or "").lower()
        match = re.match(r"heading\s+(\d)", style)
        prefix = "#" * min(int(match.group(1)), 6) + " " if match else ""
        out.append(prefix + text)
    for table in doc.tables:
        out.extend(_format_docx_table(table))
    return clean_markdown("\n\n".join(out))


def _slide_number(name: str) -> int:
    match = re.search(r"slide(\d+)\.xml$", name)
    return int(match.group(1)) if match else 0


def convert_pptx(path: Path) -> str:
    """Chuyển file .pptx sang Markdown bằng thư viện chuẩn zipfile + xml."""
    ns = {"a": "http://schemas.openxmlformats.org/drawingml/2006/main"}
    out: list[str] = []
    with zipfile.ZipFile(path) as archive:
        slides = sorted(
            (n for n in archive.namelist() if re.match(r"ppt/slides/slide\d+\.xml$", n)),
            key=_slide_number,
        )
        for idx, slide_name in enumerate(slides, start=1):
            root = ET.fromstring(archive.read(slide_name))
            lines = [
                "".join(t.text or "" for t in p.findall(".//a:t", ns)).strip()
                for p in root.findall(".//a:p", ns)
            ]
            body = [line for line in lines if line]
            if body:
                out.append(f"## Slide {idx}\n\n" + "\n".join(body))
    return clean_markdown("\n\n".join(out))


def convert_html(path: Path) -> str:
    """Chuyển file .html/.htm sang Markdown gọn."""
    parser = _HtmlToMdParser()
    parser.feed(path.read_text(encoding="utf-8", errors="replace"))
    parser.close()
    return clean_markdown(parser.result())


def convert_pdf(path: Path) -> str:
    """Chuyển file .pdf sang Markdown nếu máy đã cài pypdf."""
    try:
        from pypdf import PdfReader
    except ImportError as exc:
        raise RuntimeError(
            "Chưa cài pypdf để tách .pdf tự động (chạy 'pip install pypdf' hoặc yêu cầu trợ lý đọc trực tiếp file PDF)."
        ) from exc
    reader = PdfReader(str(path))
    pages = [
        f"## Trang {idx}\n\n{(page.extract_text() or '').strip()}"
        for idx, page in enumerate(reader.pages, start=1)
    ]
    return clean_markdown("\n\n".join(pages))


def convert_text(path: Path) -> str:
    """Chuẩn hóa file văn bản/dữ liệu (.txt, .md, .csv, .json, .yaml) sang Markdown."""
    chunks: list[str] = []
    with path.open("r", encoding="utf-8", errors="replace") as handle:
        for line in handle:
            chunks.append(line)
    content = "".join(chunks).strip()
    ext = path.suffix.lower().lstrip(".")
    if ext in ("csv", "json", "yaml", "yml"):
        return clean_markdown(f"```{ext}\n{content}\n```")
    return clean_markdown(content)


CONVERTERS = {
    ".docx": convert_docx,
    ".pptx": convert_pptx,
    ".html": convert_html,
    ".htm": convert_html,
    ".pdf": convert_pdf,
    ".txt": convert_text,
    ".md": convert_text,
    ".csv": convert_text,
    ".json": convert_text,
    ".yaml": convert_text,
    ".yml": convert_text,
}


IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".gif"}
ZIP_PLAIN_EXTS = {".md", ".txt"}
ZIP_TEXT_LANG = {
    ".js": "javascript", ".py": "python", ".sql": "sql", ".xml": "xml",
    ".json": "json", ".yaml": "yaml", ".yml": "yaml", ".html": "html",
    ".htm": "html", ".ps1": "powershell", ".sh": "bash", ".conf": "nginx",
    ".example": "dotenv", ".css": "css",
}
MAX_ZIP_ENTRY_BYTES = 2 * 1024 * 1024


def _safe_zip_rel(name: str) -> Path | None:
    rel = Path(name)
    if rel.is_absolute() or ".." in rel.parts or not rel.parts:
        return None
    return rel


def _is_zip_text(rel: Path) -> bool:
    ext = rel.suffix.lower()
    return ext in ZIP_PLAIN_EXTS or ext in ZIP_TEXT_LANG or rel.name == "Dockerfile"


def _format_zip_text(rel: Path, raw: str) -> str:
    ext = rel.suffix.lower()
    if ext in ZIP_PLAIN_EXTS:
        return clean_markdown(raw)
    lang = ZIP_TEXT_LANG.get(ext, "dockerfile" if rel.name == "Dockerfile" else "")
    return clean_markdown(f"```{lang}\n{raw.strip()}\n```")


def _write_zip_entry(archive: zipfile.ZipFile, info: zipfile.ZipInfo, dst_root: Path) -> str:
    rel = _safe_zip_rel(info.filename)
    if info.is_dir() or rel is None:
        return ""
    if not _is_zip_text(rel) or info.file_size > MAX_ZIP_ENTRY_BYTES:
        return f"- `{info.filename}` ({info.file_size} bytes, bỏ qua chuyển nội dung)"
    raw = archive.read(info).decode("utf-8", errors="replace")
    target = (dst_root / rel).with_name(rel.name + ".md") if rel.suffix.lower() != ".md" else dst_root / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(f"<!-- Nguồn trong zip: {info.filename} -->\n\n" + _format_zip_text(rel, raw), encoding="utf-8")
    return f"- `{info.filename}` -> `{target.relative_to(dst_root).as_posix()}`"


def convert_zip(src: Path, dst_root: Path, force: bool = False) -> str:
    """Giải nén và chuyển các tệp văn bản trong .zip sang thư mục Markdown."""
    index_path = dst_root / "INDEX.md"
    if not force and index_path.exists() and index_path.stat().st_mtime >= src.stat().st_mtime:
        return "skipped"
    dst_root.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(src) as archive:
        lines = [line for info in archive.infolist() if (line := _write_zip_entry(archive, info, dst_root))]
    index_path.write_text(f"<!-- Nguồn: {src.name} -->\n\n# Mục lục {src.name}\n\n" + "\n".join(lines) + "\n", encoding="utf-8")
    return "converted"


def convert_file(src: Path, dst: Path, force: bool = False) -> str:
    """Chuyển một file nguồn sang file Markdown đích. Trả về 'converted' hoặc 'skipped'."""
    ext = src.suffix.lower()
    if ext in IMAGE_EXTS:
        return "skipped"
    converter = CONVERTERS.get(ext)
    if converter is None:
        raise ValueError(f"Chưa hỗ trợ định dạng '{ext}'")
    if not force and dst.exists() and dst.stat().st_mtime >= src.stat().st_mtime:
        return "skipped"
    dst.parent.mkdir(parents=True, exist_ok=True)
    header = f"<!-- Nguồn: {src.name} -->\n\n"
    dst.write_text(header + converter(src), encoding="utf-8")
    return "converted"


def convert_directory(src_dir: Path, dst_dir: Path, force: bool = False) -> tuple[int, int, list[str]]:
    """Chuyển toàn bộ tài liệu hợp lệ trong src_dir sang dst_dir."""
    if not src_dir.exists():
        return 0, 0, [f"Không tìm thấy thư mục nguồn: {src_dir}"]
    converted = 0
    skipped = 0
    errors: list[str] = []
    for item in sorted(src_dir.rglob("*")):
        if not item.is_file() or item.name.startswith("."):
            continue
        rel = item.relative_to(src_dir)
        try:
            if item.suffix.lower() == ".zip":
                status = convert_zip(item, dst_dir / rel.with_suffix(""), force=force)
            else:
                status = convert_file(item, dst_dir / rel.with_suffix(".md"), force=force)
            converted += int(status == "converted")
            skipped += int(status == "skipped")
        except Exception as exc:
            errors.append(f"{item.name}: {exc}")
    return converted, skipped, errors


def main(argv: list[str] | None = None) -> int:
    """Điểm vào dòng lệnh."""
    parser = argparse.ArgumentParser(description="Chuyển tài liệu sang Markdown gọn nhẹ.")
    parser.add_argument("--src", type=Path, default=Path("docs/nguon"))
    parser.add_argument("--dst", type=Path, default=Path("docs/md"))
    parser.add_argument("--force", action="store_true", help="Ghi đè lại toàn bộ file .md đích.")
    args = parser.parse_args(argv)
    converted, skipped, errors = convert_directory(args.src, args.dst, force=args.force)
    print(f"Hoàn tất: đã chuyển {converted} file, bỏ qua {skipped} file chưa đổi.")
    for err in errors:
        print(f"Cảnh báo - {err}", file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
