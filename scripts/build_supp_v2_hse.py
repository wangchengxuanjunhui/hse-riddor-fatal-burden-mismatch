# -*- coding: utf-8 -*-
"""生成 round-015 候选 1 阶段 3 的补充表 S1、S2、S4（对应中文投稿稿 v2）。
只读阶段 2 结果与 CSV，不重算数据，不改阶段 2 原文件。
"""
import json
import os
import shutil
from pathlib import Path

import pandas as pd

ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线")
S2 = ROOT / "阶段2-HSE机制致死"
S3 = ROOT / "阶段3-HSE机制致死"
OUT = S3 / "补充材料"
OUT.mkdir(parents=True, exist_ok=True)

res = json.loads((S2 / "results_stage2.json").read_text(encoding="utf-8"))
year_tot = pd.read_csv(S2 / "ridkind_year_totals.csv")
cross = pd.read_csv(S2 / "ridkind_cross_cell_section_kind_pooled.csv")
merged = pd.read_csv(S2 / "ridkind_cross_cell_display_merged.csv")

MECH_CN = {
    "Falls from a height": "高处坠落",
    "Struck by moving vehicle": "车辆撞击",
    "Struck by moving, including flying/falling, object": "飞来或移动物体打击",
    "Trapped by something collapsing/overturning": "挤压或倒塌",
    "Contact with moving machinery": "运动机械接触",
    "Contact with electricity or electrical discharge": "电击",
    "Other kind of accident": "其他事故",
    "Injured by an animal": "动物致伤",
    "Drowning or asphyxiation": "溺亡与窒息",
    "Exposure to an explosion": "爆炸",
    "Strike against something fixed or stationary": "撞击固定物",
    "Slips, trips or falls on same level": "滑倒与绊倒",
    "Exposure to fire": "火灾",
    "Acts of violence": "暴力",
    "Exposure to, or contact with, a harmful substance": "有害物质",
    "Injured while handling, lifting or carrying": "搬运与提举",
}
SEC_CN = {
    "A": "农林渔",
    "B": "采矿与采石",
    "C": "制造",
    "D": "电力燃气",
    "E": "供水排水与废弃物",
    "F": "建筑",
    "G": "批发零售",
    "H": "运输仓储",
    "I": "住宿餐饮",
    "J-N": "信息金融专业与行政支持",
    "O": "公共管理",
    "P": "教育",
    "Q": "卫生与社会工作",
    "R-U": "艺术娱乐与其他服务",
}


def f2(x):
    return f"{x:.2f}"


def f3(x):
    return f"{x:.3f}"


def fatal_of(r):
    if "fatal_workers" in r and r.get("fatal_workers") is not None:
        return int(r["fatal_workers"])
    if "fatal_employees_used" in r and r.get("fatal_employees_used") is not None:
        return int(r["fatal_employees_used"])
    return int(r["fatal_employees"])


# ---------------------------------------------------------------- S1 年度汇总
lines = []
lines.append("# 补充表 S1 · 2014/15—2025/26 英国 RIDDOR 报告工伤年度汇总")
lines.append("")
lines.append("数据来源：HSE RIDKIND（2026-11-19 发布，Table 1 致命与 Table 2 非致死，2026-12-26 本地缓存）[2]。主分析锁定 2014/15—2024/25 共 11 个年度，2025/26p 为临时值，2024/25r 为修订值。")
lines.append("")
lines.append("| 年度 | 状态 | 致命（workers） | 致命（雇员） | 致命（自雇） | 行业缺失 Z | 非致死（雇员） | 报告口径致死份额/% | 95% CI | 雇员口径致死份额/% |")
lines.append("|---|---|---:|---:|---:|---:|---:|---:|---|---:|")
for _, r in year_tot.iterrows():
    status = str(r["year_status"])
    status_cn = {"final": "最终", "revised": "修订", "provisional": "临时"}.get(status, status)
    ci = f"{r['fatal_share_ci95_low']:.4f}–{r['fatal_share_ci95_high']:.4f}"
    lines.append(
        f"| {r['year']} | {status_cn} | {int(r['fatal_workers']):,} | {int(r['fatal_employees']):,} | {int(r['fatal_self_employed']):,} | {int(r['fatal_missing_industry_z'])} | {int(r['nonfatal_employees']):,} | {r['fatal_share_pct']:.4f} | {ci} | {r['fatal_share_emp_pct']:.4f} |"
    )
