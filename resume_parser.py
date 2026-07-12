"""
resume_parser.py — Resume text extraction for AI Interview Trainer Agent.

Supports:
  • PDF  — via PyPDF2 (page-by-page text extraction)
  • TXT  — raw UTF-8 decode

Public API
----------
    parse_resume(file_obj) -> str
        Accepts a file-like object (e.g. st.uploaded_file).
        Returns the extracted plain text, or raises ValueError on failure.
"""

from __future__ import annotations

import io
from typing import Union

try:
    from PyPDF2 import PdfReader
    _PYPDF2_AVAILABLE = True
except ImportError:  # pragma: no cover
    _PYPDF2_AVAILABLE = False


def _extract_pdf(file_obj: Union[io.BytesIO, bytes]) -> str:
    """Extract all text from a PDF file-like object using PyPDF2."""
    if not _PYPDF2_AVAILABLE:
        raise ImportError(
            "PyPDF2 is not installed. Run: pip install PyPDF2"
        )

    if isinstance(file_obj, bytes):
        file_obj = io.BytesIO(file_obj)
    else:
        # Rewind in case Streamlit already read part of the buffer.
        file_obj.seek(0)

    reader = PdfReader(file_obj)
    pages: list[str] = []
    for page in reader.pages:
        text = page.extract_text() or ""
        pages.append(text.strip())

    full_text = "\n\n".join(p for p in pages if p)
    if not full_text.strip():
        raise ValueError(
            "No readable text found in the PDF. "
            "The file may be scanned or image-based."
        )
    return full_text


def _extract_txt(file_obj) -> str:
    """Decode a plain-text file to a UTF-8 string."""
    raw = file_obj.read() if hasattr(file_obj, "read") else file_obj
    if isinstance(raw, str):
        return raw
    return raw.decode("utf-8", errors="ignore")


def parse_resume(file_obj) -> str:
    """
    Parse an uploaded resume file and return its plain text.

    Parameters
    ----------
    file_obj : UploadedFile | file-like
        A Streamlit UploadedFile or any object with .name and .read().

    Returns
    -------
    str
        Extracted plain text from the resume.

    Raises
    ------
    ValueError
        If the file type is unsupported or no text could be extracted.
    """
    name: str = getattr(file_obj, "name", "") or ""
    ext = name.rsplit(".", 1)[-1].lower() if "." in name else ""

    if ext == "pdf":
        # Read bytes once so both branches share the same buffer.
        raw_bytes = file_obj.read()
        return _extract_pdf(io.BytesIO(raw_bytes))

    if ext == "txt":
        return _extract_txt(file_obj)

    # Last resort: try to decode as text.
    try:
        return _extract_txt(file_obj)
    except Exception as exc:
        raise ValueError(f"Unsupported file type '.{ext}'.") from exc
