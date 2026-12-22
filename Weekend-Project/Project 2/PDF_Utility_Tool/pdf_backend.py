"""
pdf_backend.py - all PDF logic (no Streamlit code here).

Every function takes bytes and returns bytes (or simple Python values), so the
frontend (app.py) can pass uploaded files straight in and hand the result
to st.download_button.
"""
import io
import zipfile
from typing import List, Sequence, Tuple

from pypdf import PdfReader, PdfWriter


# ---------------------------------------------------------------- helpers
def _reader(data, password: str = "") -> PdfReader:
    """Open a PDF from bytes. Raises ValueError if it needs a password."""
    if isinstance(data, (bytes, bytearray)):
        data = io.BytesIO(data)
    reader = PdfReader(data)
    if reader.is_encrypted and reader.decrypt(password) == 0:
        raise ValueError(
            "This PDF is password protected. Use the Lock / Unlock tab first."
        )
    return reader


def _to_bytes(writer: PdfWriter) -> bytes:
    buf = io.BytesIO()
    writer.write(buf)
    return buf.getvalue()


def page_count(data) -> int:
    return len(_reader(data).pages)


def is_locked(data) -> bool:
    """True if the PDF needs a password to open."""
    r = PdfReader(io.BytesIO(data))
    return r.is_encrypted and r.decrypt("") == 0


def parse_page_ranges(text: str, total: int) -> List[int]:
    """
    Turn '1,3,5-7' into zero-based indexes [0, 2, 4, 5, 6].
    Raises ValueError with a friendly message on bad input.
    """
    if not text or not text.strip():
        raise ValueError("Please enter at least one page number.")
    pages: List[int] = []
    for part in text.replace(" ", "").split(","):
        if not part:
            continue
        try:
            if "-" in part:
                a, b = part.split("-", 1)
                start, end = int(a), int(b)
                step = 1 if start <= end else -1
                nums = range(start, end + step, step)
            else:
                nums = [int(part)]
        except ValueError:
            raise ValueError(f"'{part}' is not a valid page or range.")
        for n in nums:
            if n < 1 or n > total:
                raise ValueError(
                    f"Page {n} is out of range (document has {total} pages)."
                )
            pages.append(n - 1)
    if not pages:
        raise ValueError("No valid pages found.")
    return pages


