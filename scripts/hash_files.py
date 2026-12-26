# -*- coding: utf-8 -*-
import hashlib, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
base = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线")
files = [
 base/"阶段1-HSE机制致死"/"2026-12-26-HSE机制致死-可行性与查新简报.md",
 base/"阶段1-HSE机制致死"/"stage1_hse_check.json",
 base/"_src"/"round015_hse_mech"/"stage1_hse_check.py",
 base/"_src"/"round015_hse_mech"/"stage1_hse_check_out.txt",
]
for f in files:
    b = f.read_bytes()
    t = b.decode("utf-8")
    print(f.name, "bytes", len(b), "chars_nonws", len("".join(t.split())), "sha256", hashlib.sha256(b).hexdigest())
