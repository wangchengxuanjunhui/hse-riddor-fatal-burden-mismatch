# -*- coding: utf-8 -*-
"""round-015 候选 1（HSE RIDKIND 行业 × 机制 致命与非致死负担错位）
阶段 3 中文投稿稿（《安全与环境工程》）Figure 1-3 绘制脚本。

数据来源：论文流水线/阶段2-HSE机制致死/results_stage2.json（只读，不重算）
输出目录：论文流水线/阶段3-HSE机制致死/figures/
  Figure1.png / Figure1.tif / Figure1_source.csv
  Figure2.png / Figure2.tif / Figure2_source.csv
  Figure3.png / Figure3.tif / Figure3_source.csv
  figure_sources.json / figure_captions.md / verify_figures.json
"""
import csv
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

sys.stdout.reconfigure(encoding="utf-8")

BASE = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线")
S2 = BASE / "阶段2-HSE机制致死"
S3 = BASE / "阶段3-HSE机制致死"
OUT = S3 / "figures"
OUT.mkdir(exist_ok=True)
RES = S2 / "results_stage2.json"

with open(RES, encoding="utf-8") as fh:
    R = json.load(fh)

MAIN_YEARS = R["meta"]["years_main"]
assert len(MAIN_YEARS) == 11, MAIN_YEARS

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
SECT_CN = {
    "A": "农林渔", "B": "采矿与采石", "C": "制造", "D": "电力燃气",
    "E": "供水排水与废弃物", "F": "建筑", "G": "批发零售", "H": "运输仓储",
    "I": "住宿餐饮", "J-N": "信息金融专业与行政支持", "O": "公共管理",
    "P": "教育", "Q": "卫生与社会工作", "R-U": "艺术娱乐与其他服务",
}

BLUE = "#2166ac"
ORANGE = "#d95f02"
GREY = "#666666"
LIGHTBLUE = "#9ecae1"

plt.rcParams.update({
    "font.family": "SimSun",
    "axes.unicode_minus": False,
    "font.size": 7.2,
    "axes.titlesize": 7.8,
    "axes.labelsize": 7.2,
    "xtick.labelsize": 6.8,
    "ytick.labelsize": 6.8,
    "legend.fontsize": 6.4,
    "figure.dpi": 150,
    "axes.linewidth": 0.6,
    "xtick.major.width": 0.6,
    "ytick.major.width": 0.6,
    "xtick.major.size": 2.5,
    "ytick.major.size": 2.5,
    "mathtext.default": "regular",
})


def save(fig, stem):
    p_png = OUT / (stem + ".png")
    p_tif = OUT / (stem + ".tif")
    fig.savefig(p_png, dpi=600, bbox_inches="tight", facecolor="white", pad_inches=0.02)
    fig.savefig(p_tif, dpi=600, bbox_inches="tight", facecolor="white", pad_inches=0.02,
                pil_kwargs={"compression": "tiff_lzw"})
    plt.close(fig)
    return p_png, p_tif


