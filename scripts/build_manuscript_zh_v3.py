# -*- coding: utf-8 -*-
"""由 Manuscript_zh_v2_安全与环境工程.md 生成 v3，回应门 B v2 复评的九项 P1 与两项 P2。

九项合并 P1：
  1. 题名与正文“致死性梯度”改为报告口径致死份额梯度（英文题名同步至作者信息页）
  2. 数据与代码可用性写入公开仓库链接，2.2 同步改为仓库存档
  3. 4.2 LFS 比值补跨年份跨地域与门槛不可分限定
  4. 4.2 RIDIND 对照改为部门层一致性参考，不作机制层暴露差异检验
  5. shift-share 分项说明为算术分解非因果效应（2.2 与表 3 注与 4.4）
  6. 4.3 中国相关性补最可迁移一步
  7. 4.4 明确小计数机制 Wilson 区间较宽、不作精确排序检验
  8. 2.2 门槛理由补半句并注明预锁定非事后调整
  9. 结论政策与监测措辞改审慎表述
两项 P2：
 10. 表 1 与表 2 注补括号内分母为 F+N
 11. 中文摘要补混合口径短句（不超 300 汉字）

每组替换断言恰好命中一次，不修改 v2 原稿。
"""
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线")
S3 = ROOT / "阶段3-HSE机制致死"
SRC = ROOT / "_src" / "round015_hse_mech"
src = S3 / "Manuscript_zh_v2_安全与环境工程.md"
dst = S3 / "Manuscript_zh_v3_安全与环境工程.md"

orig = src.read_text(encoding="utf-8")
text = orig
changes = []


def rep(old, new, tag):
    global text
    n = text.count(old)
    if n != 1:
        raise AssertionError(f"{tag}: expected 1 occurrence, got {n}\nOLD={old[:160]!r}")
    text = text.replace(old, new)
    changes.append({"tag": tag, "old": old, "new": new})


# ---------------- 0 头部版本标记 ----------------
rep("> 中文投稿稿 v1（《安全与环境工程》匿名审稿正文版，作者信息见单独作者信息页 `作者信息页_安全与环境工程_v1.md`）",
    "> 中文投稿稿 v3（《安全与环境工程》匿名审稿正文版，作者信息见单独作者信息页）",
    "v3 header note")

# ---------------- P1-1 题名与致死性梯度措辞 ----------------
rep("# 英国报告工伤的行业与事故机制负担错位及致死性梯度：基于HSE RIDDOR 2014/15—2024/25年数据的生态描述性分析",
    "# 英国报告工伤的行业与事故机制负担错位及报告口径致死份额梯度：基于HSE RIDDOR 2014/15—2024/25年数据的生态描述性分析",
    "P1-1 title")
rep("【目的】量化英国报告工伤在行业与事故机制两端的致命与非致死负担错位及致死性梯度。",
    "【目的】量化英国报告工伤在行业与事故机制两端的致命与非致死负担错位及报告口径致死份额梯度。",
    "P1-1 abstract purpose")
rep("### 3.2 事故机制维度的致死性梯度与负担错位",
    "### 3.2 事故机制维度的报告口径致死份额梯度与负担错位",
    "P1-1 section 3.2 heading")
rep("本文机制维度的致死性梯度为事故等级差异提供了报告统计层面的描述证据，二者层次不同。",
    "本文机制维度的报告口径致死份额梯度为事故等级差异提供了报告统计层面的描述证据，二者层次不同。",
    "P1-1 discussion 4.3 wording")
rep("致命人数最多的机制未必致死性最高，非致死人数最多的行业未必是致死负担最重的行业。",
    "致命人数最多的机制未必报告口径致死份额最高，非致死人数最多的行业未必是致命负担最重的行业。",
    "P1-1 intro wording")

# ---------------- P2-2 中文摘要混合口径短句 ----------------
rep("【方法】分析HSE RIDKIND表2014/15至2024/25年14个SIC主行业与16类事故机制的汇总计数，计算报告口径致死份额",
    "【方法】分析HSE RIDKIND表2014/15至2024/25年14个SIC主行业与16类事故机制的汇总计数（致命表含雇员与自雇者，非致死表只含雇员），计算报告口径致死份额",
    "P2-2 abstract mixed denominator")

