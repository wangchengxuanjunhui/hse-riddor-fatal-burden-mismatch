# -*- coding: utf-8 -*-
"""核验 Manuscript_zh_v3_安全与环境工程_投稿排版.docx / .pdf 与 Manuscript_zh_v3_安全与环境工程.md 的排版一致性（匿名送审版）。"""
import re, json, hashlib, sys, zipfile
from pathlib import Path
from docx import Document
from docx.oxml.ns import qn
import pymupdf

sys.stdout.reconfigure(encoding="utf-8")

BASE = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
ROOT = BASE / "论文流水线" / "阶段3-HSE机制致死"
SRC = BASE / "论文流水线" / "_src" / "round015_hse_mech"
MD = ROOT / "Manuscript_zh_v3_安全与环境工程.md"
DOCX = ROOT / "Manuscript_zh_v3_安全与环境工程_投稿排版.docx"
PDF = ROOT / "Manuscript_zh_v3_安全与环境工程_投稿排版.pdf"
OUT_JSON = SRC / "verify_zh_aqhjgc_layout_v3.json"
FIGZ = ROOT / "figures"

MD_SHA_EXPECT = "a3203a5c1a5d7d8bb58ceb28003afabdba05875a86263774e216cf3d925661af"
EN_TITLE = ("Industry and accident-mechanism mismatch of fatal and non-fatal reported injuries and "
            "reported fatal-share gradients: an ecological analysis of Great Britain's HSE RIDDOR data, "
            "2014/15–2024/25")

md_bytes = MD.read_bytes()
md_sha = hashlib.sha256(md_bytes).hexdigest()
md_lines = md_bytes.decode("utf-8").splitlines()

d = Document(DOCX)
doc_text = "\n".join(p.text for p in d.paragraphs)
for t in d.tables:
    for row in t.rows:
        doc_text += "\n" + "\t".join(c.text for c in row.cells)
doc_norm = re.sub(r"\s+", "", doc_text)

pdf = pymupdf.open(PDF)
pdf_pages = pdf.page_count
pdf_text = "\n".join(pg.get_text() for pg in pdf)


def body_text_blocks(pg):
    out = []
    for b in pg.get_text("blocks"):
        if b[6] != 0:
            continue
        x0, y0, x1, y1 = b[:4]
        if y1 > 780 or y0 < 60:
            continue
        out.append(b[4])
    return out


pdf_body_text = "\n".join(t for pg in pdf for t in body_text_blocks(pg))
pdf_norm = re.sub(r"\s+", "", pdf_body_text)

checks = []
def chk(name, cond, detail=""):
    checks.append({"name": name, "ok": bool(cond), "detail": str(detail)})
    if not cond:
        print("FAIL:", name, detail)

# 1) manuscript unchanged
chk("md_sha_unchanged", md_sha == MD_SHA_EXPECT, md_sha)
chk("md_lines_286", len(md_lines) == 286, len(md_lines))

# 2) layout / page geometry
chk("pdf_pages_8_to_16", 8 <= pdf_pages <= 16, pdf_pages)
chk("sections_1", len(d.sections) == 1, len(d.sections))
cols = [s._sectPr.xpath("./w:cols/@w:num") or ["1"] for s in d.sections]
chk("section_single_column", cols == [["1"]], cols)
s0 = d.sections[0]
chk("a4_page", abs(s0.page_width.cm - 21.0) < 0.01 and abs(s0.page_height.cm - 29.7) < 0.01)
chk("margins_2.5cm", all(abs(x.cm - 2.5) < 0.01 for x in [s0.left_margin, s0.right_margin, s0.top_margin, s0.bottom_margin]),
    [round(x.cm, 2) for x in [s0.left_margin, s0.right_margin, s0.top_margin, s0.bottom_margin]])

# 3) front matter
title = next(l[2:].strip() for l in md_lines if l.startswith("# "))
chk("title_in_docx", title in doc_text)
chk("english_title_in_docx", EN_TITLE in doc_text)
chk("english_title_in_pdf", re.sub(r"\s+", "", EN_TITLE) in pdf_norm)
chk("cn_classification", "中图分类号：X928" in doc_norm and "文献标志码：A" in doc_norm)