def write_csv(name, header, rows):
    p = OUT / name
    with open(p, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)
    return p


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ------------------------------------------------------------------ 取数与断言
mech_rows = R["pooled_mechanism_main"]["rows"]
ind_rows = R["pooled_industry_main"]["rows"]
assert len(mech_rows) == 16, len(mech_rows)
assert len(ind_rows) == 14, len(ind_rows)
assert all(r["kind"] in MECH_CN for r in mech_rows), [r["kind"] for r in mech_rows]
assert all(r["section"] in SECT_CN for r in ind_rows), [r["section"] for r in ind_rows]
# 机制按致命人数降序（与稿件表 1 一致）
fatal_seq = [r["fatal_workers"] for r in mech_rows]
assert fatal_seq == sorted(fatal_seq, reverse=True), fatal_seq
assert sum(r["fatal_workers"] for r in mech_rows) == 1497
assert sum(r["nonfatal_employees"] for r in mech_rows) == 720618
assert sum(r["fatal_workers"] for r in ind_rows) == 1497
# 行业按稿：表 2 为 SIC 字母序，图 2 散点不依赖排序
assert [r["section"] for r in ind_rows] == ["F", "A", "C", "H", "J-N", "G", "E", "R-U", "O", "I", "B", "Q", "D", "P"]
# 负担错位指数
assert abs(R["burden_mismatch"]["mechanism_main"]["bmi_pp"] - 64.92) < 1e-9
assert abs(R["burden_mismatch"]["industry_main"]["bmi_pp"] - 47.16) < 1e-9
# 年度主表
annual_all = R["annual"]["year_totals"]
annual = [a for a in annual_all if a["year"] in MAIN_YEARS]
assert [a["year"] for a in annual] == MAIN_YEARS
assert sum(a["fatal_workers"] for a in annual) == 1497
assert sum(a["nonfatal_employees"] for a in annual) == 720618
assert annual[0]["fatal_workers"] == 142 and annual[-1]["fatal_workers"] == 128
assert abs(annual[0]["fatal_share_pct"] - 0.1867) < 1e-9
assert abs(annual[-1]["fatal_share_pct"] - 0.2131) < 1e-9
# shift-share
ss_ind = R["shift_share_2014_15_to_2024_25"]["industry"]
ss_mech = R["shift_share_2014_15_to_2024_25"]["mechanism"]
for blk in (ss_ind, ss_mech):
    s = blk["nonfatal_change_effect"] + blk["lethality_change_effect"] + blk["interaction_effect"]
    assert abs(s - (-14.0)) < 0.002, s  # 机制层三项四舍五入到 3 位小数合计 -13.999
    assert abs(blk["sum_components_check"] - (-14.0)) < 1e-9

# ================================================================== Figure 1
def figure1():
    n = len(mech_rows)
    y = np.arange(n)[::-1]
    labels = [f"{MECH_CN[r['kind']]}" for r in mech_rows]
    fs = [r["fatal_share_pct"] for r in mech_rows]
    lo = [r["fatal_share_ci95"][0] for r in mech_rows]
    hi = [r["fatal_share_ci95"][1] for r in mech_rows]
    mis = [r["mismatch_pp"] for r in mech_rows]

    fig, axes = plt.subplots(
        1, 2, figsize=(16.0 / 2.54, 13.0 / 2.54), sharey=True,
        gridspec_kw={"width_ratios": [1.12, 1.0], "wspace": 0.06})
    ax = axes[0]
    left = 0.0015
    ax.barh(y, fs, left=left, height=0.66, color=LIGHTBLUE, edgecolor=BLUE, linewidth=0.5)
    xerr = np.array([[max(0.0, fs[i] - lo[i]) for i in range(n)],
                     [hi[i] - fs[i] for i in range(n)]])
    ax.errorbar(fs, y, xerr=xerr, fmt="none", ecolor="black", elinewidth=0.6, capsize=1.8, capthick=0.6)
    ax.set_xscale("log")
    ax.set_xlim(left, 70)
    ax.set_xticks([0.01, 0.1, 1, 10])
    ax.set_xticklabels(["0.01", "0.1", "1", "10"])
    for i in range(n):
        ax.text(hi[i] * 1.28, y[i], f"{fs[i]:.3f}" if fs[i] < 1 else f"{fs[i]:.2f}",
                va="center", ha="left", fontsize=5.9)
    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    ax.set_ylim(-0.7, n - 0.3)
    ax.set_xlabel("报告口径致死份额 / %（对数刻度）")
    ax.set_title("(a) 报告口径致死份额及 Wilson 95% 区间", loc="left", pad=4)
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(axis="x", which="minor", length=1.5, width=0.4)

    ax = axes[1]
    colors = [ORANGE if v > 0 else BLUE for v in mis]
    ax.barh(y, mis, height=0.66, color=colors, edgecolor="none")
    ax.axvline(0, color="#333333", linewidth=0.6)
    for i in range(n):
        off = 0.8 if mis[i] >= 0 else -0.8
        ha = "left" if mis[i] >= 0 else "right"
        ax.text(mis[i] + off, y[i], f"{mis[i]:.2f}", va="center", ha=ha, fontsize=5.9)
    ax.set_xlim(-33, 33)
    ax.set_xlabel("错位差 / 百分点")
    ax.set_title("(b) 占致命份额与占非致死份额的错位差", loc="left", pad=4)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.text(0.02, 0.98,
            "BMI = 64.92 百分点\n秩相关 -0.065",
            transform=ax.transAxes, ha="left", va="top", fontsize=5.9, color=GREY)
    ax.legend(handles=[Line2D([0], [0], marker="s", color="none", markerfacecolor=ORANGE,
                              markersize=5, label="正向错位（占致命更高）"),
                       Line2D([0], [0], marker="s", color="none", markerfacecolor=BLUE,
                              markersize=5, label="负向错位（占非致死更高）")],
              loc="upper center", bbox_to_anchor=(0.5, -0.155), frameon=False,
              fontsize=5.8, ncol=2, columnspacing=0.9, handletextpad=0.4)
    fig.subplots_adjust(left=0.22, right=0.98, top=0.92, bottom=0.12)
    p_png, p_tif = save(fig, "Figure1")

    header = ["mechanism_en", "mechanism_cn", "fatal_workers", "nonfatal_employees",
              "fatal_share_pct", "ci_low_pct", "ci_high_pct", "pct_of_fatal",
              "pct_of_nonfatal", "mismatch_pp"]
    rows = [[r["kind"], MECH_CN[r["kind"]], r["fatal_workers"], r["nonfatal_employees"],
             r["fatal_share_pct"], r["fatal_share_ci95"][0], r["fatal_share_ci95"][1],
             r["pct_of_fatal"], r["pct_of_nonfatal"], r["mismatch_pp"]] for r in mech_rows]
    csv_p = write_csv("Figure1_source.csv", header, rows)
    return p_png, p_tif, csv_p


