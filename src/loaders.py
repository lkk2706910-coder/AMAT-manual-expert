"""多格式文件讀取：.txt / .md / .pdf / .docx 都轉成純文字。"""
from pathlib import Path


def load_txt(path: Path) -> str:
    """讀取純文字 / Markdown。"""
    return path.read_text(encoding="utf-8", errors="ignore")


def load_pdf(path: Path) -> str:
    """逐頁抽取 PDF 文字。"""
    from pypdf import PdfReader

    reader = PdfReader(str(path))
    pages = []
    for page in reader.pages:
        text = page.extract_text() or ""
        pages.append(text)
    # 以換行分隔每頁，保留段落感
    return "\n".join(pages)


def load_docx(path: Path) -> str:
    """抽取 Word 文件的段落文字。"""
    from docx import Document

    doc = Document(str(path))
    return "\n".join(p.text for p in doc.paragraphs)


# 副檔名對應到讀取函式
_LOADERS = {
    ".txt": load_txt,
    ".md": load_txt,
    ".pdf": load_pdf,
    ".docx": load_docx,
}


def load_document(path: Path) -> str:
    """依副檔名選擇合適的讀取器，回傳純文字。

    不支援的格式會丟出 ValueError。
    """
    suffix = path.suffix.lower()
    loader = _LOADERS.get(suffix)
    if loader is None:
        raise ValueError(f"不支援的檔案格式：{suffix}（檔案：{path.name}）")
    return loader(path)
