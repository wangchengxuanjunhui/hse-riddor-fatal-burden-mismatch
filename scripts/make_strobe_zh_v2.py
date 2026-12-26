# -*- coding: utf-8 -*-
import hashlib
from pathlib import Path

S3 = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-HSE机制致死")
src = S3 / "补充表S3_STROBE清单.md"
dst = S3 / "补充表S3_STROBE清单_v2.md"
ms = S3 / "Manuscript_zh_v2_安全与环境工程.md"
t = src.read_text(encoding="utf-8")
ms_text = ms.read_text(encoding="utf-8")
sha = hashlib.sha256(ms_text.encode("utf-8")).hexdigest()
checks = []


def rep(old, new, tag):
    global t
    assert t.count(old) == 1, (tag, t.count(old))
    t = t.replace(old, new)
    checks.append(tag)


rep("# 补充表 S3 · STROBE 报告清单（中文核对版）",
    "# 补充表 S3 · STROBE 报告清单（中文核对版，v2）", "title")
rep("- **稿件**：`论文流水线/阶段3-HSE机制致死/Manuscript_zh_v1_安全与环境工程.md`（拟投《安全与环境工程》，匿名审稿正文，作者信息与声明见单独 `作者信息页_安全与环境工程_v1.md`）。",
    f"- **稿件**：`论文流水线/阶段3-HSE机制致死/Manuscript_zh_v2_安全与环境工程.md`（42,488 字节，286 行，25,310 字符，SHA-256 {sha}，拟投《安全与环境工程》，匿名审稿正文）。作者信息见单独 `作者信息页_安全与环境工程_v1.md`，基金与利益冲突等声明已写入正文 L204–216。", "header")
rep("| 22 | 给出资金来源及资助方角色 | `作者信息页_安全与环境工程_v1.md`（基金项目：无，利益冲突：无） | 已报告 | 匿名正文按该刊二.2 要求不列作者信息，基金为无，不存在资助方角色 |",
    "| 22 | 给出资金来源及资助方角色 | 正文声明段 L204–216（基金：本文未获专项资助。利益冲突：作者声明无利益冲突。数据与代码可用性、作者贡献与人工智能使用披露同段），`作者信息页_安全与环境工程_v1.md`（基金项目：无，利益冲突：无） | 已报告 | 匿名正文按该刊二.2 要求不列作者姓名与单位，v2 已在正文补独立声明段，基金为无，不存在资助方角色 |", "item22")
rep("- 第 10 项「样本量如何确定」在此次核对对 2.2 L63 补写一句「研究纳入全部可得的年度与行业机制汇总计数，未进行先验样本量或功效计算」（不改变任何数字与结果，数字对账脚本复跑仍为 99/99 PASS）。",
    "- 第 10 项「样本量如何确定」在 2.2 L63 已写「研究纳入全部可得的年度与行业机制汇总计数，未进行先验样本量或功效计算」。v2 数字对账脚本 `audit_numbers_v2.py` 复跑 99 项 PASS。", "note10")
rep("- 数字对账：`Numbers_traceability.md` 与 `_src/round015_hse_mech/audit_numbers_v1.py` 对稿件全部关键数值逐项断言 99 项，PASS 99、FAIL 0。",
    "- 数字对账：`Numbers_traceability_v2.md` 与 `_src/round015_hse_mech/audit_numbers_v2.py` 对稿件全部关键数值逐项断言 99 项，PASS 99、FAIL 0。补充表 S1、S2、S4 由 `verify_supp_v2_hse.py` 校验 28 项 PASS。", "note numbers")
rep("- 本清单只映射稿件现有内容，未改数值、表格与结论，门 B 对抗审稿、声明段与补充表 S1/S2/S4 仍待后续轮次补齐（见 `Numbers_traceability.md` 第六节）。",
    "- 本清单只映射稿件现有内容，未改数值、表格与结论。v2 已补正文声明段与补充表 S1、S2、S4，回应门 B v1 的 P0-1 至 P0-3 与 P1/P2 各项。门 B v2 复评、单栏 Word 排版、门 A 与门 C 重做、公开仓库与作者信息页同步仍待后续轮次完成。", "note pending")

dst.write_text(t, encoding="utf-8")
print("wrote", dst, len(t.encode("utf-8")), "bytes;", len(checks), "edits")
