from pathlib import Path
import re
import fitz
from app.config import CATEGORY_MAP


def clean_page_text(text: str) -> str:
    text = text.replace("\x00", " ")
    text = re.sub(r"[■□▪▫]+(?=\s*\d)", "₹", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def extract_section_heading(text: str) -> str:
    for line in text.splitlines():
        line = line.strip()
        if re.match(r"^(Section\s+\d+|Q\d+:|Table of Contents)", line, re.IGNORECASE):
            return line[:120]
    return "General"


def load_pdfs(data_dir: Path) -> list[dict]:
    records: list[dict] = []
    for pdf_path in sorted(data_dir.glob("*.pdf")):
        category = CATEGORY_MAP.get(pdf_path.name, "general")
        with fitz.open(pdf_path) as doc:
            for page_idx, page in enumerate(doc):
                raw = page.get_text("text")
                cleaned = clean_page_text(raw)
                if not cleaned:
                    continue
                records.append({
                    "text": cleaned,
                    "metadata": {
                        "source": pdf_path.name,
                        "page": page_idx + 1,
                        "category": category,
                        "section": extract_section_heading(cleaned),
                    },
                })
    return records
