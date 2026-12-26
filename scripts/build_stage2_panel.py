# -*- coding: utf-8 -*-
"""round-015 候选 1 阶段 2 数据准备：搭建 HSE RIDDOR 派生面板（离线只读缓存 xlsx）。

输入（只读）：
  论文流水线/_src/round015_radar/_cache_hse/ridkind.xlsx （Table 1 致命、Table 2 非致命）
  论文流水线/_src/round015_radar/_cache_hse/ridind.xlsx （Table 1 致命率、Table 3 非致死率）
输出：
  论文流水线/阶段2-HSE机制致死/ridkind_panel_year_section_kind.csv
  论文流水线/阶段2-HSE机制致死/ridkind_year_totals.csv
  论文流水线/阶段2-HSE机制致死/ridind_section_rates.csv
  论文流水线/阶段2-HSE机制致死/build_meta.json
"""
import csv
import json
import math
import re
import sys
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent
PIPE = HERE.parent.parent
CACHE = PIPE / "_src" / "round015_radar" / "_cache_hse"
OUT = PIPE / "阶段2-HSE机制致死"
OUT.mkdir(parents=True, exist_ok=True)

sys.stdout.reconfigure(encoding="utf-8")

NOTE_RE = re.compile(r"\s*\[Note\s*\d+\]\s*")
MAIN_SECTIONS = ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J-N", "O", "P", "Q", "R-U"]


def num(x):
    if x is None:
        return None
    s = str(x).strip().replace(",", "")
    if s == "" or s.startswith("["):
        return None
    try:
        return float(s)
    except Exception:
        return None


def clean_year(s):
    y = str(s).strip().split()[0]
    if y.endswith("r") or y.endswith("p"):
        y = y[:-1]
    return y


def year_status(label):
    lab = str(label).strip()
    if lab.endswith("p"):
        return "provisional"
    if lab.endswith("r"):
        return "revised"
    return "final"


def clean_name(s):
    return NOTE_RE.sub("", str(s).strip()).strip()


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return None
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return [100 * max(0.0, c - half), 100 * min(1.0, c + half)]


def parse_ridkind(sheet_name):
    wb = openpyxl.load_workbook(CACHE / "ridkind.xlsx", read_only=True, data_only=True)
    ws = wb[sheet_name]
    rows = list(ws.iter_rows(values_only=True))
    wb.close()
    hi = next(i for i, r in enumerate(rows) if r and r[0] and "Year" in str(r[0]))
    out = []
    for r in rows[hi + 1:]:
        if not r or not r[0] or not str(r[0]).strip():
            continue
        out.append({
            "year_raw": str(r[0]).strip(),
            "year": clean_year(r[0]),
            "year_status": year_status(str(r[0]).strip()),
            "section": str(r[1]).strip(),
            "industry_raw": str(r[2]).strip(),
            "kind": clean_name(r[3]),
            "v1": num(r[4]),
            "v2": num(r[5]) if len(r) > 5 else None,
            "v3": num(r[6]) if len(r) > 6 else None,
        })
    return out


def parse_ridind(sheet_name):
    wb = openpyxl.load_workbook(CACHE / "ridind.xlsx", read_only=True, data_only=True)
    ws = wb[sheet_name]
    rows = list(ws.iter_rows(values_only=True))
    wb.close()
    hi = next(i for i, r in enumerate(rows) if r and r[0] and "Year" in str(r[0]))
    out = []
    for r in rows[hi + 1:]:
        if not r or not r[0] or not str(r[0]).strip():
            continue
        code_raw = str(r[2]).strip() if len(r) > 2 and r[2] is not None else ""
        code = code_raw.split()[0] if code_raw else ""
        out.append({
            "year_raw": str(r[0]).strip(),
            "year": clean_year(r[0]),
            "year_status": year_status(str(r[0]).strip()),
            "level": str(r[1]).strip(),
            "code": code,
            "name": clean_name(r[3]),
            "count": num(r[4]),
            "r1": num(r[7]) if len(r) > 7 else None,
            "r2": num(r[8]) if len(r) > 8 else None,
            "r3": num(r[9]) if len(r) > 9 else None,
        })
    return out


t1 = parse_ridkind("Table 1")
t2 = parse_ridkind("Table 2")
ind1 = parse_ridind("Table 1")
ind3 = parse_ridind("Table 3")

# section name lookup from Table 1 main sections
sec_name = {}
for r in t1:
    if r["section"] not in ("A-U", "Z") and r["section"] not in sec_name:
        sec_name[r["section"]] = clean_name(r["industry_raw"])
sec_name["A-U"] = "All industries"
sec_name["Z"] = "Missing industry"

t1_idx = {(r["year"], r["section"], r["kind"]): r for r in t1}
t2_idx = {(r["year"], r["section"], r["kind"]): r for r in t2}

years = []
for r in t1:
    if r["year"] not in years:
        years.append(r["year"])
years.sort()
assert len(years) == 12, years

# ---------- 1. panel year x section x kind ----------
panel_rows = []
sections_15 = ["A-U"] + MAIN_SECTIONS
kinds_17 = []
for r in t1:
    if r["kind"] not in kinds_17:
        kinds_17.append(r["kind"])
