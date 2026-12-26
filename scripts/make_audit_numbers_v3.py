# -*- coding: utf-8 -*-
"""Create audit_numbers_v3.py from audit_numbers_v2.py: retarget the manuscript path and
output json, and add v3-specific structural checks."""
import io
from pathlib import Path

SRC = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round015_hse_mech")
v2 = (SRC / "audit_numbers_v2.py").read_text(encoding="utf-8")
v3 = v2.replace("Manuscript_zh_v2_安全与环境工程.md", "Manuscript_zh_v3_安全与环境工程.md")
v3 = v3.replace("audit_numbers_v2.json", "audit_numbers_v3.json")
v3 = v3.replace("Manuscript_zh_v2_安全与环境工程.md against", "Manuscript_zh_v3_安全与环境工程.md against")

extra = '''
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
_han = len(_re.findall(r"[\\u4e00-\\u9fff]", _abs))
chk("I6", "中文摘要汉字数不超过 300", "<=300", _han <= 300)
chk("I7", "中文摘要含混合口径说明", "致命表含雇员与自雇者", "致命表含雇员与自雇者，非致死表只含雇员" in _abs)
chk("I8", "表 1 与表 2 注均补 F+N 说明", "F+N x2", text.count("括号内分母为 F+N") == 2)
chk("I9", "4.4 写明小计数 Wilson 区间较宽与不作精确排序检验", "Wilson",
    "其 Wilson 区间较宽，本文不对机制排序作精确统计检验" in text)
chk("I10", "结论改为审慎监测提示", "监测提示",
    "在报告口径内，监测提示宜同时并置致命负担与非致死负担" in text and "政策与监测应同时关注" not in text)
'''

marker = "# ---------------------------------------------------------------- report"
if marker not in v3:
    raise SystemExit("marker not found")
v3 = v3.replace(marker, extra + "\n" + marker)
(SRC / "audit_numbers_v3.py").write_text(v3, encoding="utf-8", newline="\n")
print("written", len(v3))