# ================================================================== Figure 2
def figure2():
    pts = {r["section"]: r for r in ind_rows}
    fig, ax = plt.subplots(figsize=(13.0 / 2.54, 12.0 / 2.54))
    lo_lim, hi_lim = 0.1, 60.0
    ax.plot([lo_lim, hi_lim], [lo_lim, hi_lim], linestyle="--", color=GREY, linewidth=0.7,
            label="相等线（占致命 = 占非致死）")
    for sec, r in pts.items():
        col = ORANGE if r["mismatch_pp"] > 0 else BLUE
        ax.scatter(r["pct_of_nonfatal"], r["pct_of_fatal"], s=24, color=col,
                   edgecolor="black", linewidth=0.35, zorder=3)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(lo_lim, hi_lim)
    ax.set_ylim(lo_lim, hi_lim)
    ticks = [0.1, 1, 10]
    ax.set_xticks(ticks)
    ax.set_xticklabels(["0.1", "1", "10"])
    ax.set_yticks(ticks)
    ax.set_yticklabels(["0.1", "1", "10"])
    ax.set_xlabel("占非致死份额 / %（对数刻度）")
    ax.set_ylabel("占致命份额 / %（对数刻度）")
    ax.set_title("14个SIC主行业占致命份额与占非致死份额的错位", loc="left", pad=4)

    # 标注偏移（单位：pt）
    offs = {
        "F": (-34, 6), "A": (6, 2), "C": (-8, 7), "H": (5, 3),
        "J-N": (-8, 0), "G": (6, -2), "E": (5, -1), "R-U": (-8, 0),
        "O": (5, 5), "I": (4, -10), "B": (4, 4), "Q": (-46, -12),
        "D": (5, -2), "P": (7, -10),
    }
    short_cn = dict(SECT_CN)
    short_cn["J-N"] = "信息金融等"
    short_cn["R-U"] = "艺术娱乐等"
    for sec, r in pts.items():
        dx, dy = offs[sec]
        ax.annotate(f"{sec} {short_cn[sec]}",
                    xy=(r["pct_of_nonfatal"], r["pct_of_fatal"]),
                    xytext=(dx, dy), textcoords="offset points",
                    fontsize=5.7, ha="left" if dx >= 0 else "right",
                    va="bottom" if dy >= 0 else "top", color="#222222")
    for sec in ("F", "A", "Q"):
        r = pts[sec]
        ax.annotate("", xy=(r["pct_of_nonfatal"], r["pct_of_fatal"]),
                    xytext=(r["pct_of_nonfatal"], r["pct_of_nonfatal"]),
                    arrowprops=dict(arrowstyle="-", linestyle=":", color=GREY, linewidth=0.5))
    ax.text(0.02, 0.98,
            "BMI = 47.16 百分点，秩相关 0.163\n点偏离相等线越远，错位越大",
            transform=ax.transAxes, ha="left", va="top", fontsize=6.0, color=GREY)
    ax.legend(loc="lower right", frameon=False, fontsize=6.0)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    p_png, p_tif = save(fig, "Figure2")

    header = ["section", "section_cn", "pct_of_fatal", "pct_of_nonfatal", "mismatch_pp"]
    rows = [[r["section"], SECT_CN[r["section"]], r["pct_of_fatal"], r["pct_of_nonfatal"],
             r["mismatch_pp"]] for r in sorted(ind_rows, key=lambda x: x["mismatch_pp"], reverse=True)]
    csv_p = write_csv("Figure2_source.csv", header, rows)
    return p_png, p_tif, csv_p


