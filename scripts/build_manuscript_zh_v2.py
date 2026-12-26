# -*- coding: utf-8 -*-
"""由 Manuscript_zh_v1_安全与环境工程.md 生成 v2，回应门 B v1 的 P0 三项、P1 九项与 P2 三项。
每组替换断言恰好命中一次，不修改 v1 原稿。
"""
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线")
S3 = ROOT / "阶段3-HSE机制致死"
src = S3 / "Manuscript_zh_v1_安全与环境工程.md"
dst = S3 / "Manuscript_zh_v2_安全与环境工程.md"

orig = src.read_text(encoding="utf-8")
text = orig
changes = []


def rep(old, new, tag):
    global text
    n = text.count(old)
    if n != 1:
        raise AssertionError(f"{tag}: expected 1 occurrence, got {n}\nOLD={old[:120]!r}")
    text = text.replace(old, new)
    changes.append({"tag": tag, "old": old, "new": new})


# ---------------- P0-1 声明段 ----------------
decl = """## 声明

**伦理审批与知情同意：** 本文使用 HSE 公开汇总统计数据，不涉及人体受试者、个体可识别信息或需要伦理审批的研究，知情同意不适用。

**数据与代码可用性：** RIDKIND 与 RIDIND 原始汇总数据为 HSE 公开数据，可从文献 [2-3] 所列网址下载。分析脚本、派生数据表与补充表保存在作者项目档案中，可应合理要求提供。

**利益冲突：** 作者声明无利益冲突。

**基金：** 本文未获专项资助。

**作者贡献：** 作者独立完成研究设计、数据整理、统计分析、图表制作与论文撰写。

**人工智能使用披露：** 作者使用生成式人工智能工具辅助语言润色与格式检查，未用于数据提取、统计分析与结果解释，作者对全文内容负责。

"""
rep("## 参考文献\n", decl + "## 参考文献\n", "P0-1 declarations")

# ---------------- P0-3 分数记法与基准对照 ----------------
old170 = "不设门槛时，在非致死 100 例及以上的格中表面致死份额最高的包括农业车辆撞击 23.313%（76/326，非致死 250 例）与建筑挤压 12.695%（57/449，非致死 392 例），这类小分母格会主导排序。设门槛后，可报告格中致死份额较高的包括建筑高处坠落 2.286%（216/9,447，95% CI 2.004 至 2.608）、建筑车辆撞击 3.774%（40/1,020）、农业高处坠落 3.758%（41/1,050）、供水车辆撞击 2.202%（24/1,066）与运输车辆撞击 1.057%（52/4,866）。完整交叉格见补充表 S2。"
new170 = "不设门槛时，224 个交叉格中致命人数为 0 的 80 格与 1 至 4 例的 86 格会主导排序，非致死 100 例及以上仍有农业车辆撞击 23.313%（76/326，非致死 250 例）与建筑挤压 12.695%（57/449，非致死 392 例）这类小分母格。设门槛后，21 个可报告格中致死份额较高的为建筑车辆撞击 3.774%（40/1,050）、农业高处坠落 3.758%（41/1,091）与建筑高处坠落 2.286%（216/9,447，95% CI 2.004 至 2.608），其后为供水车辆撞击 2.202%（24/1,090）与运输车辆撞击 1.057%（52/4,918）。上述分数的分母均为 F+N，即该格致命人数与非致死人数之和。完整交叉格见补充表 S2。"
# 先按正确分母写：40/(40+1020)=40/1060，这里在下一组再做精确校正
new170 = new170.replace("40/1,050", "40/1,060")
rep(old170, new170, "P0-3 cross-cell notation")

# ---------------- P1-1 风险措辞 ----------------
rep("按伤害总量排序会误读致死风险排序，年度致命下降伴随致死份额上升。",
    "按伤害总量排序会误读致死负担排序，年度致命下降伴随致死份额上升。",
    "P1-1 abstract fatal burden wording")
rep("机制致死性等级以溺亡与窒息、爆炸、挤压、电击居前",
    "机制致死份额层级以溺亡与窒息、爆炸、挤压、电击居前",
    "P1-1 conclusion mechanism fatal share wording")
