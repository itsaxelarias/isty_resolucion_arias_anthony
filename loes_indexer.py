from pathlib import Path
from pdfminer.high_level import extract_text
import re, json

ARTICLE_HEAD_RE = re.compile(
    r"(?:Art(?:í?culo)?\.?\s*)(\d{1,3})\s*[-–—.]*\s*(.*)", re.IGNORECASE
)

def build_loes_index(pdf_path: str | Path) -> dict[int, str]:
    text = extract_text(str(pdf_path))
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    index: dict[int, str] = {}
    for ln in lines:
        m = ARTICLE_HEAD_RE.match(ln)
        if m:
            num = int(m.group(1))
            head = re.sub(r"\s{2,}", " ", m.group(2)).strip()
            index[num] = head[:160]
    return index

if __name__ == "__main__":
    base = Path(__file__).resolve().parent
    pdf = base / "docs" / "LOES.pdf"
    if not pdf.exists():
        raise FileNotFoundError("Coloca el PDF de la LOES en docs/LOES.pdf")
    idx = build_loes_index(pdf)
    out = base / "docs" / "loes_index.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(idx, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Índice LOES creado: {out} (artículos: {len(idx)})")