# ================================================================== Figure 3
def figure3():
    # "2014/15" -> "14/15"
    years_short = ["/".join(p[2:] if len(p) == 4 else p for p in y.split("/")) for y in MAIN_YEARS]
    x = np.arange(len(MAIN_YEARS))
    fatal = [a["fatal_workers"] for a in annual]
    nonfatal = [a["nonfatal_employees"] for a in annual]
    share = [a["fatal_share_pct"] for a in annual]
    s_lo = [a["fatal_share_ci95"][0] for a in annual]
    s_hi = [a["fatal_share_ci95"][1] for a in annual]

    fig = plt.figure(figsize=(16.0 / 2.54, 13.2 / 2.54))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.0, 0.92], hspace=0.62, wspace=0.42)
    axA = fig.add_subplot(gs[0, 0])
    axB = fig.add_subplot(gs[0, 1])
    axC = fig.add_subplot(gs[1, :])

    # (a) counts
    axA.bar(x, fatal, width=0.62, color=LIGHTBLUE, edgecolor=BLUE, linewidth=0.5, label="致命人数")
    for i, v in enumerate(fatal):
        axA.text(x[i], v + 3, str(v), ha="center", va="bottom", fontsize=5.6)
    axA.set_ylim(0, 200)
    axA.set_ylabel("致命人数 / 人")
    axA.set_xticks(x)
    axA.set_xticklabels(years_short, rotation=45, ha="right", fontsize=6.0)
    axA.set_xlabel("年度")
    axA.set_title("(a) 报告人数", loc="left", pad=4)
    axA.spines[["top", "right"]].set_visible(False)
    axA2 = axA.twinx()
    axA2.plot(x, nonfatal, color=ORANGE, marker="o", markersize=2.6, linewidth=0.9, label="非致死人数")
    axA2.set_ylim(0, 95000)
    axA2.set_ylabel("非致死人数 / 人", color=ORANGE)
    axA2.tick_params(axis="y", colors=ORANGE)
    axA2.spines[["top"]].set_visible(False)
    h1, l1 = axA.get_legend_handles_labels()
    h2, l2 = axA2.get_legend_handles_labels()
    axA.legend(h1 + h2, l1 + l2, loc="upper right", frameon=False, fontsize=5.9, ncol=1)

    # (b) fatal share
    yerr = np.array([[share[i] - s_lo[i] for i in range(len(x))],
                     [s_hi[i] - share[i] for i in range(len(x))]])
    axB.errorbar(x, share, yerr=yerr, fmt="-o", color=BLUE, ecolor="#555555",
                 markersize=2.8, linewidth=0.9, elinewidth=0.6, capsize=1.8, capthick=0.6)
    axB.set_ylim(0.12, 0.37)
    axB.set_xticks(x)
    axB.set_xticklabels(years_short, rotation=45, ha="right", fontsize=6.0)
    axB.set_xlabel("年度")
    axB.set_ylabel("报告口径致死份额 / %")
    axB.set_title("(b) 报告口径致死份额及 Wilson 95% 区间", loc="left", pad=4)
    axB.spines[["top", "right"]].set_visible(False)
    axB.annotate(f"{share[0]:.4f}", xy=(0, share[0]), xytext=(4, -11),
                 textcoords="offset points", fontsize=5.8, color="#222222")
    axB.annotate(f"{share[-1]:.4f}", xy=(10, share[-1]), xytext=(-4, 8),
                 textcoords="offset points", fontsize=5.8, ha="right", color="#222222")
    peak = int(np.argmax(share))
    axB.annotate(f"{share[peak]:.4f}", xy=(peak, share[peak]), xytext=(0, 6),
                 textcoords="offset points", fontsize=5.8, ha="center", color="#222222")

    # (c) shift-share decomposition
    cats = ["非致死计数效应", "致死比效应", "交互效应"]
    ind_vals = [ss_ind["nonfatal_change_effect"], ss_ind["lethality_change_effect"],
                ss_ind["interaction_effect"]]
    mech_vals = [ss_mech["nonfatal_change_effect"], ss_mech["lethality_change_effect"],
                 ss_mech["interaction_effect"]]
    xc = np.arange(len(cats))
    w = 0.34
    b1 = axC.bar(xc - w / 2, ind_vals, w, color=BLUE, label="行业层（14个主行业）")
    b2 = axC.bar(xc + w / 2, mech_vals, w, color=ORANGE, label="机制层（16类机制）")
    axC.axhline(0, color="#333333", linewidth=0.6)
    for bars in (b1, b2):
        for rect in bars:
            v = rect.get_height()
            va = "bottom" if v >= 0 else "top"
            off = 1.2 if v >= 0 else -1.2
            axC.text(rect.get_x() + rect.get_width() / 2, v + off, f"{v:.2f}",
                     ha="center", va=va, fontsize=6.0)
    axC.set_xticks(xc)
    axC.set_xticklabels(cats)
    axC.set_ylim(-42, 42)
    axC.set_ylabel("对致命变化的贡献 / 人")
    axC.set_title("(c) 2014/15至2024/25年致命变化的shift-share分解", loc="left", pad=4)
    axC.spines[["top", "right"]].set_visible(False)
    axC.legend(loc="upper right", frameon=False, fontsize=6.0, ncol=2)
    axC.text(0.99, 0.04, "合计 ΔF = -14 人（2014/15 为 142 人，2024/25 为 128 人）",
             transform=axC.transAxes, ha="right", va="bottom", fontsize=6.0, color=GREY)

    fig.subplots_adjust(left=0.09, right=0.915, top=0.93, bottom=0.12)
    p_png, p_tif = save(fig, "Figure3")

    header = ["block", "year_or_layer", "fatal_workers", "nonfatal_employees",
              "fatal_share_pct", "ci_low_pct", "ci_high_pct",
              "nonfatal_change_effect", "lethality_change_effect",
              "interaction_effect", "delta_fatal"]
    rows = []
    for a in annual:
        rows.append(["annual", a["year"], a["fatal_workers"], a["nonfatal_employees"],
                     a["fatal_share_pct"], a["fatal_share_ci95"][0], a["fatal_share_ci95"][1],
                     "", "", "", ""])
    rows.append(["shift_share_industry", "industry(14 sections)", "", "", "", "", "",
                 ss_ind["nonfatal_change_effect"], ss_ind["lethality_change_effect"],
                 ss_ind["interaction_effect"], ss_ind["total_delta_fatal"]])
    rows.append(["shift_share_mechanism", "mechanism(16 kinds)", "", "", "", "", "",
                 ss_mech["nonfatal_change_effect"], ss_mech["lethality_change_effect"],
                 ss_mech["interaction_effect"], ss_mech["total_delta_fatal"]])
    csv_p = write_csv("Figure3_source.csv", header, rows)
    return p_png, p_tif, csv_p