# anonymous: no author identity in anonymous manuscript
chk("anonymous_no_author_name", "王呈瑄" not in doc_text)
chk("anonymous_no_author_pinyin_name", "WANG Chengxuan" not in doc_text)
chk("anonymous_no_affiliation", "中国矿业大学" not in doc_text and "China University of Mining and Technology" not in doc_text)
chk("anonymous_no_email", "16263597@cumt.edu.cn" not in doc_text and "@" not in doc_text.replace("https://github.com", ""))
chk("anonymous_no_phone", "15905213607" not in doc_text and "1o9052" not in doc_text)
chk("no_author_bio_block", all(x not in doc_text for x in ["作者简介", "通信作者", "收稿日期", "通信地址"]))

# 4) Chinese abstract / keywords
abs_zh = next(l.strip() for l in md_lines[md_lines.index("## 摘要") + 1:] if l.strip())
chk("zh_abstract_present", abs_zh[:50] in doc_text and abs_zh[-50:] in doc_text)
chk("zh_abstract_4labels", all(x in doc_text for x in ["【目的】", "【方法】", "【结果】", "【结论】"]))
zh_cjk = len(re.findall(r"[\u4e00-\u9fff]", abs_zh))
chk("zh_abstract_cjk_250_to_300", 250 <= zh_cjk <= 300, zh_cjk)
kw_zh_raw = next(l for l in md_lines if l.startswith("**关键词：**")).replace("**关键词：**", "").strip()
kw_zh_list = [x for x in re.split(r"[，；]", kw_zh_raw) if x.strip()]
chk("zh_keywords_6", len(kw_zh_list) == 6, kw_zh_raw)
chk("zh_keywords_first_safety_engineering", kw_zh_list[0] == "安全工程", kw_zh_list[0])
chk("zh_keywords_in_docx", all(x.strip() in doc_text for x in kw_zh_list))

# 5) English abstract / keywords
en_abs = next(l.strip().replace("**", "") for l in md_lines[md_lines.index("## Abstract") + 1:] if l.strip())
chk("en_abstract_4labels", all(x in doc_text for x in ["Purpose:", "Methods:", "Results:", "Conclusions:"]))
chk("en_abstract_present", en_abs[:60] in doc_text and en_abs[-60:] in doc_text)
en_words = len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'\-\.=%]*", en_abs))
chk("en_abstract_words_recorded", en_words > 150, en_words)
en_kw = next(l for l in md_lines if l.startswith("**Keywords:**")).replace("**Keywords:**", "").strip()
en_kw_list = [x for x in en_kw.split(";") if x.strip()]
chk("en_keywords_6", len(en_kw_list) == 6, en_kw)
chk("en_keywords_in_docx", all(x.strip() in doc_text for x in en_kw_list))

# 6) body paragraphs complete (from ## 1 引言 to ## 参考文献)
body_start = next(i for i, l in enumerate(md_lines) if l.startswith("## 1 "))
refs_start = next(i for i, l in enumerate(md_lines) if l.strip() == "## 参考文献")
refs_end = next(i for i, l in enumerate(md_lines) if l.strip() == "## 图注")
body_lines = md_lines[body_start:refs_start]
missing = []
skipped = []
_in_math = False
for s in body_lines:
    s = s.strip()
    if not s:
        continue
    if s == "$$":
        _in_math = not _in_math
        continue
    if _in_math:
        continue
    if s.startswith("## ") or s.startswith("### "):
        skipped.append(s)
        continue
    if s.startswith("|"):
        continue
    t = s.replace("**", "")
    tn = re.sub(r"\s+", "", t)
    if tn and tn not in doc_norm:
        missing.append(t[:80])
chk("all_body_paragraphs_present", len(missing) == 0, missing[:5])

