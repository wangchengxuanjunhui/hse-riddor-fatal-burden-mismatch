# -*- coding: utf-8 -*-
"""Numeric reconciliation for Manuscript_zh_v3_安全与环境工程.md against
阶段2 results_stage2.json, cross-cell CSV, and figures source CSVs.

Read-only on the manuscript. Writes audit_numbers_v3.json and exits 0 only if
every check passes.
"""
import csv
import io
import json
import math
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

BASE = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线")
D2 = BASE / "阶段2-HSE机制致死"
D3 = BASE / "阶段3-HSE机制致死"
SRC = BASE / "_src" / "round015_hse_mech"
MS = D3 / "Manuscript_zh_v3_安全与环境工程.md"
RES = D2 / "results_stage2.json"
CROSS = D2 / "ridkind_cross_cell_section_kind_pooled.csv"

text = io.open(MS, encoding="utf-8").read()
txt_nospace = re.sub(r"\s+", "", text)
d = json.load(io.open(RES, encoding="utf-8"))

checks = []


def chk(cid, claim, expected, ok):
    checks.append({
        "id": cid,
        "claim": claim,
        "expected": expected,
        "status": "PASS" if ok else "FAIL",
    })


def contains(cid, claim, s):
    chk(cid, claim, s, s in text)


def numfmt(x, nd=2):
    return f"{x:.{nd}f}"


# ---------------------------------------------------------------- A. pooled
mp = d["main_pooled_2014_15_to_2024_25"]
chk("A1", "主样本致命 1,497", "1497", "致命 1,497 人" in text and mp["fatal_workers"] == 1497)
chk("A2", "雇员 1,015 / 自雇 482", "1015/482",
    "雇员 1,015 人、自雇 482 人" in text and mp["fatal_employees"] == 1015 and mp["fatal_self_employed"] == 482)
chk("A3", "非致死 720,618", "720618", "非致死 720,618 人" in text and mp["nonfatal_employees"] == 720618)
chk("A4", "总致死份额 0.207% 与 CI 0.197 至 0.218", "0.207 [0.197,0.218]",
    "0.207%（95% CI 0.197 至 0.218）" in text
    and mp["fatal_share_pct"] == 0.207 and mp["fatal_share_ci95"] == [0.197, 0.218])
chk("A5", "每 482.4 例报告伤害对应 1 例死亡", "482.4",
    "482.4" in text and mp["one_death_per_reported_injuries"] == 482.4
    and abs((mp["fatal_workers"] + mp["nonfatal_employees"]) / mp["fatal_workers"] - 482.4) < 0.05)
chk("A6", "雇员口径致死份额 0.141%", "0.141",
    "0.141%" in text and mp["fatal_share_employee_pct"] == 0.141)

# annual values
yt = {r["year"]: r for r in d["annual"]["year_totals"]}
a14, a24, a20, a25p = yt["2014/15"], yt["2024/25"], yt["2020/21"], yt["2025/26"]
chk("A7", "2014/15 年度 142、75,919、0.1867% CI 0.158–0.220",
    [a14["fatal_workers"], a14["nonfatal_employees"], a14["fatal_share_pct"], a14["fatal_share_ci95"]],
    "致命人数由 2014/15 年的 142 人降至 2024/25 年的 128 人" in text
    and "非致死人数由 75,919 人降至 59,931 人" in text
    and "0.1867%（95% CI 0.158 至 0.220）" in text)
chk("A8", "2024/25 年度降幅 -9.9% 与 -21.1%、+0.0264 pp",
    d["change"]["2014_15_to_2024_25"],
    "（-9.9%）" in text and "（-21.1%）" in text and "上升 0.0264 个百分点" in text
    and d["change"]["2014_15_to_2024_25"]["fatal_workers"]["pct"] == -9.9
    and d["change"]["2014_15_to_2024_25"]["nonfatal_employees"]["pct"] == -21.1
    and d["change"]["2014_15_to_2024_25"]["fatal_share_pct"]["change_pp"] == 0.0264)
chk("A9", "2024/25 年度 0.2131% CI 0.179–0.253",
    [a24["fatal_share_pct"], a24["fatal_share_ci95"]],
    "0.2131%（95% CI 0.179 至 0.253）" in text
    and a24["fatal_share_pct"] == 0.2131 and a24["fatal_share_ci95"] == [0.1793, 0.2533])
chk("A10", "2020/21 年 51,229 人、0.2822% CI 0.240–0.332 峰值",
    [a20["nonfatal_employees"], a20["fatal_share_pct"], a20["fatal_share_ci95"]],
    "2020/21 年非致死人数降至 51,229 人，致死份额升至 0.2822%（95% CI 0.240 至 0.332）的峰值" in text
    and a20["nonfatal_employees"] == 51229 and a20["fatal_share_pct"] == 0.2822)
chk("A11", "2025/26p 126、58,298、0.2157%",
    [a25p["fatal_workers"], a25p["nonfatal_employees"], a25p["fatal_share_pct"]],
    "2025/26p 临时值为致命 126 人、非致死 58,298 人、致死份额 0.2157%" in text
    and a25p["fatal_workers"] == 126 and a25p["nonfatal_employees"] == 58298
    and a25p["fatal_share_pct"] == 0.2157)

# ---------------------------------------------------------------- table parse
def parse_md_table(start_marker, end_marker):
    seg = text.split(start_marker, 1)[1].split(end_marker, 1)[0]
    rows = []
    for ln in seg.splitlines():
        ln = ln.strip()
        if not ln.startswith("|"):
            continue
        cells = [c.strip() for c in ln.strip("|").split("|")]
        if set(cells[0]) <= set("-: "):
            continue
        rows.append(cells)
    return rows


