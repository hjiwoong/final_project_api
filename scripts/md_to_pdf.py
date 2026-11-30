"""knowledge/_md_원본/*.md → knowledge/*.pdf  (RAG 는 PDF 만 읽으므로 기존 md 문서를 PDF 로 바꾼다)

사용: python scripts/md_to_pdf.py
  - '# 제목' → 제목, '## 소제목' → '■ 소제목' (RAG 가 제목 단위로 자름)
  - 한글 글꼴: Windows 맑은 고딕 / Linux 나눔고딕, 없으면 PDF 내장 한글 글꼴
"""
import re
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

BASE = Path(__file__).resolve().parent.parent
SRC = BASE / "knowledge" / "_md_원본"
DST = BASE / "knowledge"

FONTS = [
    ("C:/Windows/Fonts/malgun.ttf", None),
    ("/usr/share/fonts/truetype/nanum/NanumGothic.ttf", None),
]


def _font() -> str:
    for path, idx in FONTS:
        if Path(path).exists():
            kw = {"subfontIndex": idx} if idx is not None else {}
            pdfmetrics.registerFont(TTFont("KR", path, **kw))
            return "KR"
    # 글꼴 파일이 없으면 PDF 뷰어 내장 한글 글꼴(CID) 사용 — 글자 추출도 잘 된다
    from reportlab.pdfbase.cidfonts import UnicodeCIDFont
    pdfmetrics.registerFont(UnicodeCIDFont("HYGothic-Medium"))
    return "HYGothic-Medium"


def convert(md: Path, font: str) -> Path:
    body = ParagraphStyle("b", fontName=font, fontSize=10, leading=15)
    h1 = ParagraphStyle("h1", parent=body, fontSize=15, leading=22, spaceAfter=6)
    h2 = ParagraphStyle("h2", parent=body, fontSize=12, leading=18, spaceBefore=8, spaceAfter=3)
    story = []
    for line in md.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            story.append(Spacer(1, 4))
        elif line.startswith("# "):
            story.append(Paragraph(escape(line[2:].strip()), h1))
        elif line.startswith("## "):
            story.append(Paragraph("■ " + escape(line[3:].strip()), h2))
        else:
            text = re.sub(r"\*\*(.+?)\*\*", r"\1", line)        # **굵게** 표시 제거
            story.append(Paragraph(escape(text), body))
    out = DST / f"{md.stem}.pdf"
    SimpleDocTemplate(str(out), pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                      topMargin=18 * mm, bottomMargin=18 * mm, title=md.stem).build(story)
    return out


if __name__ == "__main__":
    font = _font()
    for md in sorted(SRC.glob("*.md")):
        print("→", convert(md, font).name)
