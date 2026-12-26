# -*- coding: utf-8 -*-
"""把 round-015 候选 1（HSE RIDDOR 致命与非致死工伤负担错位）中文投稿稿 v3 全套素材
同步到公开仓库 https://github.com/wangchengxuanjunhui/hse-riddor-fatal-burden-mismatch
并回读验证。仓库工作树按 v3 清单重建。
"""
import base64
import hashlib
import json
import os
import shutil
import stat
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

BASE = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
PIPE = BASE / "论文流水线"
S1 = PIPE / "阶段1-HSE机制致死"
S2 = PIPE / "阶段2-HSE机制致死"
S3 = PIPE / "阶段3-HSE机制致死"
SUPP = S3 / "补充材料"
FIG = S3 / "figures"
SRC = PIPE / "_src" / "round015_hse_mech"
LOCAL = SRC / "public_repo_hse"

REPO_OWNER = "wangchengxuanjunhui"
REPO_NAME = "hse-riddor-fatal-burden-mismatch"
REPO_URL = f"https://github.com/{REPO_OWNER}/{REPO_NAME}.git"
API = f"https://api.github.com/repos/{REPO_OWNER}/{REPO_NAME}"

SECRET = Path(r"C:\Users\ThinkBook\.dsh\secrets\github.json")
TOKEN = json.loads(SECRET.read_text(encoding="utf-8"))["token"]

COPY = []  # (src, rel_in_repo)


def add(src: Path, rel: str):
    COPY.append((src, rel))


# ---- manuscript ----
for name in [
    "Manuscript_zh_v3_安全与环境工程.md",
    "Manuscript_zh_v3_安全与环境工程_投稿排版.docx",
    "Manuscript_zh_v3_安全与环境工程_投稿排版.pdf",
    "补充表S3_STROBE清单_v2.md",
]:
    add(S3 / name, "manuscript/" + name)

# ---- supplementary ----
for name in [
    "补充表S1_年度汇总_2014_15至2025_26.md",
    "补充表S1_年度汇总数据.csv",
    "补充表S2_行业机制交叉格224与合并展示35.md",
    "补充表S2_交叉格224.csv",
    "补充表S2_合并展示35.csv",
    "补充表S4_敏感性完整结果.md",
]:
    add(SUPP / name, "supplementary/" + name)

# ---- figures（PNG 与 CSV，600 dpi TIF 留在投稿包不进仓库）----
for name in [
    "Figure1.png",
    "Figure1_source.csv",
    "Figure2.png",
    "Figure2_source.csv",
    "Figure3.png",
    "Figure3_source.csv",
    "figure_captions.md",
    "figure_sources.json",
    "verify_figures.json",
]:
    add(FIG / name, "figures/" + name)

# ---- data ----
for name in [
    "ridkind_panel_year_section_kind.csv",
    "ridkind_cross_cell_section_kind_pooled.csv",
    "ridkind_cross_cell_display_merged.csv",
    "ridkind_year_totals.csv",
    "ridind_section_rates.csv",
    "results_stage2.json",
    "build_meta.json",
    "分析计划.md",
    "数据字典.md",
    "结果.md",
    "verify_stage2_result.json",
]:
    add(S2 / name, "data/" + name)
add(S1 / "stage1_hse_check.json", "data/stage1_hse_check.json")

# ---- docs ----
add(S1 / "2026-12-26-HSE机制致死-可行性与查新简报.md", "docs/2026-12-26-HSE机制致死-可行性与查新简报.md")
for name in [
    "创新性评估.md",
    "目标刊推荐.md",
    "本刊自引检索与核验_安全与环境工程.md",
    "Numbers_traceability.md",
    "Numbers_traceability_v2.md",
    "对抗自审_zh_v1.md",
    "对抗自审_zh_v2.md",
    "中文投稿稿_v3_修订与核验记录.md",
    "中文投稿稿_v3_排版核验记录.md",
    "门A_逐页目检记录_zh_v3.md",
    "门C_机械检查记录_zh_v3.md",
    "作者信息页_安全与环境工程_v1.md",
    "作者信息页_安全与环境工程_v3.md",
    "Quality_gate_report.md",
]:
    add(S3 / name, "docs/" + name)