if __name__ == "__main__":
    r1 = figure1()
    r2 = figure2()
    r3 = figure3()

    caps = """# 图注（与 Manuscript_zh_v1_安全与环境工程.md 逐字一致）

**图1** 16类事故机制的报告口径致死份额与负担错位差。（a）致死份额（对数刻度，误差线为 Wilson 95% 区间）。（b）占致命份额与占非致死份额的错位差（百分点）。数据来源：Figure1_source.csv。

**Figure 1** Reported fatal share and burden mismatch across 16 accident mechanisms. (a) Fatal share on log scale with Wilson 95% confidence intervals. (b) Mismatch between fatal and non-fatal shares in percentage points. Source data: Figure1_source.csv.

**图2** 14个SIC主行业占致命份额与占非致死份额的错位。每个点为1个行业，虚线为相等线，点偏离虚线越远错位越大。数据来源：Figure2_source.csv。

**Figure 2** Mismatch between fatal and non-fatal shares across 14 SIC sections. Each point is one section, the dashed line is the equality line, and distance from the line indicates the magnitude of mismatch. Source data: Figure2_source.csv.

**图3** 2014/15至2024/25年致命与非致死报告数、报告口径致死份额及致命变化的shift-share分解。数据来源：Figure3_source.csv。

**Figure 3** Annual fatal and non-fatal reported counts, reported fatal share, and the shift-share decomposition of the change in fatal injuries, 2014/15–2024/25. Source data: Figure3_source.csv.
"""
    (OUT / "figure_captions.md").write_text(caps, encoding="utf-8")

    from PIL import Image
    checks = []
    meta = {"generated_from": str(RES), "results_sha256": sha256(RES),
            "figures": {}}
    for stem, csv_path in (("Figure1", r1[2]), ("Figure2", r2[2]), ("Figure3", r3[2])):
        png = OUT / (stem + ".png")
        tif = OUT / (stem + ".tif")
        assert png.exists() and tif.exists() and csv_path.exists()
        im_png = Image.open(png)
        im_tif = Image.open(tif)
        dpi_tif = im_tif.info.get("dpi")
        dpi_png = im_png.info.get("dpi")
        dpi_tif_f = [float(x) for x in dpi_tif] if dpi_tif else None
        dpi_png_f = [float(x) for x in dpi_png] if dpi_png else None
        checks.append({"file": png.name, "size": list(im_png.size), "dpi": dpi_png_f})
        checks.append({"file": tif.name, "size": list(im_tif.size), "dpi": dpi_tif_f,
                       "compression": im_tif.info.get("compression")})
        if dpi_tif_f:
            assert abs(dpi_tif_f[0] - 600) < 1 and abs(dpi_tif_f[1] - 600) < 1, (stem, dpi_tif_f)
        meta["figures"][stem] = {
            "png": {"name": png.name, "bytes": png.stat().st_size, "sha256": sha256(png),
                    "size_px": list(im_png.size), "dpi": dpi_png_f},
            "tif": {"name": tif.name, "bytes": tif.stat().st_size, "sha256": sha256(tif),
                    "size_px": list(im_tif.size), "dpi": dpi_tif_f,
                    "compression": im_tif.info.get("compression")},
            "source_csv": {"name": csv_path.name, "bytes": csv_path.stat().st_size,
                           "sha256": sha256(csv_path)},
        }

    meta["key_values"] = {
        "fatal_total": 1497, "nonfatal_total": 720618,
        "fatal_share_pct": 0.207, "bmi_mechanism_pp": 64.92, "bmi_industry_pp": 47.16,
        "mechanism_spearman": -0.065, "industry_spearman": 0.163,
        "shift_share_industry": {
            "nonfatal_change_effect": ss_ind["nonfatal_change_effect"],
            "lethality_change_effect": ss_ind["lethality_change_effect"],
            "interaction_effect": ss_ind["interaction_effect"],
            "total_delta_fatal": ss_ind["total_delta_fatal"]},
        "shift_share_mechanism": {
            "nonfatal_change_effect": ss_mech["nonfatal_change_effect"],
            "lethality_change_effect": ss_mech["lethality_change_effect"],
            "interaction_effect": ss_mech["interaction_effect"],
            "total_delta_fatal": ss_mech["total_delta_fatal"]},
        "years": MAIN_YEARS,
    }
    (OUT / "figure_sources.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    verify = {"checks": checks, "n_figures": 3, "assertions_passed": True}
    (OUT / "verify_figures.json").write_text(json.dumps(verify, ensure_ascii=False, indent=2), encoding="utf-8")
    print("OK: figures written to", OUT)
    for c in checks:
        print(c)
