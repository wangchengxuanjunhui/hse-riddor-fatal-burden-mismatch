# -*- coding: utf-8 -*-
"""Create public GitHub repo for round-015 candidate 1 (HSE RIDDOR fatal/non-fatal
burden mismatch), public, with initial README saying materials are being synchronised.
Idempotent: if the repo already exists, report and exit 0.
"""
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

OWNER = "wangchengxuanjunhui"
NAME = "hse-riddor-fatal-burden-mismatch"
TOKEN = json.loads(Path(r"C:\Users\ThinkBook\.dsh\secrets\github.json").read_text(encoding="utf-8"))["token"]
API = "https://api.github.com"


def req(method, path, body=None):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    r = urllib.request.Request(API + path, data=data, method=method)
    r.add_header("Authorization", f"Bearer {TOKEN}")
    r.add_header("Accept", "application/vnd.github+json")
    r.add_header("User-Agent", "dsh-agent")
    if data is not None:
        r.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(r, timeout=60) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode("utf-8") or "{}")


# check existing
st, info = req("GET", f"/repos/{OWNER}/{NAME}")
if st == 200:
    print("EXISTS", info["html_url"], info["private"])
    sys.exit(0)

st, info = req("POST", "/user/repos", {
    "name": NAME,
    "description": "Fatal versus non-fatal reported injury burden mismatch by SIC section and accident mechanism, HSE RIDDOR RIDKIND, 2014/15-2024/25 (reproducibility archive)",
    "private": False,
    "has_issues": False,
    "has_wiki": False,
    "has_projects": False,
    "auto_init": False,
})
print("CREATE", st, info.get("html_url"), info.get("message"))
if st != 201:
    sys.exit(1)

# initial README on main branch via contents API (base64)
import base64
readme = """# hse-riddor-fatal-burden-mismatch

Fatal versus non-fatal reported injury burden mismatch across SIC 2007 sections and accident mechanisms in Great Britain, based on the HSE RIDDOR RIDKIND published tables (2014/15 to 2024/25).

- Author: Chengxuan Wang, School of Safety Engineering, China University of Mining and Technology, Xuzhou 221116, Jiangsu, China (ORCID 0009-0002-9609-2968).
- Target journal: Safety and Environmental Engineering (安全与环境工程).
- Status: repository initialised; full reproducibility materials (manuscript, supplementary tables, figures, derived data, scripts, gate records) are being synchronised.

## Planned contents

- `manuscript/` Chinese submission manuscript and STROBE checklist
- `supplementary/` Supplementary tables S1 to S4
- `figures/` Main figures 1 to 3 (PNG, 600 dpi) with source CSV
- `data/` Derived aggregate panels and analysis results computed from the public HSE RIDKIND and RIDIND tables
- `scripts/` Build, analysis, figure and audit scripts
- `docs/` Innovation assessment, target-journal alignment, adversarial review and quality-gate records

## Data sources

- HSE RIDKIND: https://www.hse.gov.uk/statistics/assets/docs/ridkind.xlsx
- HSE RIDIND: https://www.hse.gov.uk/statistics/assets/docs/ridind.xlsx
- Eurostat LFS hsw_ac1 (external comparison only): https://ec.europa.eu/eurostat/databrowser/view/hsw_ac1/default/table

Only published aggregate statistics are used. No individual-level data are included.
"""
st, res = req("PUT", f"/repos/{OWNER}/{NAME}/contents/README.md", {
    "message": "Initialise README",
    "content": base64.b64encode(readme.encode("utf-8")).decode("ascii"),
    "branch": "main",
})
print("README", st, res.get("commit", {}).get("sha", res.get("message")))
out = {
    "repo_url": f"https://github.com/{OWNER}/{NAME}",
    "private": False,
    "created": st == 201,
    "readme_commit": res.get("commit", {}).get("sha", ""),
}
p = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round015_hse_mech\create_public_repo_hse.json")
p.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(out, ensure_ascii=False))