for name in [
    "编辑部回复_安全与环境工程_2026-12-26.md",
    "verify_zh_aqhjgc_layout_v3.json",
    "audit_numbers_v3.json",
    "verify_supp_v2_hse.json",
    "selfcite_hse_doi_check.json",
    "build_manuscript_zh_v3_check.json",
    "build_zh_aqhjgc_docx_v3_check.json",
    "zh_v3_layout_meta.json",
    "zh_aqhjgc_pdf_pages_v3.json",
]:
    add(SRC / name, "docs/" + name)

# ---- scripts ----
for name in [
    "stage1_hse_check.py",
    "verify_brief_numbers.py",
    "build_stage2_panel.py",
    "analysis_stage2.py",
    "verify_stage2.py",
    "make_figures_v1.py",
    "audit_manuscript_v1.py",
    "make_audit_numbers_v3.py",
    "audit_numbers_v1.py",
    "audit_numbers_v2.py",
    "audit_numbers_v3.py",
    "build_manuscript_zh_v2.py",
    "build_manuscript_zh_v3.py",
    "build_supp_v2_hse.py",
    "verify_supp_v2_hse.py",
    "make_strobe_zh_v2.py",
    "build_gateB_zh_v1_prompt.py",
    "build_gateB_zh_v2_prompt.py",
    "run_gateB_zh_v1_vendor.py",
    "check_doi_selfcite_hse.py",
    "run_gates_zh_v3.py",
    "run_gates_layout_v3.py",
    "run_gates_gateC_record_v3.py",
    "run_gates_gateB_zh_v1.py",
    "run_gates_gateB_zh_v2.py",
    "run_gates_numbers_v1.py",
    "run_gates_target_journal_hse.py",
    "run_gates_selfcite_hse.py",
    "build_zh_aqhjgc_docx_v3.py",
    "convert_zh_aqhjgc_pdf_v3.py",
    "verify_zh_aqhjgc_layout_v3.py",
    "measure_zh_v3_layout_meta.py",
    "check_locks_v3.py",
    "hash_files.py",
    "create_public_repo_hse.py",
    "sync_public_repo_hse_v3.py",
]:
    add(SRC / name, "scripts/" + name)

# 存在性检查
missing = [str(s) for s, _ in COPY if not s.exists()]
assert not missing, f"missing source files: {missing}"
rels = [rel for _, rel in COPY]
dups = [r for r in rels if rels.count(r) > 1]
assert not dups, f"duplicate dest: {set(dups)}"