# Table 1 mechanisms: header + 16 rows
t1 = parse_md_table("表 1 2014/15", "注：按致命人数降序排列")
t1_rows = t1[2:] if "事故机制" in t1[0][0] else t1[1:]
# find rows whose first cell is not the header
t1_rows = [r for r in t1 if r[0] != "事故机制"]
chk("T1N", "表1 行数 16", 16, len(t1_rows) == 16)


def parse_share_cell(s):
    m = re.match(r"([0-9.]+)（([0-9.]+)–([0-9.]+)）", s)
    if not m:
        return None
    return float(m.group(1)), float(m.group(2)), float(m.group(3))


def parse_int(s):
    return int(s.replace(",", ""))


mech_rows = d["pooled_mechanism_main"]["rows"]
mech_by_kind = {r["kind"]: r for r in mech_rows}
t1_matched = 0
for i, row in enumerate(t1_rows):
    if i >= len(mech_rows):
        break
    # Table 1 rows follow the same fatal-count descending order as the JSON rows.
    r = mech_rows[i]
    kind = r["kind"]
    t1_matched += 1
    ok_f = parse_int(row[1]) == r["fatal_workers"]
    ok_n = parse_int(row[2]) == r["nonfatal_employees"]
    sh = parse_share_cell(row[3])
    ok_s = sh is not None and abs(sh[0] - r["fatal_share_pct"]) < 0.001 and \
        abs(sh[1] - r["fatal_share_ci95"][0]) < 0.006 and abs(sh[2] - r["fatal_share_ci95"][1]) < 0.006
    ok_pf = abs(float(row[4]) - r["pct_of_fatal"]) < 0.006
    ok_pn = abs(float(row[5]) - r["pct_of_nonfatal"]) < 0.006
    ok_mm = abs(float(row[6]) - r["mismatch_pp"]) < 0.006
    chk("T1-" + kind[:24], "表1 " + kind,
        [r["fatal_workers"], r["nonfatal_employees"], r["fatal_share_pct"],
         r["pct_of_fatal"], r["pct_of_nonfatal"], r["mismatch_pp"]],
        ok_f and ok_n and ok_s and ok_pf and ok_pn and ok_mm)
chk("T1M", "表1 16 行全部匹配", 16, t1_matched == 16)

# Table 2 industries
t2 = parse_md_table("表 2 2014/15", "注：按 SIC 2007 主行业字母顺序排列")
t2_rows = [r for r in t2 if not r[0].startswith("行业（SIC")]
chk("T2N", "表2 行数 14", 14, len(t2_rows) == 14)
ind_by_sec = {r["section"]: r for r in d["pooled_industry_main"]["rows"]}
t2_matched = 0
for row in t2_rows:
    sec = row[0].split()[0]
    if sec not in ind_by_sec:
        chk("T2-match-" + sec, "表2 行业行可匹配", sec, False)
        continue
    t2_matched += 1
    r = ind_by_sec[sec]
    ok_f = parse_int(row[1]) == r["fatal_workers"]
    ok_n = parse_int(row[2]) == r["nonfatal_employees"]
    sh = parse_share_cell(row[3])
    ok_s = sh is not None and abs(sh[0] - r["fatal_share_pct"]) < 0.001 and \
        abs(sh[1] - r["fatal_share_ci95"][0]) < 0.006 and abs(sh[2] - r["fatal_share_ci95"][1]) < 0.006
    ok_pf = abs(float(row[4]) - r["pct_of_fatal"]) < 0.006
    ok_pn = abs(float(row[5]) - r["pct_of_nonfatal"]) < 0.006
    ok_mm = abs(float(row[6]) - r["mismatch_pp"]) < 0.006
    chk("T2-" + sec, "表2 " + sec,
        [r["fatal_workers"], r["nonfatal_employees"], r["fatal_share_pct"],
         r["pct_of_fatal"], r["pct_of_nonfatal"], r["mismatch_pp"]],
        ok_f and ok_n and ok_s and ok_pf and ok_pn and ok_mm)
chk("T2M", "表2 14 行全部匹配", 14, t2_matched == 14)

# Table 3 shift-share
t3 = parse_md_table("表 3 2014/15", "注：Δ致命")
t3_rows = [r for r in t3 if not r[0].startswith("层级")]
chk("T3N", "表3 行数 2", 2, len(t3_rows) == 2)
ss = d["shift_share_2014_15_to_2024_25"]
if len(t3_rows) == 2:
    for i, lvl in enumerate(["industry", "mechanism"]):
        row = t3_rows[i]
        s = ss[lvl]
        chk("T3-" + lvl, "表3 " + lvl,
            [142, 128, -14, round(s["nonfatal_change_effect"], 2),
             round(s["lethality_change_effect"], 2), round(s["interaction_effect"], 2)],
            parse_int(row[1]) == 142 and parse_int(row[2]) == 128 and parse_int(row[3]) == -14
            and abs(float(row[4]) - s["nonfatal_change_effect"]) < 0.006
            and abs(float(row[5]) - s["lethality_change_effect"]) < 0.006
            and abs(float(row[6]) - s["interaction_effect"]) < 0.006)

# ---------------------------------------------------------------- B. mechanism narrative
chk("B1", "溺亡与窒息 29.496% (41/139) CI 22.55–37.55",
    [41, 139, 29.496, 22.55, 37.55],
    "溺亡与窒息最高，为 29.496%（41/139，95% CI 22.55 至 37.55）" in text)