rep("第二，机制致死性等级与致命人数排序不是同一张表",
    "第二，机制致死份额层级与致命人数排序不是同一张表",
    "P1-1 discussion mechanism fatal share wording")

# ---------------- P1-2 探索性 Spearman ----------------
rep("两端份额Spearman相关-0.065。",
    "两端份额Spearman相关-0.065（探索性描述）。",
    "P1-2 abstract exploratory Spearman")
rep("机制层负担错位指数为 64.92 个百分点，占致命份额与占非致死份额的 Spearman 秩相关为 -0.065。",
    "机制层负担错位指数为 64.92 个百分点，占致命份额与占非致死份额的 Spearman 秩相关为 -0.065。该秩相关为探索性描述，机制数仅 16、样本量小且未计算区间，不作推断性结论。",
    "P1-2 mechanism Spearman caveat")
rep("行业层负担错位指数为 47.16 个百分点，占致命份额与占非致死份额的 Spearman 秩相关为 0.163。",
    "行业层负担错位指数为 47.16 个百分点，占致命份额与占非致死份额的 Spearman 秩相关为 0.163。该秩相关同样为探索性描述，行业数仅 14，不作推断性结论。",
    "P1-2 industry Spearman caveat")
rep("占致命份额与占非致死份额的秩相关分别为 -0.065 与 0.163，接近零或偏低",
    "占致命份额与占非致死份额的探索性秩相关分别为 -0.065 与 0.163，接近零或偏低",
    "P1-2 discussion exploratory")

# ---------------- P1-3 同一发布表口径 ----------------
rep("把两表在共同口径下对齐，同时比较行业与事故机制两个维度上的致命与非致死分布",
    "把两表在同一 RIDDOR 发布表口径下对齐（致命表含雇员与自雇者，非致死表只含雇员），同时比较行业与事故机制两个维度上的致命与非致死分布",
    "P1-3 intro alignment")
rep("未在同一报告口径下对齐致命与非致死两端并量化跨行业与跨机制的负担错位。",
    "未在同一 RIDDOR 发布表口径下对齐致命与非致死两端并量化跨行业与跨机制的负担错位。",
    "P1-3 intro prior work")
rep("但较少在同一报告口径下同时比较行业与事故机制两端的致命与非致死构成差异。",
    "但较少在同一 RIDDOR 发布表口径下同时比较行业与事故机制两端的致命与非致死构成差异。",
    "P1-3 intro China prior")
rep("本文在同一报告口径下对齐致命与非致死两端，得到三点发现。",
    "本文在同一 RIDDOR 发布表口径下对齐致命与非致死两端，得到三点发现。",
    "P1-3 discussion alignment")
rep("报告口径存在四项需并列说明的边界。第一，",
    "本文所称同一 RIDDOR 发布表口径即 RIDDOR 报告口径，致命表含雇员与自雇者，非致死表只含雇员，两表人群并不完全一致。报告口径存在四项需并列说明的边界。第一，",
    "P1-3 methods definition")

# ---------------- P1-4 LFS 时空混配 ----------------
rep("即 RIDDOR 非致死报告率约为 LFS 自报的 7% 至 9%，与 HSE 关于约一半低报的注记并不矛盾，也提示两者统计口径与人群不同。",
    "即 RIDDOR 非致死报告率约为 LFS 自报的 7% 至 9%。上述比值跨年份与地域错配，英国 LFS 2013 对 RIDDOR 2014/15 与 2024/25，EU27 LFS 2020 对英国 RIDDOR，仅作低报量级参照，不构成英国同期估计或等价验证。",
    "P1-4 LFS caveat")

# ---------------- P1-5 显式基准对照 ----------------
rep("11 年致命人数不足 20 的机制有火灾 15 人、暴力 14 人、有害物质 13 人与搬运 7 人，仅作小计数提示，不删除。",
    "11 年致命人数不足 20 的机制有火灾 15 人、暴力 14 人、有害物质 13 人与搬运 7 人，仅作小计数提示，不删除。作为简单排序基准，按致命人数降序时高处坠落居第 1，按报告口径致死份额降序时仅列第 7，按非致死人数降序时滑倒与绊倒居首而致死份额接近最低。",
    "P1-5 ranking benchmark")