# ---------------- P1-8 门槛理由与预锁定 ----------------
rep("该门槛由阶段 2 分析计划预先锁定，用于控制小分母格与极宽 Wilson 区间，避免少量病例格主导排序。",
    "该门槛由阶段 2 分析计划预先锁定且非事后调整，用于压低小分母格的 Wilson 区间宽度并覆盖主要负担，避免少量病例格主导排序。",
    "P1-8 threshold rationale")

# ---------------- P1-2 公开仓库链接与 2.2 存档表述 ----------------
rep("分析计划在阶段 2 文件中预先锁定并公开在项目目录，未做未声明的多重检验。",
    "分析计划与数据字典在阶段 2 预先锁定并连同分析脚本存档于公开仓库（见声明），未做未声明的多重检验。",
    "P1-2 methods archive location")
rep("**数据与代码可用性：** RIDKIND 与 RIDIND 原始汇总数据为 HSE 公开数据，可从文献 [2-3] 所列网址下载。分析脚本、派生数据表与补充表保存在作者项目档案中，可应合理要求提供。",
    "**数据与代码可用性：** RIDKIND 与 RIDIND 原始汇总数据为 HSE 公开数据，可从文献 [2-3] 所列网址下载。分析脚本、派生数据表、补充表、图件与质量评估记录见公开仓库 https://github.com/wangchengxuanjunhui/hse-riddor-fatal-burden-mismatch 。",
    "P1-2 data and code availability")

# ---------------- P1-5 shift-share 算术分解说明 ----------------
rep("三项依次为非致死计数效应、致死比效应与交互效应。",
    "三项依次为非致死计数效应、致死比效应与交互效应，属算术分解，不作因果解释。",
    "P1-5 methods shift-share arithmetic")
rep("shift-share 使用致命 workers 口径 F 与非致死 employees 口径 N，r_i=F_i/N_i 属混合口径，不能解释为同一人群的致死概率。",
    "shift-share 使用致命 workers 口径 F 与非致死 employees 口径 N，r_i=F_i/N_i 属混合口径，不能解释为同一人群的致死概率。三项分项为算术分解结果，不是因果或行为效应。",
    "P1-5 table 3 note arithmetic")
rep("但无法完整校正自雇集中行业的分子分母不一致，也未按雇员口径重构分解。",
    "但无法完整校正自雇集中行业的分子分母不一致，也未按雇员口径重构分解。shift-share 三项分项为算术分解，不是因果或行为效应。",
    "P1-5 limitations arithmetic")

# ---------------- P2-1 表 1 与表 2 注补分母记法 ----------------
rep("注：按致命人数降序排列。致死份额为式(1)的报告口径致死份额，错位差为占致命份额减占非致死份额（百分点）。95% CI 为 Wilson 区间。",
    "注：按致命人数降序排列。致死份额为式(1)的报告口径致死份额，括号内分母为 F+N，如正文 41/139 中 F 为 41、N 为 98，95% CI 为 Wilson 区间。错位差为占致命份额减占非致死份额（百分点）。",
    "P2-1 table 1 note")
rep("致死份额为报告口径，95% CI 为 Wilson 区间，错位差为占致命份额减占非致死份额（百分点）。",
    "致死份额为式(1)的报告口径致死份额，括号内分母为 F+N，如正文 292/8,916 中 F 为 292、N 为 8,624，95% CI 为 Wilson 区间。错位差为占致命份额减占非致死份额（百分点）。",
    "P2-1 table 2 note")

# ---------------- P1-7 限制写明小计数 Wilson 区间 ----------------
rep("第五，机制层没有暴露工时或就业分母，高致死份额机制计数小。",
    "第五，机制层没有暴露工时或就业分母，高致死份额机制计数小，溺亡与窒息 41 例、爆炸 30 例，其 Wilson 区间较宽，本文不对机制排序作精确统计检验。",
    "P1-7 limitations small counts")