# 7) headings
headings = [s.strip()[3:].strip() for s in body_lines if s.strip().startswith("## ")] + \
           [s.strip()[4:].strip() for s in body_lines if s.strip().startswith("### ")]
for h in headings:
    chk("heading:" + h, re.sub(r"\s+", "", h) in doc_norm, h)
chk("headings_count_20", len(headings) == 20, (len(headings), headings))

# 8) OMML formulas
xml = d.element.xml
chk("omml_formula_count_3", xml.count("<m:oMath>") + xml.count("<m:oMathPara>") >= 3 or xml.count("oMath") >= 6, xml.count("oMath"))
chk("omml_contains_fractions", "<m:f>" in xml)
chk("no_linear_latex_residue", "\\frac" not in doc_text and "\\sum" not in doc_text and "\\Delta" not in doc_text)
chk("formula_labels_1_2_3", all(x in doc_text for x in ["(1)", "(2)", "(3)"]))

# 9) superscript citations
CITE_RE = re.compile(r"\[\d+(?:\s*[,\-–]\s*\d+)*\]")
expected_cites = 0
for s in body_lines:
    s = s.strip()
    if not s or s.startswith("## ") or s.startswith("### ") or s == "$$" or s.startswith("\\") or s.startswith("|"):
        continue
    if re.match(r"^表 \d+ ", s) or re.match(r"^\*\*Table \d+\*\*", s) or s.startswith("注："):
        continue
    expected_cites += len(CITE_RE.findall(s))
sup_cites = 0
for p in d.paragraphs:
    for r in p.runs:
        if r.font.superscript and re.fullmatch(r"\[\d+(?:\s*[,\-–]\s*\d+)*\]", r.text or ""):
            sup_cites += 1
chk("superscript_citation_runs_ge_20", sup_cites >= 20, sup_cites)
chk("superscript_citation_runs_match_md", sup_cites == expected_cites, (sup_cites, expected_cites))

# 10) references
ref_lines = [l.strip() for l in md_lines[refs_start:refs_end] if l.strip().startswith("[")]
chk("refs_22", len(ref_lines) == 22, len(ref_lines))
refs_missing = [r[:40] for r in ref_lines if re.sub(r"\s+", "", r) not in doc_norm]
chk("all_refs_in_docx", len(refs_missing) == 0, refs_missing[:3])
chk("refs_numbering_1_to_22", [int(re.match(r"\[(\d+)\]", r).group(1)) for r in ref_lines] == list(range(1, 23)))
zh_ref_extra = [l.strip() for l in md_lines[refs_start:refs_end]
                if l.strip() and not l.strip().startswith("[") and l.strip()[:2].isupper()]
chk("zh_refs_english_lines_3", len(zh_ref_extra) == 3, len(zh_ref_extra))
chk("zh_refs_english_present", all(re.sub(r"\s+", "", x) in doc_norm for x in zh_ref_extra))
chk("zh_refs_selfcite_zh_3", doc_norm.count("安全与环境工程") == 3, doc_norm.count("安全与环境工程"))
chk("zh_refs_selfcite_en_3", doc_norm.count("SafetyandEnvironmentalEngineering") == 3,
    doc_norm.count("SafetyandEnvironmentalEngineering"))
chk("cn_refs_present", all(x in doc_text for x in ["李悦", "晋良海", "钟化雨"]))
chk("repo_url_in_docx", "https://github.com/wangchengxuanjunhui/hse-riddor-fatal-burden-mismatch" in doc_text)

# 11) tables structure
chk("tables_3", len(d.tables) == 3, len(d.tables))
chk("table_rows_pattern", [len(t.rows) for t in d.tables] == [17, 15, 3], [len(t.rows) for t in d.tables])
chk("tables_have_content", all(len(t.rows) > 1 and all(any(c.text.strip() for c in r.cells) for r in t.rows) for t in d.tables))