assert len(kinds_17) == 17, len(kinds_17)
for y in years:
    for sec in sections_15:
        for k in kinds_17:
            a = t1_idx.get((y, sec, k))
            b = t2_idx.get((y, sec, k))
            if a is None or b is None:
                raise SystemExit(f"missing cell {y} {sec} {k} {a} {b}")
            fw = a["v1"] or 0.0
            fe = a["v2"] or 0.0
            fs = a["v3"] or 0.0
            nf = b["v1"] or 0.0
            ns = b["v2"] or 0.0
            no = b["v3"] or 0.0
            den = fw + nf
            den_e = fe + nf
            share = round(100 * fw / den, 4) if den else None
            ci = wilson(int(fw), int(den)) if den else None
            share_e = round(100 * fe / den_e, 4) if den_e else None
            panel_rows.append({
                "year": y,
                "year_status": a["year_status"],
                "section": sec,
                "section_name": sec_name.get(sec, ""),
                "kind": k,
                "fatal_workers": int(fw),
                "fatal_employees": int(fe),
                "fatal_self_employed": int(fs),
                "nonfatal_employees": int(nf),
                "nonfatal_specified": int(ns),
                "nonfatal_over7day": int(no),
                "fatal_share_pct": "" if share is None else share,
                "fatal_share_ci95_low": "" if ci is None else round(ci[0], 4),
                "fatal_share_ci95_high": "" if ci is None else round(ci[1], 4),
                "fatal_share_emp_pct": "" if share_e is None else share_e,
            })

with open(OUT / "ridkind_panel_year_section_kind.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(panel_rows[0].keys()))
    w.writeheader()
    w.writerows(panel_rows)

# ---------- 2. year totals ----------
yt_rows = []
for y in years:
    a = t1_idx[(y, "A-U", "All accident kinds")]
    b = t2_idx[(y, "A-U", "All accident kinds")]
    z = t1_idx.get((y, "Z", "All accident kinds"))
    fw = a["v1"] or 0.0
    fe = a["v2"] or 0.0
    fs = a["v3"] or 0.0
    nf = b["v1"] or 0.0
    sum_f = sum(t1_idx[(y, s, "All accident kinds")]["v1"] or 0 for s in MAIN_SECTIONS)
    sum_n = sum(t2_idx[(y, s, "All accident kinds")]["v1"] or 0 for s in MAIN_SECTIONS)
    zf = (z or {}).get("v1") or 0.0
    den = fw + nf
    ci = wilson(int(fw), int(den))
    yt_rows.append({
        "year": y,
        "year_status": a["year_status"],
        "fatal_workers": int(fw),
        "fatal_employees": int(fe),
        "fatal_self_employed": int(fs),
        "fatal_missing_industry_z": int(zf),
        "nonfatal_employees": int(nf),
        "sum_14_sections_fatal": int(sum_f),
        "sum_14_sections_nonfatal": int(sum_n),
        "closure_fatal": int(fw - sum_f - zf),
        "closure_nonfatal": int(nf - sum_n),
        "fatal_share_pct": round(100 * fw / den, 4) if den else "",
        "fatal_share_ci95_low": round(ci[0], 4) if ci else "",
        "fatal_share_ci95_high": round(ci[1], 4) if ci else "",
        "fatal_share_emp_pct": round(100 * fe / (fe + nf), 4) if (fe + nf) else "",
    })

with open(OUT / "ridkind_year_totals.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(yt_rows[0].keys()))
    w.writeheader()
    w.writerows(yt_rows)

# ---------- 3. RIDIND section rates ----------
def pick_sections(rows):
    d = {}
    for r in rows:
        if r["level"] in ("All", "Section") and (r["code"] in MAIN_SECTIONS or r["code"] == "All" or r["code"] == "A-U"):
            key = "ALL" if r["code"] in ("All", "A-U") else r["code"]
            d[(r["year"], key)] = r
    return d


i1 = pick_sections(ind1)
i3 = pick_sections(ind3)
rate_rows = []
for y in years:
    for sec in ["ALL"] + MAIN_SECTIONS:
        r1 = i1.get((y, sec))
        r3 = i3.get((y, sec))
        if r1 is None or r3 is None:
            raise SystemExit(f"missing ridind {y} {sec}")
        rate_rows.append({
            "year": y,
            "year_status": r1["year_status"],
            "section": sec,
            "section_name": r1["name"],
            "fatal_count": int(r1["count"] or 0),
            "fatal_rate_per_100k_workers": r1["r1"],
            "fatal_rate_per_100k_employees": r1["r2"],
            "fatal_rate_per_100k_self_employed": r1["r3"],
            "nonfatal_count": int(r3["count"] or 0),
            "nonfatal_rate_per_100k_employees": r3["r1"],
            "nonfatal_rate_specified_per_100k_employees": r3["r2"],
            "nonfatal_rate_over7_per_100k_employees": r3["r3"],
        })

with open(OUT / "ridind_section_rates.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(rate_rows[0].keys()))
    w.writeheader()
    w.writerows(rate_rows)

meta = {
    "source_files": {
        "ridkind.xlsx": "HSE RIDKIND published 2026-11-19, cached 2026-12-26",
        "ridind.xlsx": "HSE RIDIND published 2026-11-19, cached 2026-12-26",
    },
    "years": years,
    "main_sections": MAIN_SECTIONS,
    "panel_rows": len(panel_rows),
    "year_total_rows": len(yt_rows),
    "ridind_rows": len(rate_rows),
    "closure_all_zero": all(r["closure_fatal"] == 0 and r["closure_nonfatal"] == 0 for r in yt_rows),
    "z_nonzero": [r["year"] for r in yt_rows if r["fatal_missing_industry_z"] > 0],
    "section_names": sec_name,
    "kinds": kinds_17,
}
(OUT / "build_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
print("written panel rows", len(panel_rows), "year totals", len(yt_rows), "ridind", len(rate_rows))
print("closure_all_zero", meta["closure_all_zero"], "z_nonzero", meta["z_nonzero"])
