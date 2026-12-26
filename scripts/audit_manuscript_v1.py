# -*- coding: utf-8 -*-
"""Audit Manuscript_zh_v1_安全与环境工程.md: length, abstract, citations, references."""
import io, json, re, sys

p = r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-HSE机制致死\Manuscript_zh_v1_安全与环境工程.md"
t = io.open(p, encoding="utf-8").read()

out = {}
out["nonspace_chars"] = len(re.sub(r"\s", "", t))
out["cjk_chars"] = len(re.findall(r"[\u4e00-\u9fff]", t))
out["semicolons_fullwidth"] = t.count("；")
out["dash_double"] = t.count("——")

ab = t.split("## 摘要")[1].split("**关键词：**")[0].strip()
out["abstract_nonspace"] = len(re.sub(r"\s", "", ab))
out["abstract_cjk"] = len(re.findall(r"[\u4e00-\u9fff]", ab))
out["abstract_total"] = len(ab)
kw = t.split("**关键词：**")[1].split("## Abstract")[0].strip()
out["keywords"] = [k.strip() for k in re.split("，", kw) if k.strip()]
out["keyword_count"] = len(out["keywords"])

refs = re.findall(r"^\[(\d+)\]", t, re.M)
out["reference_count"] = len(refs)
body = t.split("## 参考文献")[0]
cites = []
for mm in re.finditer(r"\[(\d+)(?:-(\d+))?\]", body):
    a = int(mm.group(1))
    b = int(mm.group(2)) if mm.group(2) else a
    for x in range(a, b + 1):
        if x not in cites:
            cites.append(x)
out["citation_first_order"] = cites
out["citation_order_sequential"] = cites == list(range(1, len(refs) + 1))
out["missing_citations"] = sorted(set(range(1, len(refs) + 1)) - set(cites))

refsec = t.split("## 参考文献")[1].split("## 图注")[0]
entries = re.split(r"\n(?=\[\d+\])", refsec.strip())
recent = eng = 0
for e in entries:
    years = re.findall(r"(?:19|20)\d\d", e)
    if any(int(y) >= 2021 for y in years[:3]):
        recent += 1
    if not re.search(r"[\u4e00-\u9fff]", e):
        eng += 1
out["reference_recent_2021_plus"] = recent
out["reference_recent_share"] = round(recent / len(entries), 4)
out["reference_english"] = eng
out["reference_english_share"] = round(eng / len(entries), 4)

# table rows count
def rows_between(start, end):
    seg = t.split(start)[1].split(end)[0]
    return [ln for ln in seg.splitlines() if ln.strip().startswith("|") and "---" not in ln]

out["table1_rows"] = len(rows_between("表 1 2014/15", "### 3.3")) - 1
out["table2_rows"] = len(rows_between("表 2 2014/15", "### 3.4")) - 1
out["table3_rows"] = len(rows_between("表 3 2014/15", "### 3.5")) - 1

with io.open(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round015_hse_mech\manuscript_v1_audit.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