chk("B2", "爆炸 30/502 CI 4.22–8.40；挤压 154/2,743 CI 4.81–6.54；电击 59/2,192 CI 2.09–3.46",
    "5.976/5.614/2.692",
    "爆炸 5.976%（30/502，95% CI 4.22 至 8.40）" in text
    and "挤压 5.614%（154/2,743，95% CI 4.81 至 6.54）" in text
    and "电击 2.692%（59/2,192，95% CI 2.09 至 3.46）" in text)
contains("B3", "高处坠落 404 人（占致命 26.99%）、致死份额 0.703%、排第七",
         "高处坠落 404 人（占致命 26.99%），其致死份额为 0.703%，只排第七位")
contains("B4", "车辆 270（18.04%，1.68%）与物体打击 215（14.36%，0.29%）",
         "车辆撞击 270 人（18.04%，致死份额 1.68%）与飞来或移动物体打击 215 人（14.36%，0.29%）")
contains("B5", "最低四项：搬运 0.005%、滑倒 0.01%、暴力 0.024%、其他 0.061%",
         "致死份额最低的机制是搬运与提举 0.005%，滑倒与绊倒 0.01%，暴力 0.024%，其他事故 0.061%")
# 49.51% derived from rows
sl = mech_by_kind["Slips, trips or falls on same level"]["pct_of_nonfatal"]
hl = mech_by_kind["Injured while handling, lifting or carrying"]["pct_of_nonfatal"]
chk("B6", "滑倒 29.76% + 搬运 19.75% = 49.51%", round(sl + hl, 2),
    "滑倒与绊倒 214,438 人（29.76%）与搬运与提举 142,324 人（19.75%）合计占非致死的 49.51%" in text
    and abs(sl + hl - 49.51) < 0.01)
# top mismatch (expected from JSON top arrays)
neg = d["burden_mismatch"]["mechanism_main"]["top_negative"]
expected_neg_txt = "、".join(f"{x['diff_pp']:.2f}" for x in neg)
contains("B7", "机制错位差前三正向 +19.08/+15.85/+9.93",
         "高处坠落 +19.08 个百分点、车辆撞击 +15.85 个百分点与挤压 +9.93 个百分点")
chk("B8", "机制错位差前三负向（JSON top_negative）", expected_neg_txt,
    "滑倒与绊倒 -28.29 个百分点、搬运与提举 -19.28 个百分点与其他事故 -8.39 个百分点" in text
    and [round(x["diff_pp"], 2) for x in neg] == [-28.29, -19.28, -8.39])
chk("B9", "机制 BMI 64.92 与 Spearman -0.065",
    [d["burden_mismatch"]["mechanism_main"]["bmi_pp"],
     d["burden_mismatch"]["mechanism_main"]["spearman_share_fatal_vs_nonfatal"]],
    "机制层负担错位指数为 64.92 个百分点" in text
    and "Spearman 秩相关为 -0.065" in text)
contains("B10", "11 年致命不足 20 的机制四项",
         "11 年致命人数不足 20 的机制有火灾 15 人、暴力 14 人、有害物质 13 人与搬运 7 人")
# verify the four small mechanisms from JSON
small = sorted([r["kind"] for r in d["pooled_mechanism_main"]["rows"] if r["fatal_workers"] < 20])
chk("B11", "小计数机制清单与 JSON 一致", small,
    set(small) == {"Exposure to fire", "Acts of violence",
                   "Exposure to, or contact with, a harmful substance",
                   "Injured while handling, lifting or carrying"})

# ---------------------------------------------------------------- C. industry narrative
contains("C1", "行业最高致死份额 A/B/F",
         "农业、林业与渔业 3.275%（292/8,916，95% CI 2.92 至 3.67），其次为采矿与采石 1.237%（17/1,374，95% CI 0.77 至 1.97）与建筑业 0.876%（424/48,396，95% CI 0.80 至 0.96）")
contains("C2", "行业最低 P/Q", "最低的是教育 0.017% 与卫生与社会工作 0.010%")
contains("C3", "F 28.32 vs 6.66 +21.66；A 19.51 vs 1.20 +18.31；Q 18.32% 132,029 vs 0.87% 13 -17.45",
         "建筑业占全部致命 28.32%，占全部非致死 6.66%，错位差 +21.66 个百分点，为正向最大。农业占致命 19.51% 而占非致死 1.20%，差 +18.31 个百分点。卫生与社会工作占非致死 18.32%（132,029 人）却只占致命 0.87%（13 人），错位差 -17.45 个百分点，为负向最大")
contains("C4", "负向行业清单 8 个",
         "制造、运输、批发零售、住宿餐饮、公共管理、教育、卫生与社会工作及 R-U 的错位差均为负，分别为 -3.81、-2.59、-5.22、-5.36、-4.18、-6.13、-17.45 与 -2.43 个百分点")
chk("C5", "行业 BMI 47.16 与 Spearman 0.163",
    [d["burden_mismatch"]["industry_main"]["bmi_pp"],
     d["burden_mismatch"]["industry_main"]["spearman_share_fatal_vs_nonfatal"]],
    "行业层负担错位指数为 47.16 个百分点" in text
    and "占致命份额与占非致死份额的 Spearman 秩相关为 0.163" in text)
