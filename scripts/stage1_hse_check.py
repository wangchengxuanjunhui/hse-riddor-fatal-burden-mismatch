# -*- coding: utf-8 -*-
"""round-015 候选 1 阶段 1：英国 HSE RIDDOR 行业 × 事故机制致死性梯度
数据口径核对 + 机制致死份额复算 + 行业负担错位 + shift-share 分解（只读缓存，结果写 JSON）。

输入（只读）：
  论文流水线/_src/round015_radar/_cache_hse/ridkind.xlsx  （Table 1 致命、Table 2 非致命）
  论文流水线/_src/round015_radar/_cache_hse/ridind.xlsx   （Table 1 致命率、Table 3 非致命率）
输出：
  阶段1-HSE机制致死/stage1_hse_check.json
  _src/round015_hse_mech/stage1_hse_check_out.txt（stdout 转存由 shell 完成）
"""
import json, math, re, sys
from pathlib import Path
from collections import defaultdict

import openpyxl

HERE = Path(__file__).resolve().parent
PIPE = HERE.parent.parent                     # 论文流水线
CACHE = PIPE / "_src" / "round015_radar" / "_cache_hse"
OUTDIR = PIPE / "阶段1-HSE机制致死"
OUTDIR.mkdir(parents=True, exist_ok=True)

sys.stdout.reconfigure(encoding="utf-8")

NOTE_RE = re.compile(r"\s*\[Note\s*\d+\]\s*")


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
    y = str(s).strip().split()[0]          # drop trailing [Note 10]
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
            "status": year_status(str(r[0]).strip()),
            "section": str(r[1]).strip(),
            "industry_raw": str(r[2]).strip(),
            "industry": clean_name(r[2]),
            "kind": str(r[3]).strip(),
            "v1": num(r[4]),
            "v2": num(r[5]) if len(r) > 5 else None,
            "v3": num(r[6]) if len(r) > 6 else None,
        })
    return out


t1 = parse_ridkind("Table 1")
t2 = parse_ridkind("Table 2")

# ---------- 1. 结构核对：年份、机制、行业对齐 ----------
def ordered_unique(seq):
    seen = []
    for x in seq:
        if x not in seen:
            seen.append(x)
    return seen

years_raw_t1 = ordered_unique([r["year_raw"] for r in t1])
years_raw_t2 = ordered_unique([r["year_raw"] for r in t2])
years_canon = ordered_unique([r["year"] for r in t1])
kinds_t1 = ordered_unique([r["kind"] for r in t1])
kinds_t2 = ordered_unique([r["kind"] for r in t2])

inds_t1 = ordered_unique([(r["section"], r["industry"]) for r in t1])
inds_t2 = ordered_unique([(r["section"], r["industry"]) for r in t2])
sec_t1 = ordered_unique([r["section"] for r in t1])
sec_t2 = ordered_unique([r["section"] for r in t2])

# 15 SIC sections used in both tables
MAIN_SECTIONS = ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J-N", "O", "P", "Q", "R-U"]
align_issues = []
t1_main = sorted(set(r["section"] for r in t1) - {"A-U", "Z"})
t2_main = sorted(set(r["section"] for r in t2) - {"A-U"})
if t1_main != t2_main:
    align_issues.append({"issue": "section_mismatch", "t1": t1_main, "t2": t2_main})

# Z rows in Table 1
z_rows = [{"year": r["year"], "kind": r["kind"], "industry_raw": r["industry_raw"], "v": r["v1"]}
          for r in t1 if r["section"] == "Z" and r["kind"] == "All accident kinds"]
z_all = [r for r in t1 if r["section"] == "Z" and (r["v1"] or 0) != 0]

# ---------- helpers to index ----------
def idx(rows):
    d = {}
    for r in rows:
        d[(r["year"], r["section"], r["kind"])] = r
    return d

I1 = idx(t1)
I2 = idx(t2)