README = """# hse-riddor-fatal-burden-mismatch

Fatal versus non-fatal reported injury burden mismatch across SIC 2007 sections and accident mechanisms in Great Britain, based on the HSE RIDDOR RIDKIND and RIDIND published tables (2014/15 to 2024/25).

- Author: Chengxuan Wang, School of Safety Engineering, China University of Mining and Technology, Xuzhou 221116, Jiangsu, China (ORCID 0009-0002-9609-2968).
- Target journal: Safety and Environmental Engineering (安全与环境工程).
- Status: submission package v3 complete. Quality gates: paper_quality_gate 100/100; gate B multi-vendor adversarial review v1 (DeepSeek, Zhipu GLM, Kimi) addressed through v2, v2 re-review by three vendors (DeepSeek, Qwen2.5-72B, Kimi-K2.6) cleared all P0 issues, v3 addressed nine merged P1 items and two P2 items; single-column Word/PDF submission layout (12 pages, anonymized); gate A page-by-page review PASS; gate C mechanical check FAIL 0 / WARN 0.

## Repository contents

| Path | Content |
|---|---|
| `manuscript/` | Chinese submission manuscript v3 in Markdown (anonymized for double-blind review), its single-column Word/PDF submission layout (12 pages, anonymized), and STROBE checklist v2 |
| `supplementary/` | Supplementary tables S1 to S4: annual summary 2014/15 to 2025/26, industry-by-mechanism cross cells (224 cells) and merged display (35 rows) with source CSVs, and full sensitivity results |
| `figures/` | Main figures 1 to 3 (PNG, 600 dpi) with source CSVs, bilingual captions, source manifest and figure verification JSON |
| `data/` | Derived aggregate tables from the public HSE RIDKIND and RIDIND tables: year-by-section-by-mechanism panel, pooled cross-cell table, merged display table, year totals, RIDIND section rates, `results_stage2.json`, analysis plan, data dictionary, results summary and Stage 1 check JSON |
| `scripts/` | Stage 1 check and brief verification, Stage 2 panel build and analysis and verification, figure scripts, manuscript v1 to v3 build and number traceability scripts, supplementary table build and verification, STROBE checklist build, gate B prompt builders and vendor runner, self-citation DOI check, gate scripts for v3 and layout and gate C record, single-column Word layout and PDF conversion, layout verification and measurement, in-flight lock check |
| `docs/` | Feasibility and novelty brief, innovation assessment, journal selection and scope alignment, journal self-citation verification, number traceability records v1 and v2, adversarial review records v1 and v2, author information pages, v3 revision and layout verification records, gate A page-by-page record, gate C mechanical check record, editorial office reply on figure format and fees, machine-readable audit and verification JSON files, and `Quality_gate_report.md` |

Print-ready 600 dpi TIFF copies of the figures are kept in the submission package and omitted here to keep the repository small. The PNG files carry the same 600 dpi content.

## Data sources

- HSE RIDKIND: https://www.hse.gov.uk/statistics/assets/docs/ridkind.xlsx
- HSE RIDIND: https://www.hse.gov.uk/statistics/assets/docs/ridind.xlsx
- Eurostat LFS hsw_ac1 (external magnitude comparison only): https://ec.europa.eu/eurostat/databrowser/view/hsw_ac1/default/table

Only published aggregate statistics are used. The downloaded source workbooks are not redistributed here; all files under `data/` are derived aggregate tables and results computed from the public tables. No individual-level data are included.

## Key data rules

- Main analysis window: 2014/15 to 2024/25 for RIDKIND, with 2025/26 available for the annual summary supplement.
- The two published tables use different reporting bases: RIDKIND covers fatal injuries to employees and the self-employed and non-fatal injuries to employees; RIDIND covers fatal injuries to employees and non-fatal injuries to employees. Comparisons across tables are restricted to the shared employee basis or explicitly labelled as magnitude reference only.
- Cross-cell suppression rule: of the 224 industry-by-mechanism cells, only the 21 cells with at least 10 fatal and at least 1,000 non-fatal cases are reported; the thresholds were pre-locked in the analysis plan, not chosen after inspecting the results.
- Cross-cell shares use fatal divided by fatal plus non-fatal (F/(F+N)) consistently throughout text, tables and supplementary tables.
- The shift-share decomposition is an arithmetic decomposition, not a causal or behavioural effect estimate.
- Mechanism-level Wilson intervals are wide for small counts and are not used as a formal ranking test.

## Reproducibility note

The scripts were run in the author's local pipeline. They use absolute paths rooted at the local project directory and read inputs from the Stage 1 and Stage 2 directories; corresponding files are collected here under `data/`, `figures/` and `manuscript/`. The reported tables, figures and numbers match `data/results_stage2.json` and `data/ridkind_panel_year_section_kind.csv`, as documented in `docs/Numbers_traceability_v2.md` and `docs/audit_numbers_v3.json`.
"""


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def run(cmd, cwd=None, env=None):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, env=env)
    out = (p.stdout or b"") + (p.stderr or b"")
    try:
        txt = out.decode("utf-8")
    except UnicodeDecodeError:
        txt = out.decode("gbk", errors="replace")
    return p.returncode, txt


def _onexc(func, path, exc):
    os.chmod(path, stat.S_IWRITE | stat.S_IREAD)
    func(path)


env_git = dict(os.environ)
env_git["GIT_TERMINAL_PROMPT"] = "0"
auth = base64.b64encode(("x-access-token:" + TOKEN).encode()).decode()
git_auth = ["-c", "credential.helper=", "-c", f"http.extraheader=Authorization: basic {auth}"]

# ---- 0. 克隆或更新本地仓库 ----
if not (LOCAL / ".git").exists():
    if LOCAL.exists():
        shutil.rmtree(LOCAL, onexc=_onexc)
    rc, txt = run(["git"] + git_auth + ["clone", REPO_URL, str(LOCAL)], env=env_git)
    assert rc == 0, f"clone failed: {txt}"
rc, txt = run(["git", "fetch", "origin"], cwd=str(LOCAL), env=env_git)
assert rc == 0, f"fetch failed: {txt}"
rc, txt = run(["git", "reset", "--hard", "origin/main"], cwd=str(LOCAL), env=env_git)
assert rc == 0, f"reset failed: {txt}"
rc, txt = run(["git", "clean", "-fd"], cwd=str(LOCAL), env=env_git)
assert rc == 0, f"clean failed: {txt}"
for child in list(LOCAL.iterdir()):
    if child.name == ".git":
        continue
    if child.is_dir():
        shutil.rmtree(child, onexc=_onexc)
    else:
        os.chmod(child, stat.S_IWRITE | stat.S_IREAD)
        child.unlink()
