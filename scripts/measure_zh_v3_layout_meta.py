# -*- coding: utf-8 -*-
"""统计 v3 投稿排版的分页、字体、摘要字数与图表页码元数据。"""
import re, json, sys
from pathlib import Path
import pymupdf
from docx import Document

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-HSE机制致死")
SRC = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round015_hse_mech")
MD = ROOT / "Manuscript_zh_v3_安全与环境工程.md"
DOCX = ROOT / "Manuscript_zh_v3_安全与环境工程_投稿排版.docx"
PDF = ROOT / "Manuscript_zh_v3_安全与环境工程_投稿排版.pdf"

md_lines = MD.read_text(encoding="utf-8").splitlines()
abs_zh = next(l.strip() for l in md_lines[md_lines.index("## 摘要") + 1:] if l.strip())
zh_cjk = len(re.findall(r"[\u4e00-\u9fff]", abs_zh))
zh_wordlike = zh_cjk + len(re.findall(r"[A-Za-z0-9]+(?:[.%][0-9]+)?", abs_zh))
zh_nonws = len(re.sub(r"\s+", "", abs_zh))
en_abs = next(l.strip().replace("**", "") for l in md_lines[md_lines.index("## Abstract") + 1:] if l.strip())
en_words = len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'\-\.=%]*", en_abs))
title = next(l[2:].strip() for l in md_lines if l.startswith("# "))
title_cjk = len(re.findall(r"[\u4e00-\u9fff]", title))
title_chars = len(title)

d = Document(DOCX)
doc_text = "\n".join(p.text for p in d.paragraphs)
doc_char = len(doc_text)
doc_nonws = len(re.sub(r"\s+", "", doc_text))
md_body_words = len(re.sub(r"\s+", "", "\n".join(md_lines)))

pdf = pymupdf.open(PDF)
pages = []
fonts = set()
for k, pg in enumerate(pdf, 1):
    t = pg.get_text()
    tn = re.sub(r"\s+", "", t)
    for f in pg.get_fonts():
        fonts.add(f[3])
    tags = []
    for tag in ["表1", "表2", "表3", "图1", "图2", "图3"]:
        if tag in tn:
            tags.append(tag)
    pages.append({"page": k, "chars_nonws": len(tn), "images": len(pg.get_images()), "tags": tags})

meta = {
    "pdf_pages": pdf.page_count,
    "page_size_pt": [round(pdf[0].rect.width, 1), round(pdf[0].rect.height, 1)],
    "page_chars_nonws": [p["chars_nonws"] for p in pages],
    "page_images": [p["images"] for p in pages],
    "pages_tags": pages,
    "fonts": sorted(fonts),
    "title": title, "title_chars": title_chars, "title_cjk": title_cjk,
    "zh_abstract_cjk": zh_cjk, "zh_abstract_wordlike": zh_wordlike, "zh_abstract_nonws": zh_nonws,
    "en_abstract_words": en_words,
    "md_body_nonws_chars": md_body_words,
    "docx_paragraphs_text_chars": doc_char,
    "docx_paragraphs_text_nonws": doc_nonws,
    "tables": len(d.tables), "table_rows": [len(t.rows) for t in d.tables],
    "inline_shapes": len(d.inline_shapes),
}
out = SRC / "zh_v3_layout_meta.json"
out.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(meta, ensure_ascii=False, indent=2))