# ---------------- P1-3 LFS 限定与 P1-4 RIDIND 限定 ----------------
rep("实测雇员口径下机制层与行业层错位指数降至 62.48 与 37.80 个百分点，LFS 对照提示 RIDDOR 非致死报告率约为自报的 7% 至 9%，但错位方向与量级仍保持，建筑与农业的高致死份额方向未变。因此报告差异可能调节幅度，不足以单独解释错位方向。",
    "实测雇员口径下机制层与行业层错位指数降至 62.48 与 37.80 个百分点，LFS 对照提示 RIDDOR 非致死报告率约为自报的 7% 至 9%，但该比值跨年份与地域错配，且与报告门槛和覆盖口径不可分离，不能用来分离门槛效应与真实低报，错位方向与量级仍保持，建筑与农业的高致死份额方向未变。因此报告差异可能调节幅度，不足以单独解释错位方向。",
    "P1-3 LFS limitation")
rep("实测 RIDKIND 行业致死份额与 RIDIND 致命率的秩相关为 0.829 与 0.88，部门致命率与非致死率的秩相关为 0.569 与 0.636，与暴露构成解释一致，但 RIDIND 只有部门层没有机制维度，无法完全排除暴露差异。",
    "实测 RIDKIND 行业致死份额与 RIDIND 致命率的秩相关为 0.829 与 0.88，部门致命率与非致死率的秩相关为 0.569 与 0.636，只提供部门层一致性参考。RIDIND 只有部门层没有机制维度，且行业致死份额仍含非致死计数，因此不能检验机制层的暴露差异，只在部门层与暴露构成解释相容。",
    "P1-4 RIDIND limitation")

# ---------------- P1-6 中国相关性补最可迁移一步 ----------------
rep("这些操作对应我国事故统计与工伤保险统计在行业分类、事故类型编码与报告口径上的衔接需求[18-20]，仅作统计制度参照，不引入中国数据。",
    "这些操作对应我国事故统计与工伤保险统计在行业分类、事故类型编码与报告口径上的衔接需求[18-20]，仅作统计制度参照，不引入中国数据。其中门槛最低且最可迁移的一步，是把致命与非致死分表并置并设最小计数门槛，供我国事故统计与工伤保险数据的交叉汇总衔接参考。",
    "P1-6 China transferable step")

# ---------------- P1-9 结论政策建议审慎措辞 ----------------
rep("政策与监测应同时关注致命负担与非致死负担，高致死份额的小计数机制需多年合并观察，报告口径结论的外推应以统计制度与低报边界为前提。",
    "在报告口径内，监测提示宜同时并置致命负担与非致死负担，高致死份额的小计数机制需多年合并观察，结论外推应以统计制度与低报边界为前提。",
    "P1-9 conclusion cautious wording")

with dst.open("w", encoding="utf-8", newline="\n") as fh:
    fh.write(text)

# metrics
abs_zh = text.split("## 摘要", 1)[1].split("**关键词：**", 1)[0]
n_han = len(re.findall(r"[\u4e00-\u9fff]", abs_zh))
n_abs_nonspace = len(re.sub(r"\s", "", abs_zh))
body_all = re.sub(r"\s", "", text)
check = {
    "source": str(src),
    "source_sha256": hashlib.sha256(orig.encode("utf-8")).hexdigest(),
    "output": str(dst),
    "output_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
    "output_chars": len(text),
    "output_bytes": len(text.encode("utf-8")),
    "output_lines": len(text.splitlines()),
    "non_whitespace_chars": len(body_all),
    "n_changes": len(changes),
    "changes": changes,
    "chinese_abstract_han_chars": n_han,
    "chinese_abstract_nonspace_chars": n_abs_nonspace,
    "contains_lethality_gradient": "致死性梯度" in text,
    "repo_url_in_text": "https://github.com/wangchengxuanjunhui/hse-riddor-fatal-burden-mismatch" in text,
}
(SRC / "build_manuscript_zh_v3_check.json").write_text(
    json.dumps(check, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({k: v for k, v in check.items() if k != "changes"}, ensure_ascii=False, indent=2))