# 每年 All industries, All accident kinds 总数 & 分部门合计
year_totals = {}
for y in years_canon:
    a1 = I1.get((y, "A-U", "All accident kinds"))
    a2 = I2.get((y, "A-U", "All accident kinds"))
    if not a1 or not a2:
        align_issues.append({"issue": "missing_all_row", "year": y})
        continue
    f_workers = a1["v1"] or 0
    f_emp = a1["v2"] or 0
    f_self = a1["v3"] or 0
    n_total = a2["v1"] or 0
    sum_f = sum((I1.get((y, s, "All accident kinds")) or {}).get("v1") or 0 for s in MAIN_SECTIONS)
    sum_n = sum((I2.get((y, s, "All accident kinds")) or {}).get("v1") or 0 for s in MAIN_SECTIONS)
    z_f = (I1.get((y, "Z", "All accident kinds")) or {}).get("v1") or 0
    year_totals[y] = {
        "status": a1["status"],
        "fatal_workers": int(f_workers), "fatal_employees": int(f_emp), "fatal_self_employed": int(f_self),
        "fatal_missing_industry_Z": int(z_f),
        "nonfatal_employees": int(n_total),
        "sum_14_sections_fatal": int(sum_f), "sum_14_sections_nonfatal": int(sum_n),
        "fatal_workers_minus_sections_minus_Z": int(f_workers - sum_f - z_f),
        "nonfatal_minus_sections": int(n_total - sum_n),
    }

# 机制列表（排除 All accident kinds）
kinds_main = [k for k in kinds_t1 if k != "All accident kinds"]
if kinds_main != [k for k in kinds_t2 if k != "All accident kinds"]:
    align_issues.append({"issue": "kind_list_mismatch"})

# ---------- 2. 机制×年份：2014/15–2024/25 汇总（剔除 2025/26p） ----------
POOL_YEARS = [y for y in years_canon if y != "2025/26"]
POOL_YEARS_INCL = years_canon[:]


def sum_kind(years, section, kind):
    f = sum((I1.get((y, section, kind)) or {}).get("v1") or 0 for y in years)
    fe = sum((I1.get((y, section, kind)) or {}).get("v2") or 0 for y in years)
    n = sum((I2.get((y, section, kind)) or {}).get("v1") or 0 for y in years)
    return f, fe, n


mech_rows = []
tot_f = tot_fe = tot_n = 0.0
for k in kinds_main:
    f, fe, n = sum_kind(POOL_YEARS, "A-U", k)
    tot_f += f; tot_fe += fe; tot_n += n
    mech_rows.append({"kind": k, "fatal_workers": int(f), "fatal_employees": int(fe), "nonfatal_employees": int(n)})
for m in mech_rows:
    den = m["fatal_workers"] + m["nonfatal_employees"]
    m["fatal_share_pct"] = round(100 * m["fatal_workers"] / den, 3) if den else None
    m["fatal_share_ci95"] = [round(x, 3) for x in wilson(m["fatal_workers"], den)] if den else None
    den_e = m["fatal_employees"] + m["nonfatal_employees"]
    m["fatal_share_emp_pct"] = round(100 * m["fatal_employees"] / den_e, 3) if den_e else None
    m["pct_of_fatal"] = round(100 * m["fatal_workers"] / tot_f, 2) if tot_f else None
    m["pct_of_nonfatal"] = round(100 * m["nonfatal_employees"] / tot_n, 2) if tot_n else None
    m["mismatch_pp"] = round(m["pct_of_fatal"] - m["pct_of_nonfatal"], 2) if tot_f and tot_n else None
mech_rows.sort(key=lambda x: -x["fatal_workers"])

# ---------- 3. 行业×年份：汇总（2014/15–2024/25）与 2024/25 单年 ----------
def ind_block(years):
    rows = []
    tf = tn = tfe = 0.0
    for s in MAIN_SECTIONS:
        f, fe, n = sum_kind(years, s, "All accident kinds")
        tf += f; tfe += fe; tn += n
        rows.append({"section": s, "fatal_workers": int(f), "fatal_employees": int(fe), "nonfatal_employees": int(n)})
    for r in rows:
        den = r["fatal_workers"] + r["nonfatal_employees"]
        r["fatal_share_pct"] = round(100 * r["fatal_workers"] / den, 3) if den else None
        r["fatal_share_ci95"] = [round(x, 3) for x in wilson(r["fatal_workers"], den)] if den else None
        den_e = r["fatal_employees"] + r["nonfatal_employees"]
        r["fatal_share_emp_pct"] = round(100 * r["fatal_employees"] / den_e, 3) if den_e else None
        r["pct_of_fatal"] = round(100 * r["fatal_workers"] / tf, 2) if tf else None
        r["pct_of_nonfatal"] = round(100 * r["nonfatal_employees"] / tn, 2) if tn else None
        r["mismatch_pp"] = round(r["pct_of_fatal"] - r["pct_of_nonfatal"], 2) if tf and tn else None
    rows.sort(key=lambda x: -x["fatal_workers"])
    return rows, {"fatal_workers": int(tf), "fatal_employees": int(tfe), "nonfatal_employees": int(tn)}