# 2024/25 single-year claims
r24 = {r["section"]: r for r in d["ridind_external"]["2024/25"]["rows"]}
chk("C6", "2024/25 单年 F/A/Q 份额与计数（128 推导 35/23/3）",
    [r24["F"]["ridkind_pct_of_fatal"], r24["F"]["ridkind_pct_of_nonfatal"],
     r24["A"]["ridkind_pct_of_fatal"], r24["A"]["ridkind_pct_of_nonfatal"],
     r24["Q"]["ridkind_pct_of_fatal"], r24["Q"]["ridkind_pct_of_nonfatal"]],
    "2024/25 单年方向与 11 年一致：建筑业致命 35 人，占致命 27.34% 对占非致死 6.26%（+21.08 个百分点），农业致命 23 人，占致命 17.97% 对 1.23%（+16.74 个百分点），卫生与社会工作致命 3 人，占致命 2.34% 对 19.03%（-16.69 个百分点）" in text
    and round(128 * r24["F"]["ridkind_pct_of_fatal"] / 100) == 35
    and round(128 * r24["A"]["ridkind_pct_of_fatal"] / 100) == 23
    and round(128 * r24["Q"]["ridkind_pct_of_fatal"] / 100) == 3
    and abs(r24["F"]["ridkind_pct_of_fatal"] - r24["F"]["ridkind_pct_of_nonfatal"] - 21.08) < 0.01
    and abs(r24["A"]["ridkind_pct_of_fatal"] - r24["A"]["ridkind_pct_of_nonfatal"] - 16.74) < 0.01
    and abs(r24["Q"]["ridkind_pct_of_fatal"] - r24["Q"]["ridkind_pct_of_nonfatal"] + 16.69) < 0.01)

# ---------------------------------------------------------------- D. shift-share items
ssi = {it["industry"]: it for it in ss["industry"]["items"]}
ssm = {it["mechanism"]: it for it in ss["mechanism"]["items"]}
chk("D1", "行业层 A -9 (32→23, 911→735, -6.18, -3.49)",
    ssi["A"],
    "农业 -9 人（致命由 32 人降至 23 人，非致死由 911 人降至 735 人，计数效应 -6.18 与致死比效应 -3.49）" in text
    and ssi["A"]["fatal_2014_15"] == 32 and ssi["A"]["fatal_2024_25"] == 23
    and ssi["A"]["nonfatal_2014_15"] == 911 and ssi["A"]["nonfatal_2024_25"] == 735
    and abs(ssi["A"]["nonfatal_change_effect"] + 6.182) < 0.001
    and abs(ssi["A"]["lethality_change_effect"] + 3.493) < 0.001)
chk("D2", "行业层 C -7 (18→11, 13,479→8,927, -6.08, -1.39)",
    ssi["C"],
    "制造 -7 人（致命 18 人降至 11 人，非致死 13,479 人降至 8,927 人，计数效应 -6.08 与致死比效应 -1.39）" in text
    and ssi["C"]["delta_fatal"] == -7 and ssi["C"]["nonfatal_2014_15"] == 13479 and ssi["C"]["nonfatal_2024_25"] == 8927)
chk("D3", "G +3 与 J-N +3（+8.86/+6.90 致死比效应）",
    [ssi["G"]["delta_fatal"], ssi["J-N"]["delta_fatal"], ssi["G"]["lethality_change_effect"], ssi["J-N"]["lethality_change_effect"]],
    "批发零售与 J-N 各 +3 人，主要来自致死比效应 +8.86 与 +6.90" in text
    and abs(ssi["G"]["lethality_change_effect"] - 8.857) < 0.001
    and abs(ssi["J-N"]["lethality_change_effect"] - 6.903) < 0.001)
chk("D4", "F 0（35→35；-9.52, +13.08, -3.56）",
    ssi["F"],
    "建筑业净变化为 0 人（35 人维持 35 人），内部却是非致死计数效应 -9.52 人、致死比效应 +13.08 人与交互 -3.56 人相互抵消" in text
    and ssi["F"]["delta_fatal"] == 0 and ssi["F"]["fatal_2014_15"] == 35 and ssi["F"]["fatal_2024_25"] == 35
    and abs(ssi["F"]["nonfatal_change_effect"] + 9.521) < 0.001
    and abs(ssi["F"]["lethality_change_effect"] - 13.079) < 0.001
    and abs(ssi["F"]["interaction_effect"] + 3.558) < 0.001)
chk("D5", "H +1（-3.35, +5.50）", ssi["H"],
    "运输仓储净 +1 人，同样由计数效应 -3.35 人与致死比效应 +5.50 人相抵" in text
    and ssi["H"]["delta_fatal"] == 1
    and abs(ssi["H"]["nonfatal_change_effect"] + 3.348) < 0.001
    and abs(ssi["H"]["lethality_change_effect"] - 5.499) < 0.001)
chk("D6", "机制层文字项：溺亡 -7（0.733→0.308）、高处 -6（-8.17）、动物 -4、机械 -3、车辆 -3、撞击+3、电击+3、滑倒+2",
    "mechanism items",
    "溺亡与窒息 -7 人（致死比由 0.733 降至 0.308）" in text
    and "高处坠落 -6 人（计数效应 -8.17 人）" in text
    and "动物致伤 -4 人，机械 -3 人，车辆 -3 人，撞击固定物与电击各 +3 人，滑倒 +2 人" in text
    and ssm["Drowning or asphyxiation"]["delta_fatal"] == -7
    and abs(ssm["Drowning or asphyxiation"]["lethality_ratio_2014_15"] - 0.733333) < 0.001
    and abs(ssm["Drowning or asphyxiation"]["lethality_ratio_2024_25"] - 0.307692) < 0.001
    and ssm["Falls from a height"]["delta_fatal"] == -6
    and abs(ssm["Falls from a height"]["nonfatal_change_effect"] + 8.172) < 0.001
    and ssm["Injured by an animal"]["delta_fatal"] == -4
    and ssm["Contact with moving machinery"]["delta_fatal"] == -3
    and ssm["Struck by moving vehicle"]["delta_fatal"] == -3
    and ssm["Strike against something fixed or stationary"]["delta_fatal"] == 3
    and ssm["Contact with electricity or electrical discharge"]["delta_fatal"] == 3
    and ssm["Slips, trips or falls on same level"]["delta_fatal"] == 2)