def md_tables():
    out = []
    i = body_start
    end = refs_start
    while i < end:
        if md_lines[i].strip().startswith("|"):
            rows = []
            j = i
            while j < end and md_lines[j].strip().startswith("|"):
                raw = md_lines[j].strip()
                cells = [c.strip() for c in raw.strip("|").split("|")]
                if not all(re.fullmatch(r":?-{2,}:?", c.replace(" ", "")) for c in cells):
                    rows.append(cells)
                j += 1
            out.append(rows)
            i = j
        else:
            i += 1
    return out


mdt = md_tables()
chk("md_tables_3", len(mdt) == 3, len(mdt))
for ti, (mt, dt) in enumerate(zip(mdt, d.tables)):
    same = len(mt) == len(dt.rows) and all(
        len(mr) == len(dr.cells) and all(
            re.sub(r"\s+", "", mc) == re.sub(r"\s+", "", dc.text) for mc, dc in zip(mr, dr.cells))
        for mr, dr in zip(mt, dt.rows))
    chk(f"table{ti+1}_cells_match_md", same, ti + 1)

# table key values
t1, t2, t3 = d.tables
r_drown = next(r for r in t1.rows if r.cells[0].text.startswith("溺亡与窒息"))
chk("t1_drowning_row", r_drown.cells[1].text == "41" and r_drown.cells[2].text == "98"
    and "29.496" in r_drown.cells[3].text, "|".join(c.text for c in r_drown.cells))
r_falls = next(r for r in t1.rows if r.cells[0].text.startswith("高处坠落"))
chk("t1_falls_row", r_falls.cells[1].text == "404" and r_falls.cells[2].text == "57,031"
    and "0.703" in r_falls.cells[3].text, "|".join(c.text for c in r_falls.cells))
r_con = next(r for r in t2.rows if r.cells[0].text.startswith("F 建筑"))
chk("t2_construction_row", r_con.cells[1].text == "424" and r_con.cells[2].text == "47,972"
    and "28.32" in r_con.cells[4].text and "6.66" in r_con.cells[5].text, "|".join(c.text for c in r_con.cells))
r_q = next(r for r in t2.rows if r.cells[0].text.startswith("Q 卫生"))
chk("t2_health_row", r_q.cells[1].text == "13" and r_q.cells[2].text == "132,029"
    and "18.32" in r_q.cells[5].text, "|".join(c.text for c in r_q.cells))
chk("t3_industry_row", "142" in t3.rows[1].cells[1].text and "-33.24" in t3.rows[1].cells[4].text
    and "-9.99" in t3.rows[1].cells[6].text, "|".join(c.text for c in t3.rows[1].cells))
chk("t3_mechanism_row", "-26.02" in t3.rows[2].cells[4].text and "-8.37" in t3.rows[2].cells[6].text,
    "|".join(c.text for c in t3.rows[2].cells))


def three_line_ok(t):
    tblPr = t._tbl.tblPr
    tb = tblPr.find(qn("w:tblBorders"))
    if tb is None:
        return False
    for edge, val in [("top", "single"), ("bottom", "single"), ("insideH", "none"), ("insideV", "none"),
                      ("left", "none"), ("right", "none")]:
        el = tb.find(qn("w:" + edge))
        if el is None or el.get(qn("w:val")) != val:
            return False
    for cell in t.rows[0].cells:
        tcPr = cell._tc.find(qn("w:tcPr"))
        tcb = tcPr.find(qn("w:tcBorders")) if tcPr is not None else None
        if tcb is None or tcb.find(qn("w:bottom")) is None or tcb.find(qn("w:bottom")).get(qn("w:val")) != "single":
            return False
    return True
chk("tables_three_line_all", all(three_line_ok(t) for t in d.tables))
cell_sizes = set()
for t in d.tables:
    for row in t.rows:
        for c in row.cells:
            for p in c.paragraphs:
                for r in p.runs:
                    if r.text.strip():
                        cell_sizes.add(round(r.font.size.pt, 2) if r.font.size else None)