ind_pool, ind_pool_tot = ind_block(POOL_YEARS)
ind_2425, ind_2425_tot = ind_block(["2024/25"])
ind_1415, ind_1415_tot = ind_block(["2014/15"])

# ---------- 4. 年度变化 ----------
def pct(a, b):
    return round(100 * (b - a) / a, 1) if a else None

y0, y1 = "2014/15", "2024/25"
change = {
    "2014_15_to_2024_25": {
        "fatal": {"from": year_totals[y0]["fatal_workers"], "to": year_totals[y1]["fatal_workers"],
                  "pct": pct(year_totals[y0]["fatal_workers"], year_totals[y1]["fatal_workers"])},
        "nonfatal": {"from": year_totals[y0]["nonfatal_employees"], "to": year_totals[y1]["nonfatal_employees"],
                     "pct": pct(year_totals[y0]["nonfatal_employees"], year_totals[y1]["nonfatal_employees"])},
        "fatal_share_pct_from": round(100 * year_totals[y0]["fatal_workers"] / (year_totals[y0]["fatal_workers"] + year_totals[y0]["nonfatal_employees"]), 3),
        "fatal_share_pct_to": round(100 * year_totals[y1]["fatal_workers"] / (year_totals[y1]["fatal_workers"] + year_totals[y1]["nonfatal_employees"]), 3),
    },
    "2014_15_to_2025_26p": {
        "fatal": {"from": year_totals[y0]["fatal_workers"], "to": year_totals["2025/26"]["fatal_workers"],
                  "pct": pct(year_totals[y0]["fatal_workers"], year_totals["2025/26"]["fatal_workers"])},
        "nonfatal": {"from": year_totals[y0]["nonfatal_employees"], "to": year_totals["2025/26"]["nonfatal_employees"],
                     "pct": pct(year_totals[y0]["nonfatal_employees"], year_totals["2025/26"]["nonfatal_employees"])},
    },
}

# ---------- 5. shift-share 分解（2014/15 -> 2024/25） ----------
# F = sum_i N_i * r_i ;  ΔF = Σ (ΔN_i)*r_i1 [非致死数量/报告口径效应]
#                              + Σ N_i1*(Δr_i) [致死比效应]
#                              + Σ ΔN_i*Δr_i   [交互]
# 同时给直接行业贡献 ΔF_i。
def shift_share(level, key_name):
    items = []
    tot_delta = 0.0
    comp_n = comp_r = comp_int = 0.0
    for k in level:
        if key_name == "section":
            sec, kd = k, "All accident kinds"
        else:
            sec, kd = "A-U", k
        f1, _, n1 = sum_kind(["2014/15"], sec, kd)
        f2, _, n2 = sum_kind(["2024/25"], sec, kd)
        r1 = f1 / n1 if n1 else 0.0
        r2 = f2 / n2 if n2 else 0.0
        dn = n2 - n1
        dr = r2 - r1
        c_n = dn * r1
        c_r = n1 * dr
        c_i = dn * dr
        delta = f2 - f1
        tot_delta += delta
        comp_n += c_n; comp_r += c_r; comp_int += c_i
        items.append({
            key_name: k, "fatal_1415": int(f1), "fatal_2425": int(f2), "delta_fatal": int(round(delta)),
            "nonfatal_1415": int(n1), "nonfatal_2425": int(n2), "delta_nonfatal": int(round(dn)),
            "r_1415": r1, "r_2425": r2,
            "nonfatal_change_effect": round(c_n, 3), "lethality_change_effect": round(c_r, 3),
            "interaction_effect": round(c_i, 3),
        })
    items.sort(key=lambda x: -abs(x["delta_fatal"]))
    return {
        "total_delta_fatal": int(round(tot_delta)),
        "nonfatal_change_effect": round(comp_n, 3),
        "lethality_change_effect": round(comp_r, 3),
        "interaction_effect": round(comp_int, 3),
        "sum_components_check": round(comp_n + comp_r + comp_int, 6),
        "items": items,
        "note": "F=ΣN_i·r_i，r_i=F_i/N_i 为报告口径致死份额；非致死计数受报告率影响，分解仅作描述性构成分析，不做因果解读。",
    }