rc, txt = run(["git", "config", "user.name", REPO_OWNER], cwd=str(LOCAL))
rc, txt = run(["git", "config", "user.email", "wcx15905213607@qq.com"], cwd=str(LOCAL))
rc, txt = run(["git", "config", "core.autocrlf", "false"], cwd=str(LOCAL))
assert rc == 0, txt

# ---- 1. 复制并校验 ----
records = []
for src, rel in COPY:
    dst = LOCAL / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dst)
    h_src, h_dst = sha256(src), sha256(dst)
    assert h_src == h_dst, f"hash mismatch {rel}"
    records.append({"path": rel, "bytes": dst.stat().st_size, "sha256": h_dst})

# ---- 2. README ----
(LOCAL / "README.md").write_text(README, encoding="utf-8", newline="\n")
records.append({"path": "README.md", "bytes": (LOCAL / "README.md").stat().st_size,
                "sha256": sha256(LOCAL / "README.md")})
records = sorted(records, key=lambda r: r["path"])

# ---- 3. commit 与 push ----
rc, txt = run(["git", "add", "-A"], cwd=str(LOCAL))
assert rc == 0, txt
msg = ("Sync v3 submission package: manuscript v3, anonymized single-column Word/PDF layout, "
       "supplementary tables S1-S4, figures, derived data, scripts and gate records")
rc, diff = run(["git", "diff", "--cached", "--quiet"], cwd=str(LOCAL))
if rc == 0:
    p = subprocess.run(["git", "log", "-1", "--pretty=%s"], cwd=str(LOCAL), capture_output=True)
    msg = p.stdout.decode("utf-8", "replace").strip()
else:
    rc, txt = run(["git", "commit", "-m", msg], cwd=str(LOCAL))
    assert rc == 0, f"commit failed: {txt}"
rc, head = run(["git", "rev-parse", "HEAD"], cwd=str(LOCAL))
HEAD_SHA = head.strip().splitlines()[-1].strip()
rc, txt = run(["git"] + git_auth + ["push", "origin", "main"], cwd=str(LOCAL), env=env_git)
assert rc == 0, f"push failed: {txt}"


def api_get(url, raw=False):
    req = urllib.request.Request(url)
    req.add_header("User-Agent", "dsh-agent")
    if raw:
        req.add_header("Accept", "application/vnd.github.raw")
    else:
        req.add_header("Accept", "application/vnd.github+json")
        req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def gh_json(url):
    return json.loads(api_get(url).decode("utf-8"))


# ---- 4. 回读验证 ----
time.sleep(3)
info = gh_json(API)
branch_info = gh_json(API + f"/branches/{info['default_branch']}")
remote_head = branch_info["commit"]["sha"]
remote_head_matches = remote_head == HEAD_SHA
tree = gh_json(API + f"/git/trees/{info['default_branch']}?recursive=1")
remote = {it["path"]: it["sha"] for it in tree["tree"] if it["type"] == "blob"}

rc, ltree = run(["git", "ls-tree", "-r", "-z", "HEAD"], cwd=str(LOCAL))
assert rc == 0, ltree
local_tree = {}
for item in ltree.split("\0"):
    if not item.strip():
        continue
    meta, path = item.split("\t", 1)
    blob = meta.split()[2]
    local_tree[path] = blob

tree_match = local_tree == remote
missing_remote = sorted(set(local_tree) - set(remote))
extra_remote = sorted(set(remote) - set(local_tree))
diff_sha = sorted(p for p in local_tree if p in remote and local_tree[p] != remote[p])


def raw_file(rel):
    c = gh_json(API + f"/contents/{urllib.parse.quote(rel)}")
    return base64.b64decode(c["content"])