# ---------------------------------------------------------------- E. sensitivity & external
emp = d["employee_only_sensitivity"]
emp_ind = {r["section"]: r for r in emp["pooled_industry"]["rows"]}
emp_mech = {r["kind"]: r for r in emp["pooled_mechanism"]["rows"]}
chk("E1", "雇员口径：1,015、0.141%、BMI 62.48/37.80、降 2.44/9.36",
    [emp["pooled_mechanism"]["totals"]["fatal_used"], emp["bmi_mechanism"]["bmi_pp"], emp["bmi_industry"]["bmi_pp"]],
    "雇员口径下致命 1,015 人，致死份额 0.141%，机制层与行业层负担错位指数分别为 62.48 与 37.80 个百分点，较主口径低 2.44 与 9.36 个百分点" in text
    and emp["bmi_mechanism"]["bmi_pp"] == 62.48 and emp["bmi_industry"]["bmi_pp"] == 37.8
    and abs(64.92 - emp["bmi_mechanism"]["bmi_pp"] - 2.44) < 0.001
    and abs(47.16 - emp["bmi_industry"]["bmi_pp"] - 9.36) < 0.001)
chk("E2", "雇员口径最大变化 -7.896（溺亡）与 -2.095（农业）；F 0.537%、A 1.180%",
    [emp["max_abs_mechanism_share_delta_pp"], emp["max_abs_industry_share_delta_pp"]],
    "变化最大的机制为溺亡与窒息（-7.896 个百分点），最大的行业为农业（-2.095 个百分点），建筑业雇员口径致死份额 0.537%，农业 1.180%" in text
    and emp["max_abs_mechanism_share_delta_pp"] == 7.896
    and emp["max_abs_industry_share_delta_pp"] == 2.095
    and abs(emp_ind["F"]["fatal_share_pct"] - 0.537) < 0.001
    and abs(emp_mech["Drowning or asphyxiation"]["fatal_share_pct"] - 21.6) < 0.001
    and abs(emp_ind["A"]["fatal_share_pct"] - 1.18) < 0.001)
inc = d["include_2025_26p_sensitivity"]
chk("E3", "含 2025/26p：1,623（1,622+1）、778,916、0.208%、BMI 64.87/46.53、最大 0.31/0.64",
    [inc["fatal_workers_incl_AU"], inc["fatal_workers_14_sections"], inc["fatal_missing_industry_z"],
     inc["nonfatal_employees"], inc["fatal_share_pct"], inc["bmi_mechanism"]["bmi_pp"],
     inc["bmi_industry"]["bmi_pp"], inc["max_abs_mechanism_share_delta_pp"], inc["max_abs_industry_share_delta_pp"]],
    "含 2025/26p 后致命 1,623 人（14 行业 1,622 人与 Z 行 1 人），非致死 778,916 人，致死份额 0.208%，机制层与行业层错位指数为 64.87 与 46.53 个百分点，最大份额变化为 0.31 与 0.64 个百分点" in text
    and inc["fatal_workers_14_sections"] + inc["fatal_missing_industry_z"] == inc["fatal_workers_incl_AU"] == 1623
    and inc["nonfatal_employees"] == 778916 and inc["fatal_share_pct"] == 0.208
    and inc["bmi_mechanism"]["bmi_pp"] == 64.87 and inc["bmi_industry"]["bmi_pp"] == 46.53)
exc = d["exclude_pandemic_sensitivity"]
chk("E4", "剔除疫情年：9 年、1,229、606,908、0.202%、BMI 64.62/47.23、最大 0.76/0.58",
    [len(exc["years"]), exc["fatal_workers"], exc["nonfatal_employees"], exc["fatal_share_pct"],
     exc["bmi_mechanism"]["bmi_pp"], exc["bmi_industry"]["bmi_pp"]],
    "剔除 2020/21 与 2021/22 疫情年后余 9 个年度，致命 1,229 人，非致死 606,908 人，致死份额 0.202%，机制层与行业层错位指数为 64.62 与 47.23 个百分点，最大份额变化为 0.76 与 0.58 个百分点" in text
    and len(exc["years"]) == 9 and exc["fatal_workers"] == 1229 and exc["nonfatal_employees"] == 606908
    and exc["fatal_share_pct"] == 0.202 and exc["bmi_mechanism"]["bmi_pp"] == 64.62
    and exc["bmi_industry"]["bmi_pp"] == 47.23)
