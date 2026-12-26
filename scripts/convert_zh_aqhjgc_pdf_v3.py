# -*- coding: utf-8 -*-
"""把 Manuscript_zh_v3_安全与环境工程_投稿排版.docx 用 Word COM 导出同名 PDF（门 A 目检用）。"""
import os, json, sys, win32com.client as win32

sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-HSE机制致死"
src = os.path.join(ROOT, "Manuscript_zh_v3_安全与环境工程_投稿排版.docx")
dst = os.path.join(ROOT, "Manuscript_zh_v3_安全与环境工程_投稿排版.pdf")

word = win32.DispatchEx("Word.Application")
word.Visible = False
word.DisplayAlerts = 0
res = {}
try:
    doc = word.Documents.Open(src, ReadOnly=True)
    doc.ExportAsFixedFormat(dst, 17)
    res["pages"] = doc.ComputeStatistics(2)
    doc.Close(False)
finally:
    word.Quit()

out = r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round015_hse_mech\zh_aqhjgc_pdf_pages_v3.json"
with open(out, "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2)
print("pdf:", dst, "bytes:", os.path.getsize(dst), "pages:", res.get("pages"))
