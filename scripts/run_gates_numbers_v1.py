# -*- coding: utf-8 -*-
"""对稿件 v1、Numbers_traceability.md 与 补充表S3_STROBE清单.md 运行
writing_check / gate_text / writing-gate，并复跑 paper_quality_gate。"""
import subprocess
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
BASE = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
D3 = BASE / "论文流水线" / "阶段3-HSE机制致死"
SRC = BASE / "论文流水线" / "_src" / "round015_hse_mech"
PY = sys.executable
WC = str(BASE / "_ops" / "scripts" / "writing_check.py")
GT = r"C:\Users\ThinkBook\.dsh\skills\submission-gate\scripts\gate_text.py"
WG = r"C:\Users\ThinkBook\.dsh\tools\writing-gate\writing-gate.py"
PQG = str(BASE / "_ops" / "scripts" / "paper_quality_gate.py")


def run(cmd):
    p = subprocess.run(cmd, capture_output=True)
    out = (p.stdout or b"") + (p.stderr or b"")
    try:
        return p.returncode, out.decode("utf-8")
    except UnicodeDecodeError:
        return p.returncode, out.decode("gbk", errors="replace")


targets = [
    ("manuscript_v1", D3 / "Manuscript_zh_v1_安全与环境工程.md"),
    ("numbers_traceability", D3 / "Numbers_traceability.md"),
    ("strobe_s3", D3 / "补充表S3_STROBE清单.md"),
]
for tag, f in targets:
    rc, txt = run([PY, WC, str(f)])
    (SRC / f"writing_check_{tag}.txt").write_text(txt, encoding="utf-8", newline="\n")
    print(tag, "writing_check exit", rc, "|", txt.strip().replace("\n", " | "))
    rc, txt = run([PY, GT, str(f)])
    (SRC / f"gate_text_{tag}.txt").write_text(txt, encoding="utf-8", newline="\n")
    print(tag, "gate_text exit", rc, "|", txt.strip().splitlines()[-1] if txt.strip() else "")
    rc, txt = run([PY, WG, str(f)])
    (SRC / f"_writing_gate_{tag}.txt").write_text(txt, encoding="utf-8", newline="\n")
    lines = [ln for ln in txt.splitlines() if any(k in ln for k in ["AI 率", "防御性", "判定", "PASS", "FAIL"])]
    print(tag, "writing-gate exit", rc, "|", " || ".join(lines[-4:]))
    if len(lines) < 4:
        print(txt.strip()[-1200:])

rc, txt = run([PY, PQG, str(D3)])
(SRC / "_paper_quality_gate_numbers_v1.txt").write_text(txt, encoding="utf-8", newline="\n")
print("--- paper_quality_gate ---")
print(txt.strip())