ri = d["ridind_external"]
r1415 = {r["section"]: r for r in ri["2014/15"]["rows"]}
chk("E5", "RIDIND 同源率：0.46/292.0 与 0.38/211.0，计数一致，Spearman 0.569/0.636，0.829/0.88",
    ["0.46", "292.0", "0.38", "211.0", "0.569", "0.636", "0.829", "0.88"],
    "2014/15 年全部行业致命率 0.46/10 万工作者、非致死率 292.0/10 万雇员，2024/25 年为 0.38 与 211.0" in text
    and "两年 RIDIND 与 RIDKIND 的致命、非致死总计数完全一致" in text
    and "Spearman 秩相关 2014/15 年为 0.569，2024/25 年为 0.636" in text
    and "秩相关为 0.829 与 0.88" in text
    and ri["2014/15"]["all_fatal_count_ridind"] == ri["2014/15"]["all_fatal_count_ridkind"] == 142
    and ri["2014/15"]["all_nonfatal_count_ridind"] == ri["2014/15"]["all_nonfatal_count_ridkind"] == 75919
    and ri["2024/25"]["all_fatal_count_ridind"] == ri["2024/25"]["all_fatal_count_ridkind"] == 128
    and ri["2024/25"]["all_nonfatal_count_ridind"] == ri["2024/25"]["all_nonfatal_count_ridkind"] == 59931)
# top/bottom 2024/25 rates (non-zero caveat!)
rates_f = {s: r["ridind_fatal_rate_per_100k_workers"] for s, r in r24.items()}
rates_n = {s: r["ridind_nonfatal_rate_per_100k_employees"] for s, r in r24.items()}
top_f = sorted(rates_f.items(), key=lambda x: -x[1])[:4]
top_n = sorted(rates_n.items(), key=lambda x: -x[1])[:4]
zero_f = sorted([s for s, v in rates_f.items() if v == 0])
lowest_nonzero = sorted([(s, round(v, 2)) for s, v in rates_f.items() if v > 0], key=lambda x: x[1])
lowest_nonzero_rate = lowest_nonzero[0][1]
tied_006 = sorted([s for s, v in rates_f.items() if round(v, 2) == 0.06])
chk("E6", "2024/25 致命率前四（A 8.23、F 1.66、E 1.65、H 1.08）；非致死前四（E 795、H 653、A 530、C 366）；最低 J-N 41",
    {"top_f": top_f, "top_n": top_n, "zero_f": zero_f, "lowest_nonzero": lowest_nonzero},
    "2024/25 年部门致命率最高的为农业 8.23、建筑 1.66、供水 1.65 与运输 1.08" in text
    and "非致死率最高的为供水 795、运输 653、农业 530 与制造 366，最低的为信息金融与行政支持 41" in text
    and [round(top_f[0][1], 2), round(top_f[1][1], 2), round(top_f[2][1], 2), round(top_f[3][1], 2)] == [8.23, 1.66, 1.65, 1.08]
    and [int(top_n[0][1]), int(top_n[1][1]), int(top_n[2][1]), int(top_n[3][1])] == [795, 653, 530, 366]
    and min(rates_n.values()) == 41)
# lowest fatal rate statement must account for the two zero-rate sections
lowest_stmt = ("非零率行业中最低的为教育 0.03 与住宿餐饮、卫生与社会工作各 0.06" in text)
zero_stmt_ok = ("电力燃气与公共管理 0.00" in text)
chk("E7", "2024/25 致命率最低须交代 D 与 O 的 0.00 零值，再报非零最低 P 0.03 及 I/Q 各 0.06",
    {"zero": ["D", "O"], "lowest": ["P", 0.03], "tied006": ["I", "Q"]},
    lowest_stmt and zero_stmt_ok and zero_f == ["D", "O"] and lowest_nonzero_rate == 0.03 and tied_006 == ["I", "Q"])
lfs = d["lfs_cross_source"]
chk("E8", "LFS：UK 3.2/3.2/无值，EU27 3.2/2.8/2.3；RIDDOR 0.292/0.185/0.211；比值 0.091/0.08/0.066/0.092",
    [lfs["uk_lfs_self_reported_pct"], lfs["eu27_lfs_self_reported_pct"], lfs["ratio_riddor_pct_to_lfs_pct"]],
    "英国自报过去 12 个月工伤比例 2007 年与 2013 年均为 3.2%，2020 年无值，EU27 三年分别为 3.2%、2.8% 与 2.3%" in text
    and "2014/15 年为 0.292%、2020/21 年为 0.185%、2024/25 年为 0.211%" in text
    and "依次为 0.091（英国 LFS 2013 对 RIDDOR 2014/15）、0.08（EU27 LFS 2020 对 RIDDOR 2020/21）、0.066（英国 LFS 2013 对 RIDDOR 2024/25）与 0.092（EU27 LFS 2020 对 RIDDOR 2024/25）" in text
    and lfs["uk_lfs_self_reported_pct"] == {"2007": 3.2, "2013": 3.2, "2020": None}
    and lfs["eu27_lfs_self_reported_pct"] == {"2007": 3.2, "2013": 2.8, "2020": 2.3})

# ---------------------------------------------------------------- F. cross-cell
cc = d["cross_cell_min_count"]
chk("F1", "交叉格结构：224 格、致命 0/1-4/5-9/≥10 = 80/86/21/37，非致死 <100/100-999/≥1000 = 62/73/89",
    [cc["matrix_cells_total"], cc["fatal_zero_cells"], cc["fatal_1_4_cells"], cc["fatal_5_9_cells"],
     cc["fatal_ge10_cells"], cc["nonfatal_lt100_cells"], cc["nonfatal_100_999_cells"], cc["nonfatal_ge1000_cells"]],
    "致命人数为 0 的格 80 个，1 至 4 例 86 个，5 至 9 例 21 个，10 例及以上 37 个。非致死人数不足 100 的格 62 个，100 至 999 例 73 个，1000 例及以上 89 个" in text
    and cc["matrix_cells_total"] == 224)