main = res["main_pooled_2014_15_to_2024_25"]
ci_main = f"{main['fatal_share_ci95'][0]:.3f}–{main['fatal_share_ci95'][1]:.3f}"
lines.append(
    f"| 2014/15—2024/25 合计 | 主分析 11 年 | {main['fatal_workers']:,} | {main['fatal_employees']:,} | {main['fatal_self_employed']:,} | 0 | {main['nonfatal_employees']:,} | {main['fatal_share_pct']:.3f} | {ci_main} | {main['fatal_share_employee_pct']:.3f} |"
)
lines.append("")
lines.append("注：报告口径致死份额按式(1)计算，为 F/(F+N)×100%，F 为致命 workers 口径（含雇员与自雇），N 为非致死雇员口径。95% CI 为 Wilson 区间。年度闭合差值均为 0，2025/26p 行业缺失 Z 行 1 例。表格数值取自阶段 2 `ridkind_year_totals.csv` 与 `results_stage2.json`，未重新计算。")
lines.append("")
(OUT / "补充表S1_年度汇总_2014_15至2025_26.md").write_text("\n".join(lines), encoding="utf-8")

# ---------------------------------------------------------------- S2 交叉格
lines = []
lines.append("# 补充表 S2 · 14 个行业乘 16 类机制的 224 个交叉格与合并展示表")
lines.append("")
lines.append("数据来源：HSE RIDKIND（2026-11-19 发布，Table 1 致命与 Table 2 非致死，2026-12-26 本地缓存）[2]。汇总年度为 2014/15—2024/25 共 11 个主分析年度。交叉格展示采用锁定最小计数规则：仅当 11 年汇总致命人数不少于 10 且非致死人数不少于 1000 时单独报告致死份额，其余格在所属行业内合并为 Other mechanisms (merged below threshold) 一行。")
lines.append("")
lines.append("## Part A 全部 224 个交叉格")
lines.append("")
lines.append("| 行业 | 事故机制 | 致命（workers） | 非致死（雇员） | 致死份额/% | 95% CI | 达展示门槛 | 展示分组 |")
lines.append("|---|---|---:|---:|---:|---|---|---|")
for _, r in cross.iterrows():
    sec = str(r["section"])
    kind = str(r["kind"])
    kind_cn = MECH_CN.get(kind, kind)
    ci = f"{r['fatal_share_ci95_low']:.3f}–{r['fatal_share_ci95_high']:.3f}"
    elig = "是" if bool(r["eligible_share"]) else "否"
    dg = str(r["display_group"])
    if dg != "Other mechanisms (merged below threshold)":
        dg_cn = MECH_CN.get(dg, dg)
    else:
        dg_cn = "Other mechanisms (merged below threshold)"
    lines.append(
        f"| {sec} {SEC_CN.get(sec, '')} | {kind_cn} | {int(r['fatal_workers']):,} | {int(r['nonfatal_employees']):,} | {r['fatal_share_pct']:.3f} | {ci} | {elig} | {dg_cn} |"
    )
lines.append("")
lines.append("## Part B 合并展示表")
lines.append("")
lines.append("| 行业 | 展示分组 | 行类型 | 致命（workers） | 非致死（雇员） | 致死份额/% | 95% CI |")
lines.append("|---|---|---|---:|---:|---:|---|")
for _, r in merged.iterrows():
    sec = str(r["section"])
    dg = str(r["display_group"])
    dg_cn = dg if dg == "Other mechanisms (merged below threshold)" else MECH_CN.get(dg, dg)
    rt = str(r["row_type"])
    rt_cn = "达门槛机制" if rt == "eligible_mechanism" else "压制后合并"
    ci = f"{r['fatal_share_ci95_low']:.3f}–{r['fatal_share_ci95_high']:.3f}"
    lines.append(
        f"| {sec} {SEC_CN.get(sec, '')} | {dg_cn} | {rt_cn} | {int(r['fatal_workers']):,} | {int(r['nonfatal_employees']):,} | {r['fatal_share_pct']:.3f} | {ci} |"
    )