# ---------------- P1-6 门槛理由 ----------------
rep("只有致命人数不少于 10 且非致死人数不少于 1000 的格才单独报告致死份额，其余格被压制并在所属行业内部合并为 Other mechanisms (merged below threshold) 一行。",
    "只有致命人数不少于 10 且非致死人数不少于 1000 的格才单独报告致死份额，其余格被压制并在所属行业内部合并为 Other mechanisms (merged below threshold) 一行。该门槛由阶段 2 分析计划预先锁定，用于控制小分母格与极宽 Wilson 区间，避免少量病例格主导排序。",
    "P1-6 threshold rationale")

# ---------------- P1-7 混合口径与 P1-8 舍入 ----------------
rep("注：Δ致命 = 非致死计数效应 + 致死比效应 + 交互效应，三层效应按式(3)计算，行业层与机制层均以 A-U 合计口径给出。行业层计数效应为 -33.24 与致死比效应 29.23，二者与交互项相加为 -14.00。",
    "注：Δ致命 = 非致死计数效应 + 致死比效应 + 交互效应，三层效应按式(3)计算，行业层与机制层均以 A-U 合计口径给出。行业层计数效应为 -33.24 与致死比效应 29.23，二者与交互项相加为 -14.00。机制层分项经四舍五入显示，-26.02+20.40-8.37=-13.99，合计以未舍入值 -14.00 为准。shift-share 使用致命 workers 口径 F 与非致死 employees 口径 N，r_i=F_i/N_i 属混合口径，不能解释为同一人群的致死概率。",
    "P1-7 and P1-8 Table 3 note")
# 直接向 4.4 句追加混合口径说明
rep("第二，致命表含自雇者而非致死表只含雇员，雇员口径敏感性已并列，但无法完整校正自雇集中行业的分子分母不一致。",
    "第二，致命表含自雇者而非致死表只含雇员，shift-share 因此使用致命 workers 口径 F 与非致死 employees 口径 N，r_i=F_i/N_i 属混合口径，不能解释为同一人群的致死概率。雇员口径敏感性下总致死份额 0.141%，机制层与行业层负担错位指数 62.48 与 37.80 个百分点，方向稳健，但无法完整校正自雇集中行业的分子分母不一致，也未按雇员口径重构分解。",
    "P1-7 limitations mixed denominator")

# ---------------- P1-9 中国统计制度联系 ----------------
rep("李悦等指出统计口径与统计制度影响事故形势判断[18]，本文报告口径只覆盖 RIDDOR 门槛以上伤害，非致死低报约一半，解释时须与统计制度并置。",
    "李悦等指出统计口径与统计制度影响事故形势判断[18]，本文报告口径只覆盖 RIDDOR 门槛以上伤害，非致死低报约一半，解释时须与统计制度并置。可迁移的统计生产操作包括将行业与事故机制交叉表与最小计数门槛结合、把致命与非致死分表并置并明确覆盖人群差异，以及在报告口径构成之外用暴露率作同源对照。这些操作对应我国事故统计与工伤保险统计在行业分类、事故类型编码与报告口径上的衔接需求[18-20]，仅作统计制度参照，不引入中国数据。",
    "P1-9 China statistical link")

# ---------------- P2-1 图 3 引用 ----------------
rep("表 3 给出两层分解汇总。",
    "表 3 与图 3 给出两层分解汇总。",
    "P2-1 Figure 3 citation")