# contents API 回读不超 1 MB 的关键文件
readback = {}
for rel in ["README.md",
            "manuscript/Manuscript_zh_v3_安全与环境工程.md",
            "manuscript/Manuscript_zh_v3_安全与环境工程_投稿排版.pdf",
            "manuscript/补充表S3_STROBE清单_v2.md",
            "docs/门A_逐页目检记录_zh_v3.md",
            "docs/门C_机械检查记录_zh_v3.md",
            "docs/中文投稿稿_v3_排版核验记录.md",
            "docs/中文投稿稿_v3_修订与核验记录.md"]:
    raw = raw_file(rel)
    h_raw = hashlib.sha256(raw).hexdigest()
    h_loc = sha256(LOCAL / rel)
    readback[rel] = {"remote_sha256": h_raw, "local_sha256": h_loc, "match": h_raw == h_loc,
                     "remote_bytes": len(raw)}

# blobs API 回读超过 1 MB 或需逐字节确认的数据与 JSON 文件
size_checks = {}
for rel in ["manuscript/Manuscript_zh_v3_安全与环境工程_投稿排版.docx",
            "docs/verify_zh_aqhjgc_layout_v3.json",
            "docs/audit_numbers_v3.json",
            "supplementary/补充表S2_行业机制交叉格224与合并展示35.md",
            "data/results_stage2.json"]:
    blob_sha = remote.get(rel)
    assert blob_sha, f"not in remote tree: {rel}"
    bl = gh_json(API + f"/git/blobs/{blob_sha}")
    b = base64.b64decode(bl["content"])
    size_checks[rel] = {"remote_bytes": len(b), "local_bytes": (LOCAL / rel).stat().st_size,
                        "match": len(b) == (LOCAL / rel).stat().st_size,
                        "sha256_match": hashlib.sha256(b).hexdigest() == sha256(LOCAL / rel)}

readme_text = raw_file("README.md").decode("utf-8")
readme_checks = {
    "mentions_v3": "v3" in readme_text,
    "mentions_source_tables": ("ridkind.xlsx" in readme_text and "ridind.xlsx" in readme_text),
    "lists_manuscript_dir": "`manuscript/`" in readme_text,
    "lists_supplementary_dir": "`supplementary/`" in readme_text,
    "lists_figures_dir": "`figures/`" in readme_text,
    "lists_data_dir": "`data/`" in readme_text,
    "lists_scripts_dir": "`scripts/`" in readme_text,
    "lists_docs_dir": "`docs/`" in readme_text,
    "mentions_cross_cell_rule": "at least 10 fatal and at least 1,000 non-fatal" in readme_text,
    "mentions_layout_status": "single-column Word/PDF submission layout (12 pages, anonymized)" in readme_text,
    "mentions_gateA_pass": "gate A page-by-page review PASS" in readme_text,
    "mentions_gateC_pass": "gate C mechanical check FAIL 0 / WARN 0" in readme_text,
    "mentions_quality_gate": "paper_quality_gate 100/100" in readme_text,
}

result = {
    "ok": bool(remote_head_matches and tree_match and not missing_remote and not extra_remote and not diff_sha
               and all(v["match"] for v in readback.values())
               and all(readme_checks.values())
               and all(v["match"] and v["sha256_match"] for v in size_checks.values())),
    "repo_url": f"https://github.com/{REPO_OWNER}/{REPO_NAME}",
    "branch": info["default_branch"],
    "pushed_at": info.get("pushed_at"),
    "remote_head": remote_head,
    "remote_head_matches": remote_head_matches,
    "commit_sha": HEAD_SHA,
    "commit_message": msg,
    "pushed_file_count": len(records),
    "total_bytes": sum(r["bytes"] for r in records),
    "files": records,
    "tree_match": tree_match,
    "missing_remote": missing_remote,
    "extra_remote": extra_remote,
    "diff_sha": diff_sha,
    "remote_file_count": len(remote),
    "readback": readback,
    "readme_checks": readme_checks,
    "size_checks": size_checks,
}
(SRC / "public_repo_sync_hse_v3_result.json").write_text(
    json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8"
)
print("OK:", result["ok"])
print("commit:", HEAD_SHA)
print("pushed_at:", result["pushed_at"])
print("files:", result["pushed_file_count"], "bytes:", result["total_bytes"])
print("remote_file_count:", len(remote), "tree_match:", tree_match)
print("diff_sha:", diff_sha, "missing_remote:", missing_remote, "extra_remote:", extra_remote)
print("readback:", {k: v["match"] for k, v in readback.items()})
print("readme_checks:", readme_checks)
print("size_checks:", {k: (v["match"], v["sha256_match"]) for k, v in size_checks.items()})
sys.exit(0 if result["ok"] else 1)