lines.append("")
cc = res["cross_cell_min_count"]
lines.append(
    f"注：224 个交叉格中，致命人数为 0 的格 {cc['fatal_zero_cells']} 个，1 至 4 例 {cc['fatal_1_4_cells']} 个，5 至 9 例 {cc['fatal_5_9_cells']} 个，10 例及以上 {cc['fatal_ge10_cells']} 个。非致死人数不足 100 的格 {cc['nonfatal_lt100_cells']} 个，100 至 999 例 {cc['nonfatal_100_999_cells']} 个，1000 例及以上 {cc['nonfatal_ge1000_cells']} 个。达门槛可单独报告 {cc['eligible_cells']} 格，压制合并 {cc['suppressed_cells']} 格，可报告格覆盖全部致命的 {cc['eligible_fatal_captured_pct']}% 与全部非致死的 {cc['eligible_nonfatal_captured_pct']}%。"
)
lines.append("")
(OUT / "补充表S2_行业机制交叉格224与合并展示35.md").write_text("\n".join(lines), encoding="utf-8")

# ---------------------------------------------------------------- S4 敏感性完整结果
scenarios = [
    ("主分析（2014/15—2024/25）", res["pooled_mechanism_main"]["rows"], res["pooled_industry_main"]["rows"], res["burden_mismatch"]["mechanism_main"]["bmi_pp"], res["burden_mismatch"]["industry_main"]["bmi_pp"], main["fatal_workers"], main["nonfatal_employees"], main["fatal_share_pct"], main["fatal_share_ci95"]),
    ("雇员口径（致命仅雇员）", res["employee_only_sensitivity"]["pooled_mechanism"]["rows"], res["employee_only_sensitivity"]["pooled_industry"]["rows"], res["employee_only_sensitivity"]["bmi_mechanism"]["bmi_pp"], res["employee_only_sensitivity"]["bmi_industry"]["bmi_pp"], res["employee_only_sensitivity"]["pooled_mechanism"]["totals"]["fatal_used"], res["employee_only_sensitivity"]["pooled_mechanism"]["totals"]["nonfatal_employees"], res["employee_only_sensitivity"]["pooled_mechanism"]["totals"]["fatal_share_pct"], res["employee_only_sensitivity"]["pooled_mechanism"]["totals"]["fatal_share_ci95"]),
    ("含 2025/26p 的 12 年合并", res["include_2025_26p_sensitivity"]["pooled_mechanism"]["rows"], res["include_2025_26p_sensitivity"]["pooled_industry"]["rows"], res["include_2025_26p_sensitivity"]["bmi_mechanism"]["bmi_pp"], res["include_2025_26p_sensitivity"]["bmi_industry"]["bmi_pp"], res["include_2025_26p_sensitivity"]["fatal_workers_incl_AU"], res["include_2025_26p_sensitivity"]["nonfatal_employees"], res["include_2025_26p_sensitivity"]["fatal_share_pct"], res["include_2025_26p_sensitivity"]["fatal_share_ci95"]),
    ("剔除 2020/21 与 2021/22 疫情年", res["exclude_pandemic_sensitivity"]["pooled_mechanism"]["rows"], res["exclude_pandemic_sensitivity"]["pooled_industry"]["rows"], res["exclude_pandemic_sensitivity"]["bmi_mechanism"]["bmi_pp"], res["exclude_pandemic_sensitivity"]["bmi_industry"]["bmi_pp"], res["exclude_pandemic_sensitivity"]["fatal_workers"], res["exclude_pandemic_sensitivity"]["nonfatal_employees"], res["exclude_pandemic_sensitivity"]["fatal_share_pct"], res["exclude_pandemic_sensitivity"]["fatal_share_ci95"]),
]

lines = []
lines.append("# 补充表 S4 · 雇员口径、含 2025/26p 与剔除疫情年敏感性完整结果")
lines.append("")
lines.append("数据来源：HSE RIDKIND（2026-11-19 发布，Table 1 致命与 Table 2 非致死，2026-12-26 本地缓存）[2]。所有数值取自阶段 2 `results_stage2.json`，未重新计算。报告口径致死份额为 F/(F+N)×100%，95% CI 为 Wilson 区间。")
lines.append("")
lines.append("## Part A 四种口径汇总")
lines.append("")
lines.append("| 口径 | 致命人数 | 非致死人数 | 致死份额/% | 95% CI | 机制层 BMI/pp | 行业层 BMI/pp |")
lines.append("|---|---:|---:|---:|---|---:|---:|")
for name, _, _, bmi_m, bmi_i, fat, nonfat, fs, ci in scenarios:
    cis = f"{ci[0]:.3f}–{ci[1]:.3f}"
    lines.append(f"| {name} | {fat:,} | {nonfat:,} | {fs:.3f} | {cis} | {bmi_m:.2f} | {bmi_i:.2f} |")