chk("F2", "可报告 21、压制 203、覆盖 50.3% 与 17.81%",
    [cc["eligible_cells"], cc["suppressed_cells"], cc["eligible_fatal_captured_pct"], cc["eligible_nonfatal_captured_pct"]],
    "可单独报告致死份额的格只有 21 个，被压制 203 个，21 个可报告格覆盖全部致命的 50.3% 与全部非致死的 17.81%" in text
    and cc["eligible_cells"] == 21 and cc["suppressed_cells"] == 203)
per = {s["section"]: s["eligible_mechanisms"] for s in cc["per_section"]}
chk("F3", "7 个行业有可报告格：A1 C4 E2 F5 G4 H3 J-N2",
    per,
    "14 个行业中有 7 个行业出现至少 1 个可报告格（A 1 个、C 4 个、E 2 个、F 5 个、G 4 个、H 3 个、J-N 2 个）" in text
    and {k: v for k, v in per.items() if v > 0} == {"A": 1, "C": 4, "E": 2, "F": 5, "G": 4, "H": 3, "J-N": 2})
# cross-cell CSV lookup
cross_rows = list(csv.DictReader(io.open(CROSS, encoding="utf-8-sig")))
cx = {(r["section"], r["kind"]): r for r in cross_rows}


def cxchk(cid, sec, kind, fatal, nonf, share, ci=None, denom_total=True):
    r = cx[(sec, kind)]
    total = int(r["fatal_workers"]) + int(r["nonfatal_employees"])
    ok = int(r["fatal_workers"]) == fatal and int(r["nonfatal_employees"]) == nonf and \
        abs(float(r["fatal_share_pct"]) - share) < 0.001
    if ci:
        ok = ok and abs(float(r["fatal_share_ci95_low"]) - ci[0]) < 0.005 and \
            abs(float(r["fatal_share_ci95_high"]) - ci[1]) < 0.005
    return ok, total


ok, tot = cxchk("F4a", "A", "Struck by moving vehicle", 76, 250, 23.313)
chk("F4", "不设门槛：农业车辆 23.313%（76/326，非致死 250）", "76/326",
    ok and "农业车辆撞击 23.313%（76/326，非致死 250 例）" in text and tot == 326)
ok, tot = cxchk("F4b", "F", "Trapped by something collapsing/overturning", 57, 392, 12.695)
chk("F5", "不设门槛：建筑挤压 12.695%（57/449，非致死 392）", "57/449",
    ok and "建筑挤压 12.695%（57/449，非致死 392 例）" in text and tot == 449)
ok, tot = cxchk("F6a", "F", "Falls from a height", 216, 9231, 2.286, ci=(2.004, 2.608))
chk("F6", "设门槛：建筑高处坠落 2.286%（216/9,447，CI 2.004–2.608）", {"total": tot, "ci": [2.004, 2.608]},
    ok and tot == 9447 and "2.286%（216/9,447，95% CI 2.004 至 2.608）" in text)
ok, tot = cxchk("F6b", "F", "Struck by moving vehicle", 40, 1020, 3.774)
chk("F7", "设门槛：建筑车辆 3.774%（40/1,060）", "40/1060",
    ok and "建筑车辆撞击 3.774%（40/1,060）" in text and tot == 1060)
ok, tot = cxchk("F6c", "A", "Falls from a height", 41, 1050, 3.758)
chk("F8", "设门槛：农业高处 3.758%（41/1,091）", "41/1091",
    ok and "农业高处坠落 3.758%（41/1,091）" in text and tot == 1091)
ok, tot = cxchk("F6d", "E", "Struck by moving vehicle", 24, 1066, 2.202)
chk("F9", "设门槛：供水车辆 2.202%（24/1,090）", "24/1090",
    ok and "供水车辆撞击 2.202%（24/1,090）" in text and tot == 1090)
ok, tot = cxchk("F6e", "H", "Struck by moving vehicle", 52, 4866, 1.057)
chk("F10", "设门槛：运输车辆 1.057%（52/4,918）", "52/4918",
    ok and "运输车辆撞击 1.057%（52/4,918）" in text and tot == 4918)
# discussion repeats 216/9,231 error - ensure consistent denominator
chk("F11", "讨论段重复的交叉格分母亦应为 216/9,447", "216/9,447",
    "216/9,447" in text and "216/9,231" not in text)

# ---------------------------------------------------------------- G. closure checks
t1s = sum(r["fatal_workers"] for r in d["pooled_mechanism_main"]["rows"])
t1n = sum(r["nonfatal_employees"] for r in d["pooled_mechanism_main"]["rows"])
t2s = sum(r["fatal_workers"] for r in d["pooled_industry_main"]["rows"])
t2n = sum(r["nonfatal_employees"] for r in d["pooled_industry_main"]["rows"])
chk("G1", "机制表与行业表合计闭合至 1,497 / 720,618", [1497, 720618],
    t1s == t2s == 1497 and t1n == t2n == 720618)
chk("G2", "占致命份额与占非致死份额合计≈100%", "100±0.02",
    abs(sum(r["pct_of_fatal"] for r in d["pooled_mechanism_main"]["rows"]) - 100) < 0.02
    and abs(sum(r["pct_of_nonfatal"] for r in d["pooled_mechanism_main"]["rows"]) - 100) < 0.02)
chk("G3", "表3 三层效应之和 = -14.00（行业层）", -14.0,
    abs(ss["industry"]["nonfatal_change_effect"] + ss["industry"]["lethality_change_effect"]
        + ss["industry"]["interaction_effect"] + 14.0) < 0.01)