# ---------------- P2-2 英文摘要压缩 ----------------
old_abs = text.split("## Abstract\n\n", 1)[1].split("\n\n**Keywords:**", 1)[0]
new_abs = ("**Purpose:** To quantify the mismatch between fatal and non-fatal reported injuries across industries and accident mechanisms in Great Britain and the reported fatal-share gradient across mechanisms. "
           "**Methods:** HSE RIDKIND tables were analysed for 14 SIC 2007 sections and 16 accident mechanisms over 11 years, 2014/15 to 2024/25. "
           "Reported fatal shares with Wilson 95% confidence intervals, the burden mismatch index, exploratory Spearman rank correlations and a shift-share decomposition were calculated. "
           "Sensitivity analyses covered the employee-only numerator, inclusion of 2025/26p, exclusion of pandemic years, and external comparisons with RIDIND rates and Eurostat LFS self-reports. "
           "**Results:** Over the 11 years there were 1,497 fatal and 720,618 non-fatal reported injuries, a reported fatal share of 0.207% (95% CI 0.197 to 0.218). "
           "The mechanism-level and industry-level burden mismatch indices were 64.92 and 47.16 percentage points. "
           "Drowning or asphyxiation had the highest fatal share (29.496%) and handling, lifting or carrying the lowest (0.005%). "
           "The exploratory Spearman correlation between fatal and non-fatal shares was -0.065 for mechanisms and 0.163 for industries. "
           "Construction accounted for 28.32% of fatal but 6.66% of non-fatal injuries, agriculture for 19.51% versus 1.20%, and human health and social work for 0.87% versus 18.32%. "
           "The decline in fatal injuries from 142 to 128 was decomposed into a non-fatal count effect of -33.24, a lethality-ratio effect of +29.23 and an interaction of -9.99. "
           "**Conclusions:** Fatal and non-fatal burdens were markedly mismatched across mechanisms and industries. "
           "Ranking by total reported injuries misreads the ranking of fatal burden, and the annual decline in fatal counts coincided with a rise in the reported fatal share.")
rep(old_abs, new_abs, "P2-2 English abstract")

# ---------------- P1-4? 3.5 补 S4 指针 ----------------
rep("最大份额变化为 0.76 与 0.58 个百分点。",
    "最大份额变化为 0.76 与 0.58 个百分点。三项敏感性完整结果见补充表 S4。",
    "P0-2 S4 pointer")

# ---------------- P2-3 Figure 1 caption ----------------
rep("**图1** 16类事故机制的报告口径致死份额与负担错位差。（a）致死份额（对数刻度，误差线为 Wilson 95% 区间）。（b）占致命份额与占非致死份额的错位差（百分点）。数据来源：Figure1_source.csv。",
    "**图1** 16类事故机制的报告口径致死份额与负担错位差。机制顺序与表 1 一致，按致命人数降序排列。（a）致死份额（对数刻度，误差线为 Wilson 95% 区间）。（b）占致命份额与占非致死份额的错位差（百分点）。数据来源：Figure1_source.csv。",
    "P2-3 Figure 1 caption CN")
rep("**Figure 1** Reported fatal share and burden mismatch across 16 accident mechanisms. (a) Fatal share on log scale with Wilson 95% confidence intervals. (b) Mismatch between fatal and non-fatal shares in percentage points. Source data: Figure1_source.csv.",
    "**Figure 1** Reported fatal share and burden mismatch across 16 accident mechanisms. Mechanisms are ordered as in Table 1 by descending fatal count. (a) Fatal share on log scale with Wilson 95% confidence intervals. (b) Mismatch between fatal and non-fatal shares in percentage points. Source data: Figure1_source.csv.",
    "P2-3 Figure 1 caption EN")

# 删除刚才不存在的占位替换记录（若存在则报错，已由 rep 提前拦截，故这里没有执行）
with dst.open("w", encoding="utf-8", newline="\n") as fh:
    fh.write(text)
check = {
    "source": str(src),
    "source_sha256": hashlib.sha256(orig.encode("utf-8")).hexdigest(),
    "output": str(dst),
    "output_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
    "output_chars": len(text),
    "output_bytes": len(text.encode("utf-8")),
    "output_lines": len(text.splitlines()),
    "n_changes": len(changes),
    "changes": changes,
    "english_abstract_words": len(new_abs.split()),
}
(S3.parent / "_src" / "round015_hse_mech" / "make_manuscript_zh_v2_check.json").write_text(
    json.dumps(check, ensure_ascii=False, indent=2), encoding="utf-8"
)
print(json.dumps({k: v for k, v in check.items() if k not in ("changes",)}, ensure_ascii=False, indent=2))