def zip_files(files: List[Tuple[str, bytes]]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for name, content in files:
            z.writestr(name, content)
    return buf.getvalue()


# ------------------------------------------------------------------ merge
def merge_pdfs(files: Sequence) -> bytes:
    if len(files) < 2:
        raise ValueError("Select at least two PDFs to merge.")
    writer = PdfWriter()
    for f in files:
        for page in _reader(f).pages:
            writer.add_page(page)
    return _to_bytes(writer)


# ------------------------------------------------------------------ split
def split_every_page(data) -> List[Tuple[str, bytes]]:
    reader = _reader(data)
    out = []
    for i, page in enumerate(reader.pages, start=1):
        w = PdfWriter()
        w.add_page(page)
        out.append((f"page_{i}.pdf", _to_bytes(w)))
    return out


def split_by_ranges(data, ranges_text: str) -> List[Tuple[str, bytes]]:
    """'1-3, 4-6, 7' -> one PDF per comma-separated group."""
    reader = _reader(data)
    total = len(reader.pages)
    out = []
    for part in [p for p in ranges_text.replace(" ", "").split(",") if p]:
        idx = parse_page_ranges(part, total)
        w = PdfWriter()
        for i in idx:
            w.add_page(reader.pages[i])
        out.append((f"pages_{part}.pdf", _to_bytes(w)))
    if not out:
        raise ValueError("Please enter at least one range.")
    return out


def split_every_n(data, n: int) -> List[Tuple[str, bytes]]:
    if n < 1:
        raise ValueError("N must be at least 1.")
    reader = _reader(data)
    total = len(reader.pages)
    out = []
    for start in range(0, total, n):
        end = min(start + n, total)
        w = PdfWriter()
        for i in range(start, end):
            w.add_page(reader.pages[i])
        out.append((f"pages_{start + 1}-{end}.pdf", _to_bytes(w)))
    return out


# ---------------------------------------------------------------- extract
def extract_pages(data, pages_text: str) -> bytes:
    reader = _reader(data)
    idx = parse_page_ranges(pages_text, len(reader.pages))
    w = PdfWriter()
    for i in idx:
        w.add_page(reader.pages[i])
    return _to_bytes(w)


# ----------------------------------------------------------------- rotate
def rotate_pages(data, pages_text: str, angle: int) -> bytes:
    """Rotate chosen pages clockwise by 90/180/270. Empty text = all pages."""
    if angle not in (90, 180, 270):
        raise ValueError("Angle must be 90, 180 or 270.")
    reader = _reader(data)
    total = len(reader.pages)
    targets = (
        set(parse_page_ranges(pages_text, total))
        if pages_text.strip()
        else set(range(total))
    )
    w = PdfWriter()
    for i, page in enumerate(reader.pages):
        if i in targets:
            page.rotate(angle)
        w.add_page(page)
    return _to_bytes(w)


# ----------------------------------------------------------------- delete
def delete_pages(data, pages_text: str) -> bytes:
    reader = _reader(data)
    total = len(reader.pages)
    remove = set(parse_page_ranges(pages_text, total))
    if len(remove) >= total:
        raise ValueError("You can't delete every page.")
    w = PdfWriter()
    for i, page in enumerate(reader.pages):
        if i not in remove:
            w.add_page(page)
    return _to_bytes(w)


# --------------------------------------------------------------- compress
def compress_pdf(data, image_quality: int = 0) -> bytes:
    """
    Shrink a PDF. Always compresses content streams and removes duplicates.
    If image_quality is 1-95, embedded images are also re-encoded as JPEG
    at that quality (smaller file, slightly lower image quality).
    """
    reader = _reader(data)
    w = PdfWriter(clone_from=reader)
    for page in w.pages:
        page.compress_content_streams()
        if image_quality:
            for img in page.images:
                try:
                    img.replace(img.image, quality=int(image_quality))
                except Exception:
                    pass  # skip images that can't be re-encoded
    w.compress_identical_objects(remove_identicals=True, remove_orphans=True)
    result = _to_bytes(w)
    # Never hand back something bigger than the original.
    return result if len(result) < len(data) else bytes(data)


# ------------------------------------------------------------ lock/unlock
def lock_pdf(data, password: str) -> bytes:
    if not password:
        raise ValueError("Please enter a password.")
    reader = _reader(data)
    w = PdfWriter(clone_from=reader)
    w.encrypt(password)
    return _to_bytes(w)


def unlock_pdf(data, password: str) -> bytes:
    r = PdfReader(io.BytesIO(data))
    if not r.is_encrypted:
        raise ValueError("This PDF is not password protected.")
    if r.decrypt(password) == 0:
        raise ValueError("Wrong password.")
    w = PdfWriter(clone_from=r)
    return _to_bytes(w)


# ------------------------------------------------------------------- info
def pdf_info(data) -> dict:
    r = _reader(data)
    meta = r.metadata or {}
    first = r.pages[0].mediabox if len(r.pages) else None
    return {
        "Pages": len(r.pages),
        "File size": f"{len(data) / 1024:.1f} KB",
        "Page size (pt)": (
            f"{float(first.width):.0f} x {float(first.height):.0f}" if first else "-"
        ),
        "Title": str(meta.get("/Title", "") or "-"),
        "Author": str(meta.get("/Author", "") or "-"),
    }


def extract_text(data) -> List[str]:
    """Text of each page (empty string for scanned/image-only pages)."""
    r = _reader(data)
    return [(p.extract_text() or "").strip() for p in r.pages]