ss_ind = shift_share(MAIN_SECTIONS, "section")
ss_mech = shift_share(kinds_main, "kind")

# ---------- 6. RIDIND 率表核对 ----------
def parse_ridind(sheet_name, level_col="/"):
    wb = openpyxl.load_workbook(CACHE / "ridind.xlsx", read_only=True, data_only=True)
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
            "level": str(r[1]).strip(), "code": str(r[2]).strip(),
            "name": clean_name(r[3]), "count": num(r[4]),
            "rate": num(r[7]), "emp_rate": num(r[8]) if len(r) > 8 else None,
            "self_rate": num(r[9]) if len(r) > 9 else None,
        })
    return out


r1 = parse_ridind("Table 1")
r3 = parse_ridind("Table 3")
r1_sec = [r for r in r1 if r["level"] == "Section" and r["year"] in ("2014/15", "2024/25")]
r3_sec = [r for r in r3 if r["level"] == "Section" and r["year"] in ("2014/15", "2024/25")]


def sec_map(rows, year):
    out = {}
    for r in rows:
        if r["year"] != year:
            continue
        code = r["code"].split()[0] if r["code"] else ""
        if code in MAIN_SECTIONS or r["code"] in ("J-N", "R-U"):
            key = r["code"].split(" ")[0]
            out[key] = {"name": r["name"], "count": r["count"], "rate": r["rate"]}
    return out


ridind = {}
for y in ("2014/15", "2024/25"):
    fmap = sec_map(r1_sec, y)
    nmap = sec_map(r3_sec, y)
    rows = []
    for s in MAIN_SECTIONS:
        rows.append({"section": s,
                     "fatal_rate_per_100k_workers": (fmap.get(s) or {}).get("rate"),
                     "nonfatal_rate_per_100k_employees": (nmap.get(s) or {}).get("rate"),
                     "fatal_name": (fmap.get(s) or {}).get("name"),
                     "nonfatal_name": (nmap.get(s) or {}).get("name")})
    ridind[y] = rows

# 与 RIDKIND 2024/25 的一致性：RIDKIND 致命人数 vs RIDIND 致命数
consistency = []
for s in MAIN_SECTIONS:
    a1 = I1.get(("2024/25", s, "All accident kinds"))
    rf = next((x for x in ridind["2024/25"] if x["section"] == s), None)
    if a1 and rf:
        consistency.append({"section": s, "ridkind_fatal_2425": int(a1["v1"] or 0),
                            "ridind_fatal_rate": rf["fatal_rate_per_100k_workers"]})
# RIDIND 2024/25 的计数在 Table1 第5列按部门，核对 Section 合计与 All
all_fatal_2425 = sum(x["ridkind_fatal_2425"] for x in consistency)

# ---------- 7. Spearman ----------
def rank(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    rk = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        avg = (i + j) / 2 + 1
        for k in range(i, j + 1):
            rk[order[k]] = avg
        i = j + 1
    return rk


def spearman(xs, ys):
    rx, ry = rank(xs), rank(ys)
    n = len(xs)
    mx, my = sum(rx) / n, sum(ry) / n
    numr = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))
    return round(numr / den, 3) if den else None


sp_pool = spearman([x["pct_of_fatal"] for x in ind_pool], [x["pct_of_nonfatal"] for x in ind_pool])
sp_rate_2425 = spearman([x["fatal_rate_per_100k_workers"] for x in ridind["2024/25"]],
                        [x["nonfatal_rate_per_100k_employees"] for x in ridind["2024/25"]])
sp_rate_1415 = spearman([x["fatal_rate_per_100k_workers"] for x in ridind["2014/15"]],
                        [x["nonfatal_rate_per_100k_employees"] for x in ridind["2014/15"]])

