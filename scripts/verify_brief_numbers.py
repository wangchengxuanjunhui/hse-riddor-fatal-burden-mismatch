# -*- coding: utf-8 -*-
import json, sys
sys.stdout.reconfigure(encoding="utf-8")
from pathlib import Path
J = json.loads(Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段1-HSE机制致死\stage1_hse_check.json").read_text(encoding="utf-8"))
rows = {r["section"]: r for r in J["industry_pooled_2014_15_to_2024_25"]["rows"]}
others = ["R-U","O","I","P","D"]
print("others F", sum(rows[s]["fatal_workers"] for s in others), "N", sum(rows[s]["nonfatal_employees"] for s in others),
      "pf", round(100*sum(rows[s]["fatal_workers"] for s in others)/1497,2),
      "pn", round(100*sum(rows[s]["nonfatal_employees"] for s in others)/720618,2))
for s in ["A","C","G","J-N","F","H"]:
    it = next(x for x in J["shift_share_2014_15_to_2024_25"]["industry"]["items"] if x["section"]==s)
    print(s, "F1415", it["fatal_1415"], "F2425", it["fatal_2425"], "N1415", it["nonfatal_1415"], "N2425", it["nonfatal_2425"],
          "dF", it["delta_fatal"], "r1", round(it["r_1415"],5), "r2", round(it["r_2425"],5),
          "cN", it["nonfatal_change_effect"], "cr", it["lethality_change_effect"], "ci", it["interaction_effect"])
# verify table rows
for m in J["mechanism_pooled_2014_15_to_2024_25"]["mechanisms"]:
    print("M", m["kind"], m["fatal_workers"], m["nonfatal_employees"], m["fatal_share_pct"], m["fatal_share_ci95"], m["pct_of_fatal"], m["pct_of_nonfatal"], m["mismatch_pp"])