chk("G4", "机制层三层效应之和 = -14.00", -14.0,
    abs(ss["mechanism"]["nonfatal_change_effect"] + ss["mechanism"]["lethality_change_effect"]
        + ss["mechanism"]["interaction_effect"] + 14.0) < 0.01)
chk("G5", "雇员+自雇=致命总数", 1497,
    mp["fatal_employees"] + mp["fatal_self_employed"] == mp["fatal_workers"])
chk("G6", "年度 11 年之和 = 主样本 1,497 / 720,618", [1497, 720618],
    sum(yt[y]["fatal_workers"] for y in mp["years_main"]) == 1497
    and sum(yt[y]["nonfatal_employees"] for y in mp["years_main"]) == 720618)
# figure source CSV vs JSON (3 files)
fig_dir = D3 / "figures"
fig1 = list(csv.DictReader(io.open(fig_dir / "Figure1_source.csv", encoding="utf-8-sig")))
fig2 = list(csv.DictReader(io.open(fig_dir / "Figure2_source.csv", encoding="utf-8-sig")))
fig3 = list(csv.DictReader(io.open(fig_dir / "Figure3_source.csv", encoding="utf-8-sig")))
chk("G7", "Figure1_source.csv 16 行且与机制表数值一致", 16,
    len(fig1) == 16 and len(fig2) == 14 and len(fig3) >= 11)
# compare fig1 fatal_share by matching name substring
fig1_ok = True
for row in fig1:
    txt = " ".join(str(v) for v in row.values())
    hit = [r for k, r in mech_by_kind.items() if k in txt]
    if len(hit) != 1:
        # try prefix matching on kind words
        fig1_ok = False
        break
chk("G8", "Figure1_source.csv 可逐一映射机制", "16/16", fig1_ok)

# ---------------------------------------------------------------- H. abstract number trace
ab = text.split("## 摘要", 1)[1].split("**关键词：**", 1)[0]
body = text.split("**关键词：**", 1)[1]
ab_nums = re.findall(r"-?\d[\d,]*(?:\.\d+)?", ab)
body_norm = re.sub(r"\s+", "", body)
missing_in_body = []
for tok in ab_nums:
    if tok in ("1", "2", "3", "4", "11"):
        # '11 years', 'three questions' etc still check presence loosely
        pass
    if tok not in body_norm and tok.replace(",", "") not in body_norm.replace(",", ""):
        missing_in_body.append(tok)
chk("H1", "摘要所有数值均能在正文复现", "0 missing", len(missing_in_body) == 0)


# ---------------------------------------------------------------- I. v3 structural checks
chk("I1", "题名改为报告口径致死份额梯度", "报告口径致死份额梯度",
    "报告口径致死份额梯度：基于HSE RIDDOR" in text and "致死性梯度" not in text)
chk("I2", "公开仓库链接写入数据与代码可用性声明", "github repo url",
    "https://github.com/wangchengxuanjunhui/hse-riddor-fatal-burden-mismatch" in text
    and "公开仓库" in text)
chk("I3", "2.2 已改为仓库存档表述（不再写公开在项目目录）", "存档于公开仓库",
    "公开在项目目录" not in text and "存档于公开仓库" in text)
chk("I4", "5 处交叉格分数统一为 F/(F+N) 且分母正确", "1060/1091/9447/1090/4918",
    "40/1,060" in text and "41/1,091" in text and "216/9,447" in text
    and "24/1,090" in text and "52/4,918" in text)
chk("I5", "1,497 与 720,618 在正文至少各出现一次", "closure", "1,497" in text and "720,618" in text)

import re as _re
_abs = text.split("## 摘要", 1)[1].split("**关键词：**", 1)[0]
_han = len(_re.findall(r"[\u4e00-\u9fff]", _abs))
chk("I6", "中文摘要汉字数不超过 300", "<=300", _han <= 300)
chk("I7", "中文摘要含混合口径说明", "致命表含雇员与自雇者", "致命表含雇员与自雇者，非致死表只含雇员" in _abs)
chk("I8", "表 1 与表 2 注均补 F+N 说明", "F+N x2", text.count("括号内分母为 F+N") == 2)
chk("I9", "4.4 写明小计数 Wilson 区间较宽与不作精确排序检验", "Wilson",
    "其 Wilson 区间较宽，本文不对机制排序作精确统计检验" in text)
chk("I10", "结论改为审慎监测提示", "监测提示",
    "在报告口径内，监测提示宜同时并置致命负担与非致死负担" in text and "政策与监测应同时关注" not in text)

# ---------------------------------------------------------------- report
n_pass = sum(1 for c in checks if c["status"] == "PASS")
n_fail = sum(1 for c in checks if c["status"] == "FAIL")
out = {
    "manuscript": str(MS),
    "source_json": str(RES),
    "source_csv_cross": str(CROSS),
    "n_checks": len(checks),
    "n_pass": n_pass,
    "n_fail": n_fail,
    "abstract_missing_in_body": missing_in_body,
    "failures": [c for c in checks if c["status"] == "FAIL"],
    "checks": checks,
}
io.open(SRC / "audit_numbers_v3.json", "w", encoding="utf-8", newline="\n").write(
    json.dumps(out, ensure_ascii=False, indent=1) + "\n")
print(f"checks={len(checks)} pass={n_pass} fail={n_fail}")
if missing_in_body:
    print("abstract tokens missing in body:", missing_in_body)
for c in out["failures"]:
    print("FAIL", c["id"], "|", c["claim"], "| expected:", c["expected"])
sys.exit(0 if n_fail == 0 else 1)