out = {
    "source": "HSE RIDKIND (published 2026-11-19; ridkind.xlsx Table 1/Table 2) and RIDIND (ridind.xlsx Table 1/Table 3), cached 2026-12-26",
    "structure": {
        "years_t1": years_raw_t1, "years_t2": years_raw_t2, "years_canon": years_canon,
        "n_years": len(years_canon),
        "kinds_t1": len(kinds_t1), "kinds_t2": len(kinds_t2),
        "sections_t1": sec_t1, "sections_t2": sec_t2,
        "t1_main_industries": len(t1_main), "t2_main_industries": len(t2_main),
        "align_issues": align_issues,
        "z_rows_all": z_rows,
        "z_nonzero_rows": [{"year": r["year"], "kind": r["kind"], "industry_raw": r["industry_raw"], "v": r["v1"]} for r in z_all],
    },
    "year_totals": year_totals,
    "mechanism_pooled_2014_15_to_2024_25": {
        "years": POOL_YEARS, "fatal_workers": int(tot_f), "fatal_employees": int(tot_fe),
        "nonfatal_employees": int(tot_n),
        "fatal_share_pct": round(100 * tot_f / (tot_f + tot_n), 3),
        "fatal_share_ci95": [round(x, 3) for x in wilson(int(tot_f), int(tot_f + tot_n))],
        "fatal_share_emp_pct": round(100 * tot_fe / (tot_fe + tot_n), 3),
        "one_death_per_reported_injuries": round((tot_f + tot_n) / tot_f, 1),
        "mechanisms": mech_rows,
    },
    "industry_pooled_2014_15_to_2024_25": {"totals": ind_pool_tot, "rows": ind_pool,
                                             "spearman_fatal_share_vs_nonfatal_share": sp_pool},
    "industry_2024_25": {"totals": ind_2425_tot, "rows": ind_2425},
    "industry_2014_15": {"totals": ind_1415_tot, "rows": ind_1415},
    "change": change,
    "shift_share_2014_15_to_2024_25": {"industry": ss_ind, "mechanism": ss_mech},
    "ridind_rates": {
        "2014_15": ridind["2014/15"], "2024_25": ridind["2024/25"],
        "spearman_fatal_vs_nonfatal_rate_2014_15": sp_rate_1415,
        "spearman_fatal_vs_nonfatal_rate_2024_25": sp_rate_2425,
        "consistency_2024_25_section_fatal_sum": all_fatal_2425,
    },
    "notes_evidence": {
        "year_definition": "Year runs 1 April to 31 March (Note 11 ridkind / Note 16 ridind).",
        "provisional_revised": "2025/26 figures provisional ('p', finalised 2027); 2024/25 figures revised/finalised ('r').",
        "pandemic": "2020/21 and to a lesser extent 2021/22 affected by coronavirus pandemic; 2019/20 disruption in early 2020 may contribute (Note 10 ridkind / Note 13 ridind).",
        "reporting": "Non-fatal injuries substantially under-reported for all workers, particularly self-employed; non-fatal estimates presented for employees only; around half of such injuries reported (Note c).",
        "fatal_population": "Workers include employees and self-employed (Note 6); non-fatal table covers employees only (Note c).",
        "exclusions": "Non-fatal excludes railways (Note 2), offshore (Note 3), and from 2024/25 ONR-enforced workplaces (Note 4, <100 reports/year prior).",
        "health_social_care_note": "RIDIND Note 15: from 2015/16 excludes deaths to 'patients and service users' in England in CQC-registered health and social care premises, previously recorded under section Q (fatal table only).",
        "missing_industry": "RIDKIND Note 12: in 2025/26p one fatality to a self-employed worker with unknown industry (fall from height), recorded under Z Missing Industry.",
        "rate_source": "RIDIND rates use Annual Population Survey employment estimates; furlough-related temporary absence inflated denominator in 2020/21 and 2021/22 (Note 14).",
        "sic": "SIC 2007; Table 1/Table 2 main industries merge J-N and R-U into combined sections; RIDIND additionally has separate J,K,L,M,N and R,S,T,U sections.",
        "definition_2013": "RIDDOR changed from over-3-day to over-7-day absence on 1 October 2013; this series starts 2014/15, entirely after the change, so no pre/post comparison is possible within the series.",
    },
}