lines.append("")
lines.append("注：雇员口径为把致命人数替换为致命伤害中的雇员人数，非致死人数不变。含 2025/26p 口径的致命人数为 14 行业 1,622 人与 Z 行业缺失行 1 人合计 1,623 人。")
lines.append("")

for name, mech_rows, ind_rows, _, _, _, _, _, _ in scenarios:
    lines.append(f"## {name}：机制层结果")
    lines.append("")
    lines.append("| 事故机制 | 致命人数 | 非致死人数 | 致死份额/% | 95% CI | 占致命/% | 占非致死/% | 错位差/pp |")
    lines.append("|---|---:|---:|---:|---|---:|---:|---:|")
    for r in mech_rows:
        ci = f"{r['fatal_share_ci95'][0]:.3f}–{r['fatal_share_ci95'][1]:.3f}"
        kind = r["kind"]
        lines.append(f"| {MECH_CN.get(kind, kind)} | {fatal_of(r):,} | {r['nonfatal_employees']:,} | {r['fatal_share_pct']:.3f} | {ci} | {r['pct_of_fatal']:.2f} | {r['pct_of_nonfatal']:.2f} | {r['mismatch_pp']:.2f} |")
    lines.append("")
    lines.append(f"## {name}：行业层结果")
    lines.append("")
    lines.append("| 行业 | 致命人数 | 非致死人数 | 致死份额/% | 95% CI | 占致命/% | 占非致死/% | 错位差/pp |")
    lines.append("|---|---:|---:|---:|---|---:|---:|---:|")
    for r in ind_rows:
        ci = f"{r['fatal_share_ci95'][0]:.3f}–{r['fatal_share_ci95'][1]:.3f}"
        sec = r["section"]
        lines.append(f"| {sec} {SEC_CN.get(sec, '')} | {fatal_of(r):,} | {r['nonfatal_employees']:,} | {r['fatal_share_pct']:.3f} | {ci} | {r['pct_of_fatal']:.2f} | {r['pct_of_nonfatal']:.2f} | {r['mismatch_pp']:.2f} |")
    lines.append("")

lines.append("## Part D 与主分析的最大份额变化")
lines.append("")
emp = res["employee_only_sensitivity"]
inc = res["include_2025_26p_sensitivity"]
exc = res["exclude_pandemic_sensitivity"]
lines.append("| 敏感性口径 | 机制层最大绝对份额变化/pp | 行业层最大绝对份额变化/pp |")
lines.append("|---|---:|---:|")
lines.append(f"| 雇员口径 | {emp['max_abs_mechanism_share_delta_pp']:.3f} | {emp['max_abs_industry_share_delta_pp']:.3f} |")
lines.append(f"| 含 2025/26p | {inc['max_abs_mechanism_share_delta_pp']:.2f} | {inc['max_abs_industry_share_delta_pp']:.2f} |")
lines.append(f"| 剔除疫情年 | {exc['max_abs_mechanism_share_delta_pp']:.2f} | {exc['max_abs_industry_share_delta_pp']:.2f} |")
lines.append("")
lines.append("注：最大绝对份额变化指各口径下 16 类机制或 14 个行业的占致命份额与主分析的绝对差最大值。雇员口径下最大变化为溺亡与窒息 -7.896 个百分点与农业 -2.095 个百分点。")
lines.append("")
(OUT / "补充表S4_敏感性完整结果.md").write_text("\n".join(lines), encoding="utf-8")

# 复制 CSV 便于核对（不修改源）
shutil.copyfile(S2 / "ridkind_year_totals.csv", OUT / "补充表S1_年度汇总数据.csv")
shutil.copyfile(S2 / "ridkind_cross_cell_section_kind_pooled.csv", OUT / "补充表S2_交叉格224.csv")
shutil.copyfile(S2 / "ridkind_cross_cell_display_merged.csv", OUT / "补充表S2_合并展示35.csv")

print("generated:")
for p in sorted(OUT.iterdir()):
    print(p.name, p.stat().st_size)
