# -*- coding: utf-8 -*-
"""独立校验补充表 S1、S2、S4 与阶段 2 结果的一致性。"""
import json
import re
from pathlib import Path

ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线")
S2 = ROOT / "阶段2-HSE机制致死"
S3 = ROOT / "阶段3-HSE机制致死"
OUT = S3 / "补充材料"
res = json.loads((S2 / "results_stage2.json").read_text(encoding="utf-8"))


def md_rows(text):
    rows = []
    for line in text.splitlines():
        if line.startswith("|") and not re.match(r"^\|[-:| ]+\|$", line):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            rows.append(cells)
    return rows


checks = []


def ck(name, ok, detail=""):
    checks.append({"name": name, "ok": bool(ok), "detail": str(detail)})


# ---------- S1
s1 = (OUT / "补充表S1_年度汇总_2014_15至2025_26.md").read_text(encoding="utf-8")
rows = md_rows(s1)
year_rows = [r for r in rows if re.match(r"^\d{4}/\d{2}$", r[0])]
total_rows = [r for r in rows if r[0].startswith("2014/15—2024/25")]
ck("S1 12 个年度行", len(year_rows) == 12, len(year_rows))
ck("S1 合计行 1 行", len(total_rows) == 1, len(total_rows))
ck("S1 2024/25 人数", any(r[0] == "2024/25" and r[2] == "128" and r[6] == "59,931" for r in year_rows))
ck("S1 2025/26p 人数", any(r[0] == "2025/26" and r[2] == "126" and r[6] == "58,298" for r in year_rows))
ck("S1 合计致命与非致死", total_rows and total_rows[0][2] == "1,497" and total_rows[0][6] == "720,618")
ck("S1 合计份额", total_rows and total_rows[0][7] == "0.207")

# ---------- S2
s2 = (OUT / "补充表S2_行业机制交叉格224与合并展示35.md").read_text(encoding="utf-8")
a_text, b_text = s2.split("## Part B", 1)
a_rows = md_rows(a_text)
# drop header
a_data = [r for r in a_rows if len(r) == 8 and r[0][:1] in list("ABCDEFGHIJKLMNOPQRSTUVWXYZ") and r[0].split(" ")[0] in ["A","B","C","D","E","F","G","H","I","J-N","O","P","Q","R-U"] and r[2].replace(",", "").isdigit()]
b_rows = md_rows(b_text)
b_data = [r for r in b_rows if len(r) == 7 and re.match(r"^(A|B|C|D|E|F|G|H|I|J-N|O|P|Q|R-U) ", r[0])]
ck("S2 Part A 224 行", len(a_data) == 224, len(a_data))
ck("S2 Part B 35 行", len(b_data) == 35, len(b_data))
ck("S2 致命合计", sum(int(r[2].replace(",", "")) for r in a_data) == 1497, sum(int(r[2].replace(",", "")) for r in a_data))
ck("S2 非致死合计", sum(int(r[3].replace(",", "")) for r in a_data) == 720618)
ck("S2 达门槛格 21", sum(1 for r in a_data if r[6] == "是") == 21, sum(1 for r in a_data if r[6] == "是"))
ck("S2 建筑高处坠落格", any(r[0].startswith("F ") and r[1] == "高处坠落" and r[2] == "216" and r[3] == "9,231" and r[4] == "2.286" for r in a_data))
ck("S2 建筑车辆撞击格", any(r[0].startswith("F ") and r[1] == "车辆撞击" and r[2] == "40" and r[3] == "1,020" and r[4] == "3.774" for r in a_data))

# ---------- S4
s4 = (OUT / "补充表S4_敏感性完整结果.md").read_text(encoding="utf-8")
summary_part = s4.split("## 主分析", 1)[0]
srows = md_rows(summary_part)
sdata = [r for r in srows if len(r) == 7 and r[1].replace(",", "").isdigit()]
ck("S4 四种口径汇总 4 行", len(sdata) == 4, len(sdata))
ck("S4 主分析 BMI", any(r[0].startswith("主分析") and r[5] == "64.92" and r[6] == "47.16" for r in sdata))
ck("S4 雇员口径 BMI", any(r[0].startswith("雇员口径") and r[5] == "62.48" and r[6] == "37.80" for r in sdata))
ck("S4 含 2025/26p 汇总", any(r[0].startswith("含 2025/26p") and r[1] == "1,623" and r[2] == "778,916" for r in sdata))
ck("S4 剔疫情年汇总", any(r[0].startswith("剔除") and r[1] == "1,229" and r[2] == "606,908" for r in sdata))
# count mechanism/industry row counts in S4
blocks = re.split(r"\n## ", s4)
mech_blocks = [b for b in blocks if b.strip() and "：机制层结果" in b.splitlines()[0]]
ind_blocks = [b for b in blocks if b.strip() and "：行业层结果" in b.splitlines()[0]]
ck("S4 机制层结果 4 块", len(mech_blocks) == 4, len(mech_blocks))
ck("S4 行业层结果 4 块", len(ind_blocks) == 4, len(ind_blocks))
for b in mech_blocks:
    data = [r for r in md_rows(b) if len(r) == 8 and re.match(r"^\d", r[1].replace(",", ""))]
    ck("S4 机制块 16 行", len(data) == 16, len(data))
for b in ind_blocks:
    data = [r for r in md_rows(b) if len(r) == 8 and re.match(r"^\d", r[1].replace(",", ""))]
    ck("S4 行业块 14 行", len(data) == 14, len(data))

n_fail = sum(1 for c in checks if not c["ok"])
print(f"checks={len(checks)} pass={len(checks)-n_fail} fail={n_fail}")
for c in checks:
    if not c["ok"]:
        print("FAIL", c)
(OUT.parent.parent / "_src" / "round015_hse_mech" / "verify_supp_v2_hse.json").write_text(
    json.dumps({"checks": checks, "n_checks": len(checks), "n_fail": n_fail}, ensure_ascii=False, indent=2),
    encoding="utf-8",
)
raise SystemExit(1 if n_fail else 0)