OUT = OUTDIR / "stage1_hse_check.json"
OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")

# ---------- stdout summary ----------
print("written", OUT, OUT.stat().st_size)
print("align_issues:", align_issues)
print("years:", years_canon)
print("T1 main:", t1_main, "T2 main:", t2_main)
print("Z nonzero:", [(r["year"], r["kind"], r["v1"]) for r in z_all])
print("\nyear totals:")
for y in years_canon:
    t = year_totals[y]
    print(f"  {y}: fatal={t['fatal_workers']} (emp {t['fatal_employees']}, self {t['fatal_self_employed']}, Z {t['fatal_missing_industry_Z']}) "
          f"nonfatal={t['nonfatal_employees']} sumF={t['sum_14_sections_fatal']} sumN={t['sum_14_sections_nonfatal']} "
          f"diffF={t['fatal_workers_minus_sections_minus_Z']} diffN={t['nonfatal_minus_sections']}")
print("\npooled mechanisms top:")
print("pooled fatal", int(tot_f), "nonfatal", int(tot_n), "share", round(100 * tot_f / (tot_f + tot_n), 3), "%")
for m in mech_rows:
    print(f"  {m['kind'][:42]:42s} F={m['fatal_workers']:5d} N={m['nonfatal_employees']:7d} "
          f"share={m['fatal_share_pct']:7.3f}% CI={m['fatal_share_ci95']} "
          f"pf={m['pct_of_fatal']:5.2f} pn={m['pct_of_nonfatal']:6.2f} mis={m['mismatch_pp']:6.2f}")
print("\nindustry pooled (top 15):")
for r in ind_pool:
    print(f"  {r['section']:4s} F={r['fatal_workers']:5d} N={r['nonfatal_employees']:7d} share={r['fatal_share_pct']:7.3f}% "
          f"pf={r['pct_of_fatal']:5.2f} pn={r['pct_of_nonfatal']:6.2f} mis={r['mismatch_pp']:6.2f} "
          f"CI={r['fatal_share_ci95']}")
print("\nindustry 2024/25:")
for r in ind_2425:
    print(f"  {r['section']:4s} F={r['fatal_workers']:4d} N={r['nonfatal_employees']:6d} share={r['fatal_share_pct']:7.3f}% "
          f"pf={r['pct_of_fatal']:5.2f} pn={r['pct_of_nonfatal']:6.2f} mis={r['mismatch_pp']:6.2f}")
print("\nchange:", json.dumps(change, ensure_ascii=False))
print("\nshift-share industry: total_delta", ss_ind["total_delta_fatal"],
      "N", ss_ind["nonfatal_change_effect"], "r", ss_ind["lethality_change_effect"], "int", ss_ind["interaction_effect"])
for it in ss_ind["items"][:8]:
    print("  ", it["section"], "dF", it["delta_fatal"], "dN", it["delta_nonfatal"],
          "r1", round(it["r_1415"], 5), "r2", round(it["r_2425"], 5),
          "cN", it["nonfatal_change_effect"], "cr", it["lethality_change_effect"], "ci", it["interaction_effect"])
print("\nshift-share mechanism: total_delta", ss_mech["total_delta_fatal"],
      "N", ss_mech["nonfatal_change_effect"], "r", ss_mech["lethality_change_effect"], "int", ss_mech["interaction_effect"])
for it in ss_mech["items"][:8]:
    print("  ", it["kind"][:38], "dF", it["delta_fatal"], "dN", it["delta_nonfatal"],
          "cN", it["nonfatal_change_effect"], "cr", it["lethality_change_effect"], "ci", it["interaction_effect"])
print("\nridind 2024/25 sections:")
for r in ridind["2024/25"]:
    print(f"  {r['section']:4s} fatal_rate={r['fatal_rate_per_100k_workers']} nonfatal_rate={r['nonfatal_rate_per_100k_employees']} name={str(r['fatal_name'])[:40]}")
print("spearman pooled fatal vs nonfatal share:", sp_pool)
print("spearman rates 2014/15:", sp_rate_1415, "2024/25:", sp_rate_2425)