chk("table_cell_font_8pt", cell_sizes == {8.0}, sorted(x for x in cell_sizes if x is not None))
hdr_ok = all(t.rows[0]._tr.trPr is not None and t.rows[0]._tr.trPr.find(qn("w:tblHeader")) is not None for t in d.tables)
chk("table_header_repeat", hdr_ok)
cant_ok = all(row._tr.trPr is not None and row._tr.trPr.find(qn("w:cantSplit")) is not None for t in d.tables for row in t.rows)
chk("table_rows_cant_split", cant_ok)
tbl_widths = []
for t in d.tables:
    grid = t._tbl.find(qn("w:tblGrid"))
    w_sum = sum(int(gc.get(qn("w:w"))) for gc in grid.findall(qn("w:gridCol"))) / 567.0
    tbl_widths.append(round(w_sum, 2))
chk("table_total_width_le_16cm", all(w <= 16.05 for w in tbl_widths), tbl_widths)

# 12) figures
chk("images_3", len(d.inline_shapes) == 3, len(d.inline_shapes))
img_widths = [round(sh.width.cm, 2) for sh in d.inline_shapes]
chk("images_width_15.0cm", all(abs(w - 15.0) < 0.05 for w in img_widths), img_widths)
img_heights = [round(sh.height.cm, 2) for sh in d.inline_shapes]
chk("image_heights_ratio", abs(img_heights[0] - 13.08) < 0.1 and abs(img_heights[1] - 13.79) < 0.1
    and abs(img_heights[2] - 12.21) < 0.1, img_heights)
src_names = ["Figure1.png", "Figure2.png", "Figure3.png"]
src_hashes = {hashlib.sha256((FIGZ / f).read_bytes()).hexdigest() for f in src_names}
with zipfile.ZipFile(DOCX) as z:
    media = [n for n in z.namelist() if n.startswith("word/media/")]
    media_hashes = {hashlib.sha256(z.read(n)).hexdigest() for n in media}
chk("media_3_files", len(media) == 3, media)
chk("media_match_source_png", media_hashes == src_hashes, len(media_hashes & src_hashes))

fig_caps = {}
supp_start = next(i for i, l in enumerate(md_lines) if l.strip() == "## 补充材料")
for kk in range(refs_end, supp_start):
    s = md_lines[kk].strip()
    m = re.match(r"\*\*(图|Figure)\s*(\d+)\*\*\s*(.*)", s)
    if m:
        label = f"图{int(m.group(2))}" if m.group(1) == "图" else f"Figure {int(m.group(2))}"
        fig_caps.setdefault(int(m.group(2)), {})["zh" if m.group(1) == "图" else "en"] = (
            label + " " + m.group(3).strip())
for n in (1, 2, 3):
    chk(f"fig_caption_zh_{n}", re.sub(r"\s+", "", fig_caps[n]["zh"]) in doc_norm)
    chk(f"fig_caption_en_{n}", re.sub(r"\s+", "", fig_caps[n]["en"]) in doc_norm)
    chk(f"fig_caption_pair_{n}", f"图{n}" in doc_text and f"Figure {n}" in doc_text)
chk("fig_sources_mentioned", all(x in doc_norm for x in ["Figure1_source.csv", "Figure2_source.csv", "Figure3_source.csv"]))

# 13) declarations / supplementary
decl_labels = ["伦理审批与知情同意：", "数据与代码可用性：", "利益冲突：", "基金：", "作者贡献：", "人工智能使用披露："]
for lab in decl_labels:
    chk("decl:" + lab, lab in doc_text)
chk("repo_statement_in_docx", "公开仓库" in doc_text)
supp_lines = [s.strip()[2:].strip() for s in md_lines[supp_start:] if s.strip().startswith("- ")]
chk("supp_items_4", len(supp_lines) == 4, len(supp_lines))
chk("supp_items_present", all(re.sub(r"\s+", "", x) in doc_norm for x in supp_lines))

# 14) markdown artifacts
chk("no_md_artifacts", all(x not in doc_text for x in ["**", "## ", "$$", "|---", "`"]))
chk("no_todo_placeholders", all(x not in doc_text for x in ["TODO", "待补", "???", "TBD"]))

