# -*- coding: utf-8 -*-
"""round-015 候选 1 阶段 2 独立核验脚本。

直接读取原始 xlsx 复算关键数字，与 results_stage2.json 及两份交叉格 CSV 对账。
输出：stdout 汇总 + verify_stage2_result.json（写入 阶段2-HSE机制致死/）。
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
OUT = PIPE / "阶段2-HSE机制致死"
CACHE = PIPE / "_src" / "round015_radar" / "_cache_hse"
CACHE_EURO = PIPE / "_src" / "round015_radar" / "_cache_eurostat"
sys.stdout.reconfigure(encoding="utf-8")

MAIN_SECTIONS = ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J-N", "O", "P", "Q", "R-U"]
MAIN_YEARS = ["2014/15", "2015/16", "2016/17", "2017/18", "2018/19", "2019/20", "2020/21",
              "2021/22", "2022/23", "2023/24", "2024/25"]
ALL_YEARS = MAIN_YEARS + ["2025/26"]

checks = {"total": 0, "failed": []}


def ck(cond, msg):
    checks["total"] += 1
    if not cond:
        checks["failed"].append(msg)


def close(a, b, tol=0.01):
    if a is None or b is None:
        return a is None and b is None
    return abs(float(a) - float(b)) <= tol


def wilson(k, n, z=1.959963984540054):
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return 100 * max(0.0, c - half), 100 * min(1.0, c + half)


def num(x):
    if x is None:
        return 0.0
    s = str(x).strip().replace(",", "")
    if s == "" or s.startswith("["):
        return 0.0
    try:
        return float(s)
    except Exception:
        return 0.0


def clean_year(s):
    y = str(s).strip().split()[0]
    return y[:-1] if y.endswith(("r", "p")) else y


NOTE_RE = re.compile(r"\s*\[Note\s*\d+\]\s*")


def parse_kind(sheet):
    wb = openpyxl.load_workbook(CACHE / "ridkind.xlsx", read_only=True, data_only=True)
    ws = wb[sheet]
    rows = list(ws.iter_rows(values_only=True))
    wb.close()
    hi = next(i for i, r in enumerate(rows) if r and r[0] and "Year" in str(r[0]))
    out = []
    for r in rows[hi + 1:]:
        if not r or not r[0] or not str(r[0]).strip():
            continue
        out.append({"year_raw": str(r[0]).strip(), "year": clean_year(r[0]),
                    "section": str(r[1]).strip(), "kind": NOTE_RE.sub("", str(r[3]).strip()),
                    "v1": num(r[4]), "v2": num(r[5]) if len(r) > 5 else 0.0,
                    "v3": num(r[6]) if len(r) > 6 else 0.0})
    return out


def parse_ind(sheet):
    wb = openpyxl.load_workbook(CACHE / "ridind.xlsx", read_only=True, data_only=True)
    ws = wb[sheet]
    rows = list(ws.iter_rows(values_only=True))
    wb.close()
    hi = next(i for i, r in enumerate(rows) if r and r[0] and "Year" in str(r[0]))
    out = []
    for r in rows[hi + 1:]:
        if not r or not r[0] or not str(r[0]).strip():
            continue
        code = str(r[2]).strip().split()[0] if len(r) > 2 and r[2] is not None else ""
        out.append({"year": clean_year(r[0]), "level": str(r[1]).strip(), "code": code,
                    "count": num(r[4]),
                    "r1": None if (len(r) <= 7 or r[7] is None or str(r[7]).startswith("[")) else float(str(r[7]).replace(",", "")),
                    "r2": None if (len(r) <= 8 or r[8] is None or str(r[8]).startswith("[")) else float(str(r[8]).replace(",", "")),
                    "r3": None if (len(r) <= 9 or r[9] is None or str(r[9]).startswith("[")) else float(str(r[9]).replace(",", ""))})
    return out


t1 = parse_kind("Table 1")
t2 = parse_kind("Table 2")
ind1 = parse_ind("Table 1")
ind3 = parse_ind("Table 3")

res = json.load(open(OUT / "results_stage2.json", encoding="utf-8"))
with open(OUT / "ridkind_panel_year_section_kind.csv", encoding="utf-8-sig") as f:
    panel = list(csv.DictReader(f))
with open(OUT / "ridkind_year_totals.csv", encoding="utf-8-sig") as f:
    ytcsv = list(csv.DictReader(f))
with open(OUT / "ridind_section_rates.csv", encoding="utf-8-sig") as f:
    ratescsv = list(csv.DictReader(f))
with open(OUT / "ridkind_cross_cell_section_kind_pooled.csv", encoding="utf-8-sig") as f:
    crosscsv = list(csv.DictReader(f))
with open(OUT / "ridkind_cross_cell_display_merged.csv", encoding="utf-8-sig") as f:
    dispcsv = list(csv.DictReader(f))

I1 = {(r["year"], r["section"], r["kind"]): r for r in t1}
I2 = {(r["year"], r["section"], r["kind"]): r for r in t2}
kinds16 = []
for r in t1:
    if r["section"] == "A-U" and r["kind"] != "All accident kinds" and r["kind"] not in kinds16:
        kinds16.append(r["kind"])

# ===== A. raw structure =====
years = [r["year"] for r in t1 if r["section"] == "A-U" and r["kind"] == "All accident kinds"]
ck(years == ALL_YEARS, "T1 years list")
ck(len(t1) == 3072, f"T1 rows {len(t1)}")
ck(len(t2) == 3060, f"T2 rows {len(t2)}")
s1 = sorted(set(r["section"] for r in t1))
ck(set(s1) == set(["A-U", "Z"] + MAIN_SECTIONS), f"T1 sections {s1}")
s2 = sorted(set(r["section"] for r in t2))
ck(set(s2) == set(["A-U"] + MAIN_SECTIONS), f"T2 sections {s2}")
ck(len(kinds16) == 16, f"kinds16 {len(kinds16)}")
k2 = []
for r in t2:
    if r["section"] == "A-U" and r["kind"] != "All accident kinds" and r["kind"] not in k2:
        k2.append(r["kind"])
ck(kinds16 == k2, "kind lists equal between T1 and T2")
for y in ALL_YEARS:
    a1 = I1[(y, "A-U", "All accident kinds")]
    a2 = I2[(y, "A-U", "All accident kinds")]
    z = I1.get((y, "Z", "All accident kinds")) or {"v1": 0.0}
    sf = sum(I1[(y, s, "All accident kinds")]["v1"] for s in MAIN_SECTIONS)
    sn = sum(I2[(y, s, "All accident kinds")]["v1"] for s in MAIN_SECTIONS)
    ck(int(a1["v1"] - sf - z["v1"]) == 0, f"fatal closure {y}")
    ck(int(a2["v1"] - sn) == 0, f"nonfatal closure {y}")
ck(sum(1 for r in t1 if r["section"] == "Z") == 12, "Z rows 12")
ck(sum(r["v1"] for r in t1 if r["section"] == "Z") == 1.0, "Z total 1")
ck(sum(1 for r in t1 if r["section"] == "Z" and r["year"] != "2025/26" and r["v1"] > 0) == 0, "Z nonzero only 2025/26")
ck(I1[("2024/25", "A-U", "All accident kinds")]["year_raw"].endswith("r"), "2024/25r revised")
ck(I1[("2025/26", "A-U", "All accident kinds")]["year_raw"].endswith("p"), "2025/26p provisional")
ck(len(panel) == 3060, f"panel rows {len(panel)}")
ck(len(ytcsv) == 12, f"yt rows {len(ytcsv)}")
ck(len(ratescsv) == 180, f"rates rows {len(ratescsv)}")

# ===== B. pooled main totals =====
main = res["main_pooled_2014_15_to_2024_25"]
F_main = sum(I1[(y, "A-U", "All accident kinds")]["v1"] for y in MAIN_YEARS)
FE_main = sum(I1[(y, "A-U", "All accident kinds")]["v2"] for y in MAIN_YEARS)
FS_main = sum(I1[(y, "A-U", "All accident kinds")]["v3"] for y in MAIN_YEARS)
N_main = sum(I2[(y, "A-U", "All accident kinds")]["v1"] for y in MAIN_YEARS)
ck(F_main == 1497, f"F main {F_main}")
ck(FE_main == 1015, f"FE main {FE_main}")
ck(FS_main == 482, f"FS main {FS_main}")
ck(N_main == 720618, f"N main {N_main}")
ck(main["fatal_workers"] == 1497 and main["fatal_employees"] == 1015 and main["fatal_self_employed"] == 482,
   "main totals in json")
ck(main["nonfatal_employees"] == 720618, "main nonfatal in json")
ck(close(main["fatal_share_pct"], 100 * F_main / (F_main + N_main), 0.001), "main share recompute")
ci = wilson(F_main, F_main + N_main)
ck(close(main["fatal_share_ci95"][0], ci[0], 0.001), "main ci low")
ck(close(main["fatal_share_ci95"][1], ci[1], 0.001), "main ci high")
ck(close(main["fatal_share_employee_pct"], 100 * FE_main / (FE_main + N_main), 0.001), "main emp share")
ck(close(main["one_death_per_reported_injuries"], (F_main + N_main) / F_main, 0.1), "one per")
ck(close(main["fatal_share_pct"], 0.207, 0.001), "main share 0.207")

# mechanism pooled main recompute from raw
me = res["pooled_mechanism_main"]
ck(len(me["rows"]) == 16, "mech rows 16")
sf = sum(r["fatal_workers"] for r in me["rows"])
sn = sum(r["nonfatal_employees"] for r in me["rows"])
ck(sf == F_main and sn == N_main, "mech rows sum to main totals")
ck(sum(r["fatal_employees"] for r in me["rows"]) == FE_main, "mech emp sum")
ck(sum(r["fatal_self_employed"] for r in me["rows"]) == FS_main, "mech self sum")
ck(close(sum(r["pct_of_fatal"] for r in me["rows"]), 100.0, 0.1), "mech pct fatal sum 100")
ck(close(sum(r["pct_of_nonfatal"] for r in me["rows"]), 100.0, 0.1), "mech pct nonfatal sum 100")
ck(close(sum(r["mismatch_pp"] for r in me["rows"]), 0.0, 0.1), "mech mismatch sum 0")
for r in me["rows"]:
    F = sum(I1[(y, "A-U", r["kind"])]["v1"] for y in MAIN_YEARS)
    Fe = sum(I1[(y, "A-U", r["kind"])]["v2"] for y in MAIN_YEARS)
    Fs = sum(I1[(y, "A-U", r["kind"])]["v3"] for y in MAIN_YEARS)
    N = sum(I2[(y, "A-U", r["kind"])]["v1"] for y in MAIN_YEARS)
    ck(r["fatal_workers"] == F and r["fatal_employees"] == Fe and r["fatal_self_employed"] == Fs,
       f"mech {r['kind']} counts")
    ck(r["nonfatal_employees"] == N, f"mech {r['kind']} nonfatal")
    ck(close(r["fatal_share_pct"], 100 * F / (F + N), 0.001), f"mech {r['kind']} share")
    ciw = wilson(F, F + N)
    ck(close(r["fatal_share_ci95"][0], ciw[0], 0.01) and close(r["fatal_share_ci95"][1], ciw[1], 0.01),
       f"mech {r['kind']} ci")
    ck(close(r["pct_of_fatal"], 100 * F / F_main, 0.01), f"mech {r['kind']} pctF")
    ck(close(r["pct_of_nonfatal"], 100 * N / N_main, 0.02), f"mech {r['kind']} pctN")
    ck(close(r["mismatch_pp"], r["pct_of_fatal"] - r["pct_of_nonfatal"], 0.011), f"mech {r['kind']} mismatch")
    ck(close(r["fatal_share_employee_pct"], 100 * Fe / (Fe + N), 0.001), f"mech {r['kind']} emp share")
by_kind = {r["kind"]: r for r in me["rows"]}
ck(by_kind["Falls from a height"]["fatal_workers"] == 404 and by_kind["Falls from a height"]["nonfatal_employees"] == 57031, "Falls counts")
ck(by_kind["Drowning or asphyxiation"]["fatal_workers"] == 41 and by_kind["Drowning or asphyxiation"]["nonfatal_employees"] == 98, "Drowning counts")
ck(close(by_kind["Drowning or asphyxiation"]["fatal_share_pct"], 29.496, 0.001), "Drowning share")
ck(close(by_kind["Exposure to an explosion"]["fatal_share_pct"], 5.976, 0.001), "Explosion share")
ck(close(by_kind["Slips, trips or falls on same level"]["fatal_share_pct"], 0.010, 0.001), "Slips share")
ck(by_kind["Struck by moving vehicle"]["fatal_workers"] == 270 and by_kind["Struck by moving vehicle"]["nonfatal_employees"] == 15804, "Vehicle counts")
ck(by_kind["Injured while handling, lifting or carrying"]["fatal_workers"] == 7, "handling 7")
ck(by_kind["Exposure to fire"]["fatal_workers"] == 15 and by_kind["Exposure to fire"]["nonfatal_employees"] == 1689, "fire counts")

# ===== C. industry pooled =====
ind = res["pooled_industry_main"]
ck(len(ind["rows"]) == 14, "industry rows 14")
ck(sum(r["fatal_workers"] for r in ind["rows"]) == F_main, "industry fatal sum")
ck(sum(r["nonfatal_employees"] for r in ind["rows"]) == N_main, "industry nonfatal sum")
ck(close(sum(r["pct_of_fatal"] for r in ind["rows"]), 100.0, 0.1), "ind pctF sum")
ck(close(sum(r["pct_of_nonfatal"] for r in ind["rows"]), 100.0, 0.1), "ind pctN sum")
ck(close(sum(r["mismatch_pp"] for r in ind["rows"]), 0.0, 0.1), "ind mismatch sum")
for r in ind["rows"]:
    s = r["section"]
    F = sum(I1[(y, s, "All accident kinds")]["v1"] for y in MAIN_YEARS)
    Fe = sum(I1[(y, s, "All accident kinds")]["v2"] for y in MAIN_YEARS)
    Fs = sum(I1[(y, s, "All accident kinds")]["v3"] for y in MAIN_YEARS)
    N = sum(I2[(y, s, "All accident kinds")]["v1"] for y in MAIN_YEARS)
    ck(r["fatal_workers"] == F and r["fatal_employees"] == Fe and r["fatal_self_employed"] == Fs, f"ind {s} counts")
    ck(r["nonfatal_employees"] == N, f"ind {s} nonfatal")
    ck(close(r["fatal_share_pct"], 100 * F / (F + N), 0.001), f"ind {s} share")
    ciw = wilson(F, F + N)
    ck(close(r["fatal_share_ci95"][0], ciw[0], 0.01) and close(r["fatal_share_ci95"][1], ciw[1], 0.01), f"ind {s} ci")
    ck(close(r["pct_of_fatal"], 100 * F / F_main, 0.01), f"ind {s} pctF")
    ck(close(r["pct_of_nonfatal"], 100 * N / N_main, 0.02), f"ind {s} pctN")
    ck(close(r["mismatch_pp"], r["pct_of_fatal"] - r["pct_of_nonfatal"], 0.011), f"ind {s} mismatch")
by_sec = {r["section"]: r for r in ind["rows"]}
ck(by_sec["F"]["fatal_workers"] == 424 and by_sec["F"]["nonfatal_employees"] == 47972, "F counts")
ck(by_sec["A"]["fatal_workers"] == 292 and by_sec["A"]["nonfatal_employees"] == 8624, "A counts")
ck(by_sec["Q"]["fatal_workers"] == 13 and by_sec["Q"]["nonfatal_employees"] == 132029, "Q counts")
ck(close(by_sec["F"]["mismatch_pp"], 21.66, 0.01), "F mismatch 21.66")
ck(close(by_sec["A"]["mismatch_pp"], 18.31, 0.01), "A mismatch 18.31")
ck(close(by_sec["Q"]["mismatch_pp"], -17.45, 0.01), "Q mismatch -17.45")

# ===== D. burden mismatch =====
bm = res["burden_mismatch"]
ck(bm["industry_main"]["n_units"] == 14 and bm["mechanism_main"]["n_units"] == 16, "bmi n units")
abs_sum_i = sum(abs(r["mismatch_pp"]) for r in ind["rows"])
cks = abs_sum_i / 2
ck(close(bm["industry_main"]["bmi_pp"], cks, 0.05), f"industry bmi recompute {cks}")
abs_sum_m = sum(abs(r["mismatch_pp"]) for r in me["rows"])
ck(close(bm["mechanism_main"]["bmi_pp"], abs_sum_m / 2, 0.05), "mech bmi recompute")
ck(close(bm["industry_main"]["bmi_pp"], 47.16, 0.01), "industry bmi 47.16")
ck(close(bm["mechanism_main"]["bmi_pp"], 64.92, 0.01), "mech bmi 64.92")
ck(close(bm["industry_main"]["spearman_share_fatal_vs_nonfatal"], 0.163, 0.001), "ind spearman 0.163")
ck(close(bm["mechanism_main"]["spearman_share_fatal_vs_nonfatal"], -0.065, 0.001), "mech spearman -0.065")
ck(bm["mechanism_main"]["top_positive"][0]["unit"] == "Falls from a height" and close(bm["mechanism_main"]["top_positive"][0]["diff_pp"], 19.08, 0.01), "top pos mech")
ck(bm["mechanism_main"]["top_negative"][0]["unit"] == "Slips, trips or falls on same level" and close(bm["mechanism_main"]["top_negative"][0]["diff_pp"], -28.29, 0.01), "top neg mech")
ck(bm["industry_main"]["top_positive"][0]["unit"] == "F" and close(bm["industry_main"]["top_positive"][0]["diff_pp"], 21.66, 0.01), "top pos ind")
ck(bm["industry_main"]["top_negative"][0]["unit"] == "Q" and close(bm["industry_main"]["top_negative"][0]["diff_pp"], -17.45, 0.01), "top neg ind")
ck(close(bm["industry_incl_2025_26p"]["bmi_pp"], 46.53, 0.01) and close(bm["mechanism_incl_2025_26p"]["bmi_pp"], 64.87, 0.01), "bmi incl provisional")
ck(close(bm["industry_excl_pandemic"]["bmi_pp"], 47.23, 0.01) and close(bm["mechanism_excl_pandemic"]["bmi_pp"], 64.62, 0.01), "bmi excl pandemic")

# ===== E. employee-only sensitivity =====
emp = res["employee_only_sensitivity"]
ck(emp["pooled_mechanism"]["totals"]["fatal_used"] == 1015, "emp fatal total 1015")
ck(close(emp["pooled_mechanism"]["totals"]["fatal_share_pct"], 100 * 1015 / (1015 + 720618), 0.001), "emp share recompute")
ck(close(emp["max_abs_mechanism_share_delta_pp"], 7.896, 0.001), "emp max mech delta")
ck(close(emp["max_abs_industry_share_delta_pp"], 2.095, 0.001), "emp max ind delta")
ck(close(emp["bmi_mechanism"]["bmi_pp"], 62.48, 0.01), "emp bmi mech 62.48")
ck(close(emp["bmi_industry"]["bmi_pp"], 37.8, 0.01), "emp bmi ind 37.8")
emx = max(emp["mechanism_share_delta_vs_main"], key=lambda x: abs(x["delta_pp"]))
ck(emx["kind"] == "Drowning or asphyxiation", "emp max delta kind")
ck(any(abs(x["delta_pp"]) > 0 for x in emp["mechanism_share_delta_vs_main"]), "emp deltas nonzero")

# ===== F. include 2025/26p =====
inc = res["include_2025_26p_sensitivity"]
F_2025 = I1[("2025/26", "A-U", "All accident kinds")]["v1"]
N_2025 = I2[("2025/26", "A-U", "All accident kinds")]["v1"]
ck(F_2025 == 126 and N_2025 == 58298, "2025/26 raw counts")
ck(inc["fatal_workers_incl_AU"] == F_main + F_2025 == 1623, "incl fatal 1623")
ck(inc["fatal_workers_14_sections"] == 1622 and inc["fatal_missing_industry_z"] == 1, "incl 14 sections 1622 + Z 1")
ck(inc["nonfatal_employees"] == N_main + N_2025 == 778916, "incl nonfatal")
ck(close(inc["fatal_share_pct"], 100 * 1623 / (1623 + 778916), 0.001), "incl share recompute")
ck(len(inc["pooled_mechanism"]["rows"]) == 16 and sum(r["fatal_workers"] for r in inc["pooled_mechanism"]["rows"]) == 1623, "incl mech sum")
ck(len(inc["pooled_industry"]["rows"]) == 14 and sum(r["fatal_workers"] for r in inc["pooled_industry"]["rows"]) == 1622, "incl ind sum")
ck(close(inc["pooled_mechanism"]["totals"]["fatal_share_pct"], 100 * 1623 / (1623 + 778916), 0.001), "incl mech share")
ck(close(inc["max_abs_mechanism_share_delta_pp"], 0.31, 0.01) and close(inc["max_abs_industry_share_delta_pp"], 0.64, 0.01), "incl deltas")

# ===== G. exclude pandemic =====
exp = res["exclude_pandemic_sensitivity"]
NP = ["2014/15", "2015/16", "2016/17", "2017/18", "2018/19", "2019/20", "2022/23", "2023/24", "2024/25"]
ck(exp["years"] == NP, "excl pandemic years 9")
F_np = sum(I1[(y, "A-U", "All accident kinds")]["v1"] for y in NP)
N_np = sum(I2[(y, "A-U", "All accident kinds")]["v1"] for y in NP)
ck(F_np == 1229 and exp["fatal_workers"] == 1229, f"excl fatal {F_np}")
ck(N_np == 606908 and exp["nonfatal_employees"] == 606908, f"excl nonfatal {N_np}")
ck(close(exp["fatal_share_pct"], 100 * 1229 / (1229 + 606908), 0.001), "excl share recompute")
ck(close(exp["bmi_mechanism"]["bmi_pp"], 64.62, 0.01) and close(exp["bmi_industry"]["bmi_pp"], 47.23, 0.01), "excl bmi")

# ===== H. change =====
ch = res["change"]
c1 = ch["2014_15_to_2024_25"]
ck(c1["fatal_workers"]["from"] == 142 and c1["fatal_workers"]["to"] == 128, "change fatal 142 to 128")
ck(close(c1["fatal_workers"]["pct"], -9.9, 0.05), "change fatal pct")
ck(c1["nonfatal_employees"]["from"] == 75919 and c1["nonfatal_employees"]["to"] == 59931, "change nonfatal")
ck(close(c1["nonfatal_employees"]["pct"], -21.1, 0.05), "change nonfatal pct")
ck(close(c1["fatal_share_pct"]["from"], 0.1867, 0.001) and close(c1["fatal_share_pct"]["to"], 0.2131, 0.001), "change fatal share")
c2 = ch["2014_15_to_2025_26p"]
ck(c2["fatal_workers"]["to"] == 126 and close(c2["fatal_workers"]["pct"], -11.3, 0.05), "change to 2025/26 fatal")
ck(c2["nonfatal_employees"]["to"] == 58298 and close(c2["nonfatal_employees"]["pct"], -23.2, 0.05), "change to 2025/26 nonfatal")
ck(close(c2["fatal_share_pct"]["to"], 0.2157, 0.001), "change to 2025/26 share")

# ===== I. shift-share =====
ss = res["shift_share_2014_15_to_2024_25"]
for lev, n_items in (("industry", 14), ("mechanism", 16)):
    s = ss[lev]
    ck(s["total_delta_fatal"] == -14, f"ss {lev} total -14")
    ck(len(s["items"]) == n_items, f"ss {lev} items {n_items}")
    ck(close(s["nonfatal_change_effect"] + s["lethality_change_effect"] + s["interaction_effect"],
             s["total_delta_fatal"], 0.01), f"ss {lev} component sum")
    ck(close(sum(it["delta_fatal"] for it in s["items"]), -14, 0.01), f"ss {lev} item delta sum")
    ck(close(s["sum_components_check"], -14.0, 0.01), f"ss {lev} sum check field")
ck(close(ss["industry"]["nonfatal_change_effect"], -33.242, 0.01), "ss ind N effect")
ck(close(ss["industry"]["lethality_change_effect"], 29.234, 0.01), "ss ind r effect")
ck(close(ss["industry"]["interaction_effect"], -9.992, 0.01), "ss ind interaction")
ck(close(ss["mechanism"]["nonfatal_change_effect"], -26.023, 0.01), "ss mech N effect")
ck(close(ss["mechanism"]["lethality_change_effect"], 20.398, 0.01), "ss mech r effect")
ck(close(ss["mechanism"]["interaction_effect"], -8.374, 0.01), "ss mech interaction")

# ===== J. RIDIND external =====
ri = res["ridind_external"]
i1map = {}
i3map = {}
for r in ind1:
    if r["level"] in ("All", "Section") and (r["code"] in MAIN_SECTIONS or r["code"] in ("All", "A-U")):
        i1map[(r["year"], "ALL" if r["code"] in ("All", "A-U") else r["code"])] = r
for r in ind3:
    if r["level"] in ("All", "Section") and (r["code"] in MAIN_SECTIONS or r["code"] in ("All", "A-U")):
        i3map[(r["year"], "ALL" if r["code"] in ("All", "A-U") else r["code"])] = r
ck(i1map[("2014/15", "ALL")]["r1"] == 0.46, "ridind 2014 fatal rate 0.46")
ck(i3map[("2014/15", "ALL")]["r1"] == 292.0, "ridind 2014 nonfatal rate 292")
ck(i1map[("2024/25", "ALL")]["r1"] == 0.38, "ridind 2024 fatal rate 0.38")
ck(i3map[("2024/25", "ALL")]["r1"] == 211.0, "ridind 2024 nonfatal rate 211")
ck(i1map[("2024/25", "A")]["r1"] == 8.23 and i1map[("2024/25", "F")]["r1"] == 1.66, "ridind 2024 rates A/F")
ck(i1map[("2024/25", "Q")]["r1"] == 0.06 and i3map[("2024/25", "Q")]["r1"] == 266.0, "ridind 2024 Q rates")
ck(i1map[("2014/15", "A")]["r1"] == 8.84, "ridind 2014 A fatal rate")
ck(ri["2014/15"]["all_fatal_count_ridind"] == 142 and ri["2014/15"]["all_fatal_count_ridkind"] == 142, "ridind 2014 fatal count match")
ck(ri["2014/15"]["all_nonfatal_count_ridind"] == 75919 and ri["2024/25"]["all_nonfatal_count_ridind"] == 59931, "ridind nonfatal count match")
ck(ri["2024/25"]["all_fatal_count_ridind"] == 128 and ri["2024/25"]["all_fatal_count_ridkind"] == 128, "ridind 2024 fatal count match")
ck(close(ri["2014/15"]["spearman_ridind_fatal_rate_vs_nonfatal_rate"], 0.569, 0.001), "ridind spearman 2014 0.569")
ck(close(ri["2024/25"]["spearman_ridind_fatal_rate_vs_nonfatal_rate"], 0.636, 0.001), "ridind spearman 2024 0.636")
ck(close(ri["2014/15"]["spearman_ridkind_fatal_share_vs_ridind_fatal_rate"], 0.829, 0.001), "ridkind vs ridind 2014 0.829")
ck(close(ri["2024/25"]["spearman_ridkind_fatal_share_vs_ridind_fatal_rate"], 0.88, 0.001), "ridkind vs ridind 2024 0.88")
ck(len(ri["2014/15"]["rows"]) == 14 and len(ri["2024/25"]["rows"]) == 14, "ridind compare rows 14")

# ===== K. LFS =====
def lfs_val(fn, keys, pos):
    d = json.load(open(CACHE_EURO / fn, encoding="utf-8"))
    dims = [d["dimension"][k]["category"]["index"] for k in keys]
    f = 0
    for i, k in enumerate(keys):
        f = f * d["size"][i] + dims[i][pos[k]]
    v = d["value"]
    v = v.get(str(f)) if isinstance(v, dict) else (v[f] if f < len(v) else None)
    st = d.get("status", {})
    st = st.get(str(f)) if isinstance(st, dict) else None
    return v, st


lv = res["lfs_cross_source"]
ck(lv["uk_lfs_self_reported_pct"]["2007"] == 3.2 and lv["uk_lfs_self_reported_pct"]["2013"] == 3.2, "uk lfs 2007/2013 3.2")
ck(lv["uk_lfs_self_reported_pct"]["2020"] is None, "uk lfs 2020 missing")
ck(lv["uk_lfs_status"]["2020"] == "not available", "uk lfs 2020 status")
ck(lv["eu27_lfs_self_reported_pct"]["2007"] == 3.2 and lv["eu27_lfs_self_reported_pct"]["2013"] == 2.8, "eu27 lfs 2007/2013")
ck(lv["eu27_lfs_self_reported_pct"]["2020"] == 2.3, "eu27 lfs 2020 2.3")
ck(lv["eu27_2020_by_education_pct"]["ED0-2"] == 3.0 and lv["eu27_2020_by_education_pct"]["ED5-8"] == 1.5, "eu27 ed context")
ck(lv["eu27_2020_by_status_pct"]["SAL"] == 2.4 and lv["eu27_2020_by_status_pct"]["SELF"] == 1.9, "eu27 status context")
v_uk, _ = lfs_val("hsw_ac1.json", ["freq", "sex", "age", "isced11", "unit", "geo", "time"],
                  dict(freq="A", sex="T", age="Y15-64", isced11="TOTAL", unit="PC_EMP_PREEMP_M12", geo="UK", time="2013"))
ck(v_uk == 3.2, "lfs raw UK 2013 = 3.2")
v_eu, _ = lfs_val("hsw_ac1.json", ["freq", "sex", "age", "isced11", "unit", "geo", "time"],
                  dict(freq="A", sex="T", age="Y15-64", isced11="TOTAL", unit="PC_EMP_PREEMP_M12", geo="EU27_2020", time="2020"))
ck(v_eu == 2.3, "lfs raw EU27 2020 = 2.3")
ck(close(lv["uk_riddor_nonfatal_by_year"]["2014/15"]["rate_per_100k_employees"], 292.0, 0.01), "riddor 2014/15 rate")
ck(close(lv["uk_riddor_nonfatal_by_year"]["2020/21"]["rate_per_100k_employees"], 185.0, 0.01), "riddor 2020/21 rate")
ck(close(lv["uk_riddor_nonfatal_by_year"]["2024/25"]["rate_per_100k_employees"], 211.0, 0.01), "riddor 2024/25 rate")
ck(close(lv["ratio_riddor_pct_to_lfs_pct"]["uk_lfs_2013_vs_riddor_2014_15"], 0.091, 0.002), "ratio uk 2014/15")
ck(close(lv["ratio_riddor_pct_to_lfs_pct"]["eu27_lfs_2020_vs_riddor_2020_21"], 0.08, 0.002), "ratio eu 2020/21")
ck(close(lv["ratio_riddor_pct_to_lfs_pct"]["uk_lfs_2013_vs_riddor_2024_25"], 0.066, 0.002), "ratio uk 2024/25")

# ===== L. cross-cell =====
cr = res["cross_cell_min_count"]
ck(len(crosscsv) == 224, "cross csv 224 rows")
ck(int(cr["matrix_cells_total"]) == 224, "cross matrix 224")
ck(sum(int(r["fatal_workers"]) for r in crosscsv) == F_main, "cross fatal sum")
ck(sum(int(r["nonfatal_employees"]) for r in crosscsv) == N_main, "cross nonfatal sum")
ck(cr["fatal_zero_cells"] == 80 and cr["fatal_1_4_cells"] == 86 and cr["fatal_5_9_cells"] == 21 and cr["fatal_ge10_cells"] == 37, "cross fatal bins")
ck(cr["nonfatal_lt100_cells"] == 62 and cr["nonfatal_100_999_cells"] == 73 and cr["nonfatal_ge1000_cells"] == 89, "cross nonfatal bins")
ck(cr["fatal_zero_cells"] + cr["fatal_1_4_cells"] + cr["fatal_5_9_cells"] + cr["fatal_ge10_cells"] == 224, "cross fatal bins sum")
ck(cr["nonfatal_lt100_cells"] + cr["nonfatal_100_999_cells"] + cr["nonfatal_ge1000_cells"] == 224, "cross nonfatal bins sum")
ck(cr["eligible_cells"] == 21 and cr["suppressed_cells"] == 203, "cross eligible 21 suppressed 203")
elig = [r for r in crosscsv if r["eligible_share"] == "True"]
sup = [r for r in crosscsv if r["eligible_share"] != "True"]
ck(len(elig) == 21 and len(sup) == 203, "cross csv eligible flags")
ck(all(int(r["fatal_workers"]) >= 10 and int(r["nonfatal_employees"]) >= 1000 for r in elig), "eligible rule true")
ck(all(not (int(r["fatal_workers"]) >= 10 and int(r["nonfatal_employees"]) >= 1000) for r in sup), "suppressed rule false")
ck(close(cr["eligible_fatal_captured_pct"], 100 * sum(int(r["fatal_workers"]) for r in elig) / F_main, 0.05), "eligible fatal captured")
ck(close(cr["eligible_nonfatal_captured_pct"], 100 * sum(int(r["nonfatal_employees"]) for r in elig) / N_main, 0.05), "eligible nonfatal captured")
ck(len(disp_csv := dispcsv) > 0, "display merged rows")
cd = {(r["section"], r["display_group"]): r for r in dispcsv}
for s in MAIN_SECTIONS:
    sec_rows = [r for r in dispcsv if r["section"] == s]
    fsum = sum(int(r["fatal_workers"]) for r in sec_rows)
    nsum = sum(int(r["nonfatal_employees"]) for r in sec_rows)
    ck(fsum == int(by_sec[s]["fatal_workers"]), f"display {s} fatal sum")
    ck(nsum == int(by_sec[s]["nonfatal_employees"]), f"display {s} nonfatal sum")
    mer = cd.get((s, "Other mechanisms (merged below threshold)"))
    ck(mer is not None, f"display {s} merged row exists")
    if mer:
        ck(int(mer["fatal_workers"]) == cr["per_section"][MAIN_SECTIONS.index(s)]["suppressed_fatal_workers"], f"display {s} merged fatal")
ck(cr["cells_total_fatal_workers"] == 1497 and cr["cells_total_nonfatal_employees"] == 720618, "cross totals")
ck(len(cr["small_mechanisms_pooled_lt20"]) == 4, "small mechanisms 4")
ck("Exposure to fire" in cr["small_mechanisms_pooled_lt20"] and "Acts of violence" in cr["small_mechanisms_pooled_lt20"], "small mechanisms names")

# ===== M. derived CSV consistency =====
ck(all(float(r["closure_fatal"]) == 0 and float(r["closure_nonfatal"]) == 0 for r in ytcsv), "yt csv closure zero")
ck(all(str(r["year_status"]) in ("final", "revised", "provisional") for r in panel), "panel year_status values")
prow = [r for r in panel if r["year"] == "2014/15" and r["section"] == "A-U" and r["kind"] == "Falls from a height"][0]
ck(int(prow["fatal_workers"]) == I1[("2014/15", "A-U", "Falls from a height")]["v1"], "panel sample 2014 Falls fatal")
ck(int(prow["nonfatal_employees"]) == I2[("2014/15", "A-U", "Falls from a height")]["v1"], "panel sample 2014 Falls nonfatal")
yrow = [r for r in ytcsv if r["year"] == "2025/26"][0]
ck(int(yrow["fatal_workers"]) == 126 and int(yrow["nonfatal_employees"]) == 58298 and int(yrow["fatal_missing_industry_z"]) == 1, "yt 2025/26 counts")
rrow = [r for r in ratescsv if r["year"] == "2024/25" and r["section"] == "ALL"][0]
ck(close(float(rrow["fatal_rate_per_100k_workers"]), 0.38, 0.001), "rates csv 2024/25 all fatal")
ck(close(float(rrow["nonfatal_rate_per_100k_employees"]), 211.0, 0.01), "rates csv 2024/25 all nonfatal")
ck(len(disp_csv) == 21 + 14, "display rows = 21 + 14 merged")
for s in MAIN_SECTIONS:
    for r in [x for x in crosscsv if x["section"] == s]:
        fw, nf = int(r["fatal_workers"]), int(r["nonfatal_employees"])
        if fw + nf == 0:
            ck(r["fatal_share_pct"] == "", f"cross share blank {s}")
        else:
            ck(close(float(r["fatal_share_pct"]), 100 * fw / (fw + nf), 0.01), f"cross share {s}")

# ===== output =====
result = {"total_assertions": checks["total"], "failed": len(checks["failed"]), "failures": checks["failed"], "status": "PASS" if not checks["failed"] else "FAIL"}
(OUT / "verify_stage2_result.json").write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
print("assertions:", checks["total"], "failed:", len(checks["failed"]))
for fmsg in checks["failed"][:40]:
    print("FAIL:", fmsg)
sys.exit(0 if not checks["failed"] else 1)