# 15) PDF text sanity and bounds
chk("pdf_title_page1", re.sub(r"\s+", "", title) in re.sub(r"\s+", "", pdf[0].get_text()))
chk("pdf_tables_present", all(x in pdf_norm for x in ["表1", "表2", "表3"]))
chk("pdf_figures_present", "图3" in pdf_norm and "Figure3" in pdf_norm)
chk("pdf_no_author_name", "王呈瑄" not in pdf_text)
chk("pdf_no_todo", all(x not in pdf_text for x in ["TODO", "待补", "???", "TBD"]))
page_text_lens = [len(re.sub(r"\s+", "", pg.get_text())) for pg in pdf]
page_has_content = [(n > 150 or len(pg.get_images()) > 0) for n, pg in zip(page_text_lens, pdf)]
chk("pdf_all_pages_have_content", all(page_has_content), page_text_lens)
body_missing_pdf = []
_in_math = False
for s in body_lines:
    s = s.strip()
    if not s:
        continue
    if s == "$$":
        _in_math = not _in_math
        continue
    if _in_math:
        continue
    if s.startswith("## ") or s.startswith("### ") or s.startswith("|"):
        continue
    tn = re.sub(r"\s+", "", s.replace("**", ""))
    if tn and tn not in pdf_norm:
        body_missing_pdf.append(tn[:80])
chk("all_body_paragraphs_in_pdf", len(body_missing_pdf) == 0, body_missing_pdf[:3])
chk("pdf_total_images_3", sum(len(pg.get_images()) for pg in pdf) == 3,
    sum(len(pg.get_images()) for pg in pdf))
chk("pdf_page_numbers_1_to_n", all(
    re.search(r"^\s*%d\s*$" % (k + 1), pg.get_text(), re.M) for k, pg in enumerate(pdf)))

# bounds: no body text block or image exceeds page text area (2.5cm = 70.87pt)
W, H = pdf[0].rect.width, pdf[0].rect.height
right_lim = W - 70.87 + 6.0
left_lim = 70.87 - 6.0
bottom_lim = H - 70.87 + 6.0
over_right = []; over_left = []; over_bottom = []
for k, pg in enumerate(pdf, 1):
    for b in pg.get_text("blocks"):
        if b[6] != 0:
            continue
        x0, y0, x1, y1 = b[:4]
        if y1 > H - 60:   # footer page number area
            continue
        if x1 > right_lim:
            over_right.append((k, round(x1, 1), b[4][:30].replace("\n", " ")))
        if x0 < left_lim:
            over_left.append((k, round(x0, 1), b[4][:30].replace("\n", " ")))
        if y1 > bottom_lim:
            over_bottom.append((k, round(y1, 1), b[4][:30].replace("\n", " ")))
    for img in pg.get_image_info():
        bb = img["bbox"]
        if bb[2] > right_lim + 1 or bb[0] < left_lim - 1 or bb[3] > bottom_lim + 1:
            over_right.append((k, "IMG", [round(v, 1) for v in bb]))
chk("pdf_no_text_overflow_right", len(over_right) == 0, over_right[:5])
chk("pdf_no_text_overflow_left", len(over_left) == 0, over_left[:5])
chk("pdf_no_text_overflow_bottom", len(over_bottom) == 0, over_bottom[:5])

n_fail = sum(1 for c in checks if not c["ok"])
summary = {
    "checks": len(checks),
    "failed": n_fail,
    "pass": n_fail == 0,
    "pdf_pages": pdf_pages,
    "docx_bytes": DOCX.stat().st_size,
    "pdf_bytes": PDF.stat().st_size,
    "md_sha256": md_sha,
    "docx_sha256": hashlib.sha256(DOCX.read_bytes()).hexdigest(),
    "pdf_sha256": hashlib.sha256(PDF.read_bytes()).hexdigest(),
    "checks_detail": checks,
}
OUT_JSON.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({k: v for k, v in summary.items() if k != "checks_detail"}, ensure_ascii=False))
for c in checks:
    if not c["ok"]:
        print("FAILED:", c["name"], "->", c["detail"])
