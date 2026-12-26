# -*- coding: utf-8 -*-
"""round-015 候选 1 阶段 2 主分析（离线只读阶段 2 派生 CSV 与 LFS 缓存）。

输入：
  阶段2-HSE机制致死/ridkind_panel_year_section_kind.csv
  阶段2-HSE机制致死/ridkind_year_totals.csv
  阶段2-HSE机制致死/ridind_section_rates.csv
  _src/round015_radar/_cache_eurostat/hsw_ac1.json, hsw_ac8.json, hsw_ac11.json
输出：
  阶段2-HSE机制致死/results_stage2.json
  阶段2-HSE机制致死/ridkind_cross_cell_section_kind_pooled.csv
  阶段2-HSE机制致死/ridkind_cross_cell_display_merged.csv
  阶段2-HSE机制致死/结果.md
"""
import csv
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
PIPE = HERE.parent.parent
OUT = PIPE / "阶段2-HSE机制致死"
CACHE_EURO = PIPE / "_src" / "round015_radar" / "_cache_eurostat"
sys.stdout.reconfigure(encoding="utf-8")

MAIN_SECTIONS = ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J-N", "O", "P", "Q", "R-U"]
MAIN_YEARS = ["2014/15", "2015/16", "2016/17", "2017/18", "2018/19", "2019/20", "2020/21",
              "2021/22", "2022/23", "2023/24", "2024/25"]
PANDEMIC_YEARS = ["2020/21", "2021/22"]
EXCL_PANDEMIC_YEARS = [y for y in MAIN_YEARS if y not in PANDEMIC_YEARS]
ALL_12_YEARS = MAIN_YEARS + ["2025/26"]
CROSS_RULE_FATAL_MIN = 10
CROSS_RULE_FATAL_MINOR = 20
CROSS_RULE_NONFATAL_MIN = 1000


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return None
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return [100 * max(0.0, c - half), 100 * min(1.0, c + half)]


def rank(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    rk = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        avg = (i + j) / 2 + 1
        for k in range(i, j + 1):
            rk[order[k]] = avg
        i = j + 1
    return rk


def spearman(xs, ys):
    rx, ry = rank(xs), rank(ys)
    n = len(xs)
    mx, my = sum(rx) / n, sum(ry) / n
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))
    return round(num / den, 3) if den else None


# ---------- load CSV ----------
with open(OUT / "ridkind_panel_year_section_kind.csv", encoding="utf-8-sig") as f:
    panel = list(csv.DictReader(f))
for r in panel:
    for k in ("fatal_workers", "fatal_employees", "fatal_self_employed", "nonfatal_employees",
              "nonfatal_specified", "nonfatal_over7day"):
        r[k] = int(r[k])
    for k in ("fatal_share_pct", "fatal_share_ci95_low", "fatal_share_ci95_high", "fatal_share_emp_pct"):
        r[k] = None if r[k] in ("", None) else float(r[k])

with open(OUT / "ridkind_year_totals.csv", encoding="utf-8-sig") as f:
    yt = list(csv.DictReader(f))
for r in yt:
    for k in ("fatal_workers", "fatal_employees", "fatal_self_employed", "fatal_missing_industry_z",
              "nonfatal_employees", "sum_14_sections_fatal", "sum_14_sections_nonfatal",
              "closure_fatal", "closure_nonfatal"):
        r[k] = int(r[k])
    for k in ("fatal_share_pct", "fatal_share_ci95_low", "fatal_share_ci95_high", "fatal_share_emp_pct"):
        r[k] = None if r[k] in ("", None) else float(r[k])
YT = {r["year"]: r for r in yt}

with open(OUT / "ridind_section_rates.csv", encoding="utf-8-sig") as f:
    rates = list(csv.DictReader(f))
for r in rates:
    for k in ("fatal_count", "nonfatal_count"):
        r[k] = int(r[k])
    for k in ("fatal_rate_per_100k_workers", "fatal_rate_per_100k_employees", "fatal_rate_per_100k_self_employed",
              "nonfatal_rate_per_100k_employees", "nonfatal_rate_specified_per_100k_employees",
              "nonfatal_rate_over7_per_100k_employees"):
        r[k] = None if r[k] in ("", "None", None) else float(r[k])
RATES = {(r["year"], r["section"]): r for r in rates}

sec_name = {}
for r in panel:
    if r["section"] not in ("A-U",):
        sec_name[r["section"]] = r["section_name"]
sec_name["A-U"] = "All industries"

kinds_16 = []
for r in panel:
    if r["section"] == "A-U" and r["kind"] != "All accident kinds" and r["kind"] not in kinds_16:
        kinds_16.append(r["kind"])


def pct(a, b):
    return round(100 * (b - a) / a, 1) if a else None


def pool_mech(years, fatal_key="fatal_workers"):
    agg = {k: {"fatal": 0, "fatal_emp": 0, "fatal_self": 0, "nonfatal": 0} for k in kinds_16}
    for r in panel:
        if r["year"] in years and r["section"] == "A-U" and r["kind"] in agg:
            agg[r["kind"]]["fatal"] += r["fatal_workers"]
            agg[r["kind"]]["fatal_emp"] += r["fatal_employees"]
            agg[r["kind"]]["fatal_self"] += r["fatal_self_employed"]
            agg[r["kind"]]["nonfatal"] += r["nonfatal_employees"]
    rows = []
    tf = tfe = tn = 0
    for k in kinds_16:
        a = agg[k]
        F = a["fatal"] if fatal_key == "fatal_workers" else a["fatal_emp"]
        N = a["nonfatal"]
        tf += F
        tfe += a["fatal_emp"]
        tn += N
        rows.append({"kind": k, "fatal": F, "fatal_employees": a["fatal_emp"],
                     "fatal_self_employed": a["fatal_self"], "nonfatal": N})
    out = []
    for r in rows:
        F, N = r["fatal"], r["nonfatal"]
        den = F + N
        share = round(100 * F / den, 3) if den else None
        ci = wilson(F, den) if den else None
        out.append({
            "kind": r["kind"],
            "fatal_workers" if fatal_key == "fatal_workers" else "fatal_employees_used": F,
            "fatal_workers_total": r["fatal"] if fatal_key != "fatal_workers" else None,
            "fatal_employees": r["fatal_employees"],
            "fatal_self_employed": r["fatal_self_employed"],
            "nonfatal_employees": N,
            "fatal_share_pct": share,
            "fatal_share_ci95": [round(ci[0], 3), round(ci[1], 3)] if ci else None,
            "fatal_share_employee_pct": round(100 * r["fatal_employees"] / (r["fatal_employees"] + N), 3) if (r["fatal_employees"] + N) else None,
            "pct_of_fatal": round(100 * F / tf, 2) if tf else None,
            "pct_of_nonfatal": round(100 * N / tn, 2) if tn else None,
        })
    for r in out:
        r["mismatch_pp"] = round(r["pct_of_fatal"] - r["pct_of_nonfatal"], 2)
        r["small_count_fatal_lt20"] = r["fatal_workers" if fatal_key == "fatal_workers" else "fatal_employees_used"] < CROSS_RULE_FATAL_MINOR
    out.sort(key=lambda x: (-(x["fatal_workers"] if fatal_key == "fatal_workers" else x["fatal_employees_used"]), x["kind"]))
    totals = {"fatal_used": tf, "fatal_workers_total": tfe if fatal_key == "fatal_workers" else None,
              "fatal_employees": tfe, "nonfatal_employees": tn}
    if fatal_key == "fatal_workers":
        totals["fatal_self_employed"] = sum(r["fatal_self_employed"] for r in out)
        totals["fatal_workers"] = tf
    den = tf + tn
    totals["fatal_share_pct"] = round(100 * tf / den, 3) if den else None
    ci = wilson(tf, den) if den else None
    totals["fatal_share_ci95"] = [round(ci[0], 3), round(ci[1], 3)] if ci else None
    totals["fatal_share_employee_pct"] = round(100 * tfe / (tfe + tn), 3) if (tfe + tn) else None
    totals["one_death_per_reported_injuries"] = round(den / tf, 1) if tf else None
    return {"years": list(years), "totals": totals, "rows": out}


def pool_ind(years, fatal_key="fatal_workers"):
    agg = {s: {"fatal": 0, "fatal_emp": 0, "fatal_self": 0, "nonfatal": 0} for s in MAIN_SECTIONS}
    for r in panel:
        if r["year"] in years and r["section"] in agg and r["kind"] == "All accident kinds":
            agg[r["section"]]["fatal"] += r["fatal_workers"]
            agg[r["section"]]["fatal_emp"] += r["fatal_employees"]
            agg[r["section"]]["fatal_self"] += r["fatal_self_employed"]
            agg[r["section"]]["nonfatal"] += r["nonfatal_employees"]
    rows = []
    tf = tfe = tn = 0
    for s in MAIN_SECTIONS:
        a = agg[s]
        F = a["fatal"] if fatal_key == "fatal_workers" else a["fatal_emp"]
        N = a["nonfatal"]
        tf += F
        tfe += a["fatal_emp"]
        tn += N
        rows.append({"section": s, "section_name": sec_name[s], "fatal": F, "fatal_emp": a["fatal_emp"],
                     "fatal_self": a["fatal_self"], "nonfatal": N})
    out = []
    for r in rows:
        F, N = r["fatal"], r["nonfatal"]
        den = F + N
        share = round(100 * F / den, 3) if den else None
        ci = wilson(F, den) if den else None
        out.append({
            "section": r["section"],
            "section_name": r["section_name"],
            "fatal_workers" if fatal_key == "fatal_workers" else "fatal_employees_used": F,
            "fatal_employees": r["fatal_emp"],
            "fatal_self_employed": r["fatal_self"],
            "nonfatal_employees": N,
            "fatal_share_pct": share,
            "fatal_share_ci95": [round(ci[0], 3), round(ci[1], 3)] if ci else None,
            "fatal_share_employee_pct": round(100 * r["fatal_emp"] / (r["fatal_emp"] + N), 3) if (r["fatal_emp"] + N) else None,
            "pct_of_fatal": round(100 * F / tf, 2) if tf else None,
            "pct_of_nonfatal": round(100 * N / tn, 2) if tn else None,
        })
    for r in out:
        r["mismatch_pp"] = round(r["pct_of_fatal"] - r["pct_of_nonfatal"], 2)
    out.sort(key=lambda x: (-(x["fatal_workers"] if fatal_key == "fatal_workers" else x["fatal_employees_used"]), x["section"]))
    den = tf + tn
    totals = {"fatal_used": tf, "fatal_employees": tfe, "fatal_self_employed": sum(r["fatal_self_employed"] for r in out),
              "nonfatal_employees": tn,
              "fatal_share_pct": round(100 * tf / den, 3) if den else None}
    ci = wilson(tf, den) if den else None
    totals["fatal_share_ci95"] = [round(ci[0], 3), round(ci[1], 3)] if ci else None
    return {"years": list(years), "totals": totals, "rows": out}


def bmi(rows, fatal_key="fatal_workers", nkey="nonfatal_employees"):
    sf = [r["pct_of_fatal"] for r in rows]
    sn = [r["pct_of_nonfatal"] for r in rows]
    diffs = [a - b for a, b in zip(sf, sn)]
    abs_sum = sum(abs(d) for d in diffs)
    pos = [(r[("kind" if "kind" in r else "section")], d) for r, d in zip(rows, diffs)]
    pos_sorted = sorted(pos, key=lambda x: -x[1])
    neg_sorted = sorted(pos, key=lambda x: x[1])
    return {
        "n_units": len(rows),
        "bmi_pp": round(0.5 * abs_sum, 2),
        "sum_share_fatal_pct": round(sum(sf), 2),
        "sum_share_nonfatal_pct": round(sum(sn), 2),
        "top_positive": [{"unit": u, "diff_pp": round(d, 2)} for u, d in pos_sorted[:3]],
        "top_negative": [{"unit": u, "diff_pp": round(d, 2)} for u, d in neg_sorted[:3]],
        "spearman_share_fatal_vs_nonfatal": spearman(sf, sn),
    }


def change_between(y0, y1):
    a, b = YT[y0], YT[y1]
    return {
        "from_year": y0, "to_year": y1,
        "fatal_workers": {"from": a["fatal_workers"], "to": b["fatal_workers"],
                          "change": b["fatal_workers"] - a["fatal_workers"],
                          "pct": pct(a["fatal_workers"], b["fatal_workers"])},
        "nonfatal_employees": {"from": a["nonfatal_employees"], "to": b["nonfatal_employees"],
                               "change": b["nonfatal_employees"] - a["nonfatal_employees"],
                               "pct": pct(a["nonfatal_employees"], b["nonfatal_employees"])},
        "fatal_share_pct": {"from": a["fatal_share_pct"], "to": b["fatal_share_pct"],
                            "change_pp": round(b["fatal_share_pct"] - a["fatal_share_pct"], 4)},
    }


def shift_share(level):
    items = []
    tot_delta = cn = cr = ci = 0.0
    for unit in (MAIN_SECTIONS if level == "industry" else kinds_16):
        if level == "industry":
            r1 = next(r for r in panel if r["year"] == "2014/15" and r["section"] == unit and r["kind"] == "All accident kinds")
            r2 = next(r for r in panel if r["year"] == "2024/25" and r["section"] == unit and r["kind"] == "All accident kinds")
        else:
            r1 = next(r for r in panel if r["year"] == "2014/15" and r["section"] == "A-U" and r["kind"] == unit)
            r2 = next(r for r in panel if r["year"] == "2024/25" and r["section"] == "A-U" and r["kind"] == unit)
        f1, n1 = r1["fatal_workers"], r1["nonfatal_employees"]
        f2, n2 = r2["fatal_workers"], r2["nonfatal_employees"]
        rr1 = f1 / n1 if n1 else 0.0
        rr2 = f2 / n2 if n2 else 0.0
        dn, dr = n2 - n1, rr2 - rr1
        c_n, c_r, c_i = dn * rr1, n1 * dr, dn * dr
        delta = f2 - f1
        tot_delta += delta
        cn += c_n
        cr += c_r
        ci += c_i
        items.append({
            level: unit,
            "fatal_2014_15": f1, "fatal_2024_25": f2, "delta_fatal": int(round(delta)),
            "nonfatal_2014_15": n1, "nonfatal_2024_25": n2, "delta_nonfatal": int(round(dn)),
            "lethality_ratio_2014_15": round(rr1, 6), "lethality_ratio_2024_25": round(rr2, 6),
            "nonfatal_change_effect": round(c_n, 3),
            "lethality_change_effect": round(c_r, 3),
            "interaction_effect": round(c_i, 3),
        })
    items.sort(key=lambda x: -abs(x["delta_fatal"]))
    return {
        "total_delta_fatal": int(round(tot_delta)),
        "nonfatal_change_effect": round(cn, 3),
        "lethality_change_effect": round(cr, 3),
        "interaction_effect": round(ci, 3),
        "sum_components_check": round(cn + cr + ci, 6),
        "items": items,
    }


def lfs_flat(d, dims_keys, pos_dict):
    dims = [d["dimension"][k]["category"]["index"] for k in dims_keys]
    sizes = d["size"]
    pos = [dims[i][pos_dict[dims_keys[i]]] for i in range(len(dims_keys))]
    f = 0
    for i, v in enumerate(pos):
        f = f * sizes[i] + v
    vals = d["value"]
    status = d.get("status", {})
    return vals.get(str(f)), status.get(str(f))


def load_lfs():
    ac1 = json.load(open(CACHE_EURO / "hsw_ac1.json", encoding="utf-8"))
    ac8 = json.load(open(CACHE_EURO / "hsw_ac8.json", encoding="utf-8"))
    ac11 = json.load(open(CACHE_EURO / "hsw_ac11.json", encoding="utf-8"))
    out = {"sources": {"hsw_ac1": ac1.get("updated"), "hsw_ac8": ac8.get("updated"), "hsw_ac11": ac11.get("updated")}}
    tbl = {}
    for g in ("UK", "EU27_2020", "EU28"):
        for y in ("2007", "2013", "2020"):
            key = dict(freq="A", sex="T", age="Y15-64", isced11="TOTAL", unit="PC_EMP_PREEMP_M12", geo=g, time=y)
            v, st = lfs_flat(ac1, ["freq", "sex", "age", "isced11", "unit", "geo", "time"], key)
            tbl[f"{g}_{y}"] = {"value": v, "status": st}
    out["ac1_total_y15_64"] = {k: {"value": v["value"], "status": v["status"] if v["status"] is not None else ("not available" if v["value"] is None else "ok")} for k, v in tbl.items()}
    # EU27 education gradient context
    ed = {}
    for e in ("ED0-2", "ED3_4", "ED5-8"):
        key = dict(freq="A", sex="T", age="Y15-64", isced11=e, unit="PC_EMP_PREEMP_M12", geo="EU27_2020", time="2020")
        v, st = lfs_flat(ac1, ["freq", "sex", "age", "isced11", "unit", "geo", "time"], key)
        ed[e] = {"value": v, "status": st}
    out["eu27_2020_by_education"] = ed
    # EU27 2020 employment status
    ws = {}
    for w in ("EMP", "SAL", "SELF"):
        key = dict(freq="A", sex="T", age="Y15-64", wstatus=w, unit="PC_EMP_PREEMP_M12", geo="EU27_2020", time="2020")
        v, st = lfs_flat(ac8, ["freq", "sex", "age", "wstatus", "unit", "geo", "time"], key)
        ws[w] = {"value": v, "status": st}
    out["eu27_2020_by_status"] = ws
    return out


ME = pool_mech(MAIN_YEARS)
IND = pool_ind(MAIN_YEARS)
ME_EMP = pool_mech(MAIN_YEARS, "fatal_employees")
IND_EMP = pool_ind(MAIN_YEARS, "fatal_employees")
ME_12 = pool_mech(ALL_12_YEARS)
IND_12 = pool_ind(ALL_12_YEARS)
ME_NP = pool_mech(EXCL_PANDEMIC_YEARS)
IND_NP = pool_ind(EXCL_PANDEMIC_YEARS)

bmi_all = {
    "industry_main": bmi(IND["rows"]),
    "mechanism_main": bmi(ME["rows"]),
    "industry_incl_2025_26p": bmi(IND_12["rows"]),
    "mechanism_incl_2025_26p": bmi(ME_12["rows"]),
    "industry_excl_pandemic": bmi(IND_NP["rows"]),
    "mechanism_excl_pandemic": bmi(ME_NP["rows"]),
}

# employee-only sensitivity details
emp_mech_delta = []
for a, b in zip(sorted(ME["rows"], key=lambda x: x["kind"]), sorted(ME_EMP["rows"], key=lambda x: x["kind"])):
    emp_mech_delta.append({"kind": a["kind"], "fatal_share_workers": a["fatal_share_pct"],
                           "fatal_share_employees": b["fatal_share_pct"],
                           "delta_pp": round(b["fatal_share_pct"] - a["fatal_share_pct"], 3)})
emp_ind_delta = []
for a, b in zip(sorted(IND["rows"], key=lambda x: x["section"]), sorted(IND_EMP["rows"], key=lambda x: x["section"])):
    emp_ind_delta.append({"section": a["section"], "fatal_share_workers": a["fatal_share_pct"],
                          "fatal_share_employees": b["fatal_share_pct"],
                          "delta_pp": round(b["fatal_share_pct"] - a["fatal_share_pct"], 3)})

# include 2025/26 sensitivity deltas vs main (pct_of_fatal shares)
inc_mech_delta = []
for a, b in zip(sorted(ME["rows"], key=lambda x: x["kind"]), sorted(ME_12["rows"], key=lambda x: x["kind"])):
    inc_mech_delta.append({"kind": a["kind"], "pct_of_fatal_main": a["pct_of_fatal"],
                           "pct_of_fatal_incl": b["pct_of_fatal"],
                           "delta_pp": round(b["pct_of_fatal"] - a["pct_of_fatal"], 2)})
inc_ind_delta = []
for a, b in zip(sorted(IND["rows"], key=lambda x: x["section"]), sorted(IND_12["rows"], key=lambda x: x["section"])):
    inc_ind_delta.append({"section": a["section"], "pct_of_fatal_main": a["pct_of_fatal"],
                          "pct_of_fatal_incl": b["pct_of_fatal"],
                          "delta_pp": round(b["pct_of_fatal"] - a["pct_of_fatal"], 2)})

# exclude pandemic deltas vs main
np_mech_delta = []
for a, b in zip(sorted(ME["rows"], key=lambda x: x["kind"]), sorted(ME_NP["rows"], key=lambda x: x["kind"])):
    np_mech_delta.append({"kind": a["kind"], "pct_of_fatal_main": a["pct_of_fatal"],
                          "pct_of_fatal_excl": b["pct_of_fatal"],
                          "delta_pp": round(b["pct_of_fatal"] - a["pct_of_fatal"], 2)})
np_ind_delta = []
for a, b in zip(sorted(IND["rows"], key=lambda x: x["section"]), sorted(IND_NP["rows"], key=lambda x: x["section"])):
    np_ind_delta.append({"section": a["section"], "pct_of_fatal_main": a["pct_of_fatal"],
                         "pct_of_fatal_excl": b["pct_of_fatal"],
                         "delta_pp": round(b["pct_of_fatal"] - a["pct_of_fatal"], 2)})

# ---------- annual ----------
annual_totals = []
for y in ALL_12_YEARS:
    r = YT[y]
    annual_totals.append({
        "year": y, "year_status": r["year_status"],
        "fatal_workers": r["fatal_workers"], "fatal_employees": r["fatal_employees"],
        "fatal_self_employed": r["fatal_self_employed"],
        "fatal_missing_industry_z": r["fatal_missing_industry_z"],
        "nonfatal_employees": r["nonfatal_employees"],
        "fatal_share_pct": r["fatal_share_pct"],
        "fatal_share_ci95": [r["fatal_share_ci95_low"], r["fatal_share_ci95_high"]],
        "fatal_share_emp_pct": r["fatal_share_emp_pct"],
    })
mech_annual = {}
for k in kinds_16:
    mech_annual[k] = {}
    for y in ALL_12_YEARS:
        r = next(x for x in panel if x["year"] == y and x["section"] == "A-U" and x["kind"] == k)
        den = r["fatal_workers"] + r["nonfatal_employees"]
        mech_annual[k][y] = round(100 * r["fatal_workers"] / den, 4) if den else None
ind_annual = {}
for s in MAIN_SECTIONS:
    ind_annual[s] = {}
    for y in ALL_12_YEARS:
        r = next(x for x in panel if x["year"] == y and x["section"] == s and x["kind"] == "All accident kinds")
        den = r["fatal_workers"] + r["nonfatal_employees"]
        ind_annual[s][y] = round(100 * r["fatal_workers"] / den, 4) if den else None

# ---------- RIDIND external ----------
def ridkind_year_pct(y, key):
    rows = []
    for s in MAIN_SECTIONS:
        r = next(x for x in panel if x["year"] == y and x["section"] == s and x["kind"] == "All accident kinds")
        rows.append((s, r))
    tf = sum(r["fatal_workers"] for _, r in rows)
    tn = sum(r["nonfatal_employees"] for _, r in rows)
    out = {}
    for s, r in rows:
        den = r["fatal_workers"] + r["nonfatal_employees"]
        if key == "fatal_share":
            out[s] = 100 * r["fatal_workers"] / den if den else None
        elif key == "pct_of_fatal":
            out[s] = 100 * r["fatal_workers"] / tf if tf else None
        elif key == "pct_of_nonfatal":
            out[s] = 100 * r["nonfatal_employees"] / tn if tn else None
    return out


rid_ex = {"years": ["2014/15", "2024/25"]}
for y in ("2014/15", "2024/25"):
    fr = [RATES[(y, s)]["fatal_rate_per_100k_workers"] for s in MAIN_SECTIONS]
    nr = [RATES[(y, s)]["nonfatal_rate_per_100k_employees"] for s in MAIN_SECTIONS]
    fs = ridkind_year_pct(y, "fatal_share")
    pf = ridkind_year_pct(y, "pct_of_fatal")
    pn = ridkind_year_pct(y, "pct_of_nonfatal")
    rows = []
    for s in MAIN_SECTIONS:
        rows.append({
            "section": s, "section_name": sec_name[s],
            "ridkind_fatal_share_pct": round(fs[s], 3) if fs[s] is not None else None,
            "ridkind_pct_of_fatal": round(pf[s], 2),
            "ridkind_pct_of_nonfatal": round(pn[s], 2),
            "ridind_fatal_rate_per_100k_workers": fr[MAIN_SECTIONS.index(s)],
            "ridind_nonfatal_rate_per_100k_employees": nr[MAIN_SECTIONS.index(s)],
        })
    rid_ex[y] = {
        "rows": rows,
        "all_fatal_rate_per_100k_workers": RATES[(y, "ALL")]["fatal_rate_per_100k_workers"],
        "all_nonfatal_rate_per_100k_employees": RATES[(y, "ALL")]["nonfatal_rate_per_100k_employees"],
        "all_fatal_count_ridind": RATES[(y, "ALL")]["fatal_count"],
        "all_nonfatal_count_ridind": RATES[(y, "ALL")]["nonfatal_count"],
        "all_fatal_count_ridkind": YT[y]["fatal_workers"],
        "all_nonfatal_count_ridkind": YT[y]["nonfatal_employees"],
        "spearman_ridind_fatal_rate_vs_nonfatal_rate": spearman(fr, nr),
        "spearman_ridkind_fatal_share_vs_ridind_fatal_rate": spearman([fs[s] for s in MAIN_SECTIONS], fr),
        "spearman_ridkind_pct_of_fatal_vs_ridind_fatal_rate": spearman([pf[s] for s in MAIN_SECTIONS], fr),
        "spearman_ridkind_fatal_share_vs_ridind_nonfatal_rate": spearman([fs[s] for s in MAIN_SECTIONS], nr),
    }

# ---------- LFS cross-source ----------
lfs = load_lfs()
uk_lfs = {y: lfs["ac1_total_y15_64"][f"UK_{y}"] for y in ("2007", "2013", "2020")}
eu_lfs = {y: lfs["ac1_total_y15_64"][f"EU27_2020_{y}"] for y in ("2007", "2013", "2020")}
riddor_rate = {}
for y in ("2014/15", "2020/21", "2024/25"):
    r = RATES[(y, "ALL")]["nonfatal_rate_per_100k_employees"]
    riddor_rate[y] = {"rate_per_100k_employees": r, "pct_of_employees": round(r / 1000, 3) if r is not None else None}
ratios = {}
if uk_lfs["2013"]["value"] is not None and riddor_rate["2014/15"]["pct_of_employees"]:
    ratios["uk_lfs_2013_vs_riddor_2014_15"] = round(riddor_rate["2014/15"]["pct_of_employees"] / uk_lfs["2013"]["value"], 3)
if eu_lfs["2020"]["value"] is not None and riddor_rate["2020/21"]["pct_of_employees"]:
    ratios["eu27_lfs_2020_vs_riddor_2020_21"] = round(riddor_rate["2020/21"]["pct_of_employees"] / eu_lfs["2020"]["value"], 3)
if uk_lfs["2013"]["value"] is not None and riddor_rate["2024/25"]["pct_of_employees"]:
    ratios["uk_lfs_2013_vs_riddor_2024_25"] = round(riddor_rate["2024/25"]["pct_of_employees"] / uk_lfs["2013"]["value"], 3)
if eu_lfs["2020"]["value"] is not None and riddor_rate["2024/25"]["pct_of_employees"]:
    ratios["eu27_lfs_2020_vs_riddor_2024_25"] = round(riddor_rate["2024/25"]["pct_of_employees"] / eu_lfs["2020"]["value"], 3)

# ---------- cross-cell min count & merge rule (pooled 11 main years) ----------
cross = {}
cells = []
for s in MAIN_SECTIONS:
    for k in kinds_16:
        rows = [r for r in panel if r["year"] in MAIN_YEARS and r["section"] == s and r["kind"] == k]
        F = sum(r["fatal_workers"] for r in rows)
        Fe = sum(r["fatal_employees"] for r in rows)
        Fs = sum(r["fatal_self_employed"] for r in rows)
        N = sum(r["nonfatal_employees"] for r in rows)
        den = F + N
        eligible = (F >= CROSS_RULE_FATAL_MIN) and (N >= CROSS_RULE_NONFATAL_MIN)
        cells.append({
            "section": s, "section_name": sec_name[s], "kind": k,
            "fatal_workers": F, "fatal_employees": Fe, "fatal_self_employed": Fs,
            "nonfatal_employees": N,
            "fatal_share_pct": round(100 * F / den, 3) if den else None,
            "fatal_share_ci95_low": round(wilson(F, den)[0], 3) if den else None,
            "fatal_share_ci95_high": round(wilson(F, den)[1], 3) if den else None,
            "eligible_share": eligible,
            "small_count_flag_fatal_lt20": F < CROSS_RULE_FATAL_MINOR,
            "display_group": k if eligible else "Other mechanisms (merged below threshold)",
        })
assert len(cells) == 224
fatal_zero = sum(1 for c in cells if c["fatal_workers"] == 0)
f1_4 = sum(1 for c in cells if 1 <= c["fatal_workers"] <= 4)
f5_9 = sum(1 for c in cells if 5 <= c["fatal_workers"] <= 9)
fge10 = sum(1 for c in cells if c["fatal_workers"] >= 10)
n_lt100 = sum(1 for c in cells if c["nonfatal_employees"] < 100)
n_100_999 = sum(1 for c in cells if 100 <= c["nonfatal_employees"] < 1000)
n_ge1000 = sum(1 for c in cells if c["nonfatal_employees"] >= 1000)
elig = [c for c in cells if c["eligible_share"]]
tot_f = sum(c["fatal_workers"] for c in cells)
tot_n = sum(c["nonfatal_employees"] for c in cells)
elig_f = sum(c["fatal_workers"] for c in elig)
elig_n = sum(c["nonfatal_employees"] for c in elig)
per_section = []
display_rows = []
for s in MAIN_SECTIONS:
    sec_cells = [c for c in cells if c["section"] == s]
    e = [c for c in sec_cells if c["eligible_share"]]
    sup = [c for c in sec_cells if not c["eligible_share"]]
    mf = sum(c["fatal_workers"] for c in sup)
    mn = sum(c["nonfatal_employees"] for c in sup)
    mden = mf + mn
    per_section.append({
        "section": s, "section_name": sec_name[s],
        "eligible_mechanisms": len(e), "suppressed_mechanisms": len(sup),
        "eligible_kinds": [c["kind"] for c in e],
        "suppressed_fatal_workers": mf, "suppressed_nonfatal_employees": mn,
        "suppressed_merged_share_pct": round(100 * mf / mden, 3) if mden else None,
    })
    for c in e:
        display_rows.append({
            "section": s, "display_group": c["kind"], "row_type": "eligible_mechanism",
            "fatal_workers": c["fatal_workers"], "nonfatal_employees": c["nonfatal_employees"],
            "fatal_share_pct": c["fatal_share_pct"],
            "fatal_share_ci95_low": c["fatal_share_ci95_low"],
            "fatal_share_ci95_high": c["fatal_share_ci95_high"],
        })
    display_rows.append({
        "section": s, "display_group": "Other mechanisms (merged below threshold)", "row_type": "merged_suppressed",
        "fatal_workers": mf, "nonfatal_employees": mn,
        "fatal_share_pct": round(100 * mf / mden, 3) if mden else None,
        "fatal_share_ci95_low": round(wilson(mf, mden)[0], 3) if mden else None,
        "fatal_share_ci95_high": round(wilson(mf, mden)[1], 3) if mden else None,
    })
cells_sorted = sorted(cells, key=lambda x: (-x["fatal_workers"], -x["nonfatal_employees"]))
cross = {
    "years": MAIN_YEARS,
    "rule": {
        "fatal_workers_min": CROSS_RULE_FATAL_MIN,
        "nonfatal_employees_min": CROSS_RULE_NONFATAL_MIN,
        "text": "Cross-cell fatal shares are reported only when the 11-year pooled cell has fatal_workers >= 10 and nonfatal_employees >= 1000. Cells below the threshold are suppressed in the display table and merged within section into Other mechanisms (merged below threshold). No annual cross-cell inference is made.",
    },
    "matrix_cells_total": len(cells),
    "fatal_zero_cells": fatal_zero, "fatal_1_4_cells": f1_4, "fatal_5_9_cells": f5_9,
    "fatal_ge10_cells": fge10,
    "nonfatal_lt100_cells": n_lt100, "nonfatal_100_999_cells": n_100_999,
    "nonfatal_ge1000_cells": n_ge1000,
    "eligible_cells": len(elig), "suppressed_cells": len(cells) - len(elig),
    "eligible_fatal_captured_pct": round(100 * elig_f / tot_f, 2),
    "eligible_nonfatal_captured_pct": round(100 * elig_n / tot_n, 2),
    "cells_total_fatal_workers": tot_f, "cells_total_nonfatal_employees": tot_n,
    "per_section": per_section,
    "top_cells": [{
        "section": c["section"], "kind": c["kind"],
        "fatal_workers": c["fatal_workers"], "nonfatal_employees": c["nonfatal_employees"],
        "fatal_share_pct": c["fatal_share_pct"], "eligible_share": c["eligible_share"],
    } for c in cells_sorted[:15]],
    "small_mechanisms_pooled_lt20": [r["kind"] for r in ME["rows"] if r["small_count_fatal_lt20"]],
    "cross_cell_csv": "ridkind_cross_cell_section_kind_pooled.csv",
    "display_merged_csv": "ridkind_cross_cell_display_merged.csv",
}

with open(OUT / "ridkind_cross_cell_section_kind_pooled.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(cells[0].keys()))
    w.writeheader()
    w.writerows(cells)
with open(OUT / "ridkind_cross_cell_display_merged.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(display_rows[0].keys()))
    w.writeheader()
    w.writerows(display_rows)

# ---------- assemble results ----------
results = {
    "meta": {
        "project": "round-015 候选 1 英国 HSE RIDDOR 致命与非致命工伤的行业与事故机制错位及致死性梯度",
        "stage": "阶段 2 主分析",
        "data_sources": "HSE RIDKIND (Table 1 fatal, Table 2 non-fatal, published 2026-11-19) and RIDIND (Table 1 fatal rates, Table 3 non-fatal rates), cached 2026-12-26",
        "years_all": ALL_12_YEARS,
        "years_main": MAIN_YEARS,
        "years_excl_pandemic": EXCL_PANDEMIC_YEARS,
        "pandemic_years": PANDEMIC_YEARS,
        "main_metrics": {
            "fatal_share": "100 * fatal workers / (fatal workers + non-fatal employees), Wilson 95% CI",
            "pct_of_fatal": "fatal workers share of all fatal workers in the same unit set",
            "pct_of_nonfatal": "non-fatal employees share of all non-fatal employees in the same unit set",
            "mismatch_pp": "pct_of_fatal - pct_of_nonfatal",
            "burden_mismatch_index_pp": "0.5 * sum_i |pct_of_fatal_i - pct_of_nonfatal_i|, percentage points",
            "spearman": "Spearman rank correlation between pct_of_fatal and pct_of_nonfatal across units",
            "note": "Reported-case fatal share is not an individual case-fatality probability. All metrics are descriptive.",
        },
    },
    "main_pooled_2014_15_to_2024_25": {
        "years_main": MAIN_YEARS,
        "fatal_workers": 1497, "fatal_employees": 1015, "fatal_self_employed": 482,
        "nonfatal_employees": 720618,
        "fatal_share_pct": ME["totals"]["fatal_share_pct"],
        "fatal_share_ci95": ME["totals"]["fatal_share_ci95"],
        "fatal_share_employee_pct": ME["totals"]["fatal_share_employee_pct"],
        "one_death_per_reported_injuries": ME["totals"]["one_death_per_reported_injuries"],
    },
    "pooled_mechanism_main": ME,
    "pooled_industry_main": IND,
    "burden_mismatch": bmi_all,
    "employee_only_sensitivity": {
        "definition": "Fatal counts restricted to employees (excludes self-employed); non-fatal employees unchanged.",
        "pooled_mechanism": ME_EMP,
        "pooled_industry": IND_EMP,
        "bmi_mechanism": bmi(ME_EMP["rows"]),
        "bmi_industry": bmi(IND_EMP["rows"]),
        "mechanism_share_delta_vs_main": emp_mech_delta,
        "industry_share_delta_vs_main": emp_ind_delta,
        "max_abs_mechanism_share_delta_pp": round(max(abs(x["delta_pp"]) for x in emp_mech_delta), 3),
        "max_abs_industry_share_delta_pp": round(max(abs(x["delta_pp"]) for x in emp_ind_delta), 3),
    },
    "include_2025_26p_sensitivity": {
        "years": ALL_12_YEARS,
        "fatal_workers_incl_AU": 1623,
        "fatal_missing_industry_z": 1,
        "fatal_workers_14_sections": 1622,
        "nonfatal_employees": ME_12["totals"]["nonfatal_employees"],
        "fatal_share_pct": round(100 * 1623 / (1623 + ME_12["totals"]["nonfatal_employees"]), 3),
        "fatal_share_ci95": [round(wilson(1623, 1623 + ME_12["totals"]["nonfatal_employees"])[0], 3),
                             round(wilson(1623, 1623 + ME_12["totals"]["nonfatal_employees"])[1], 3)],
        "pooled_mechanism": ME_12,
        "pooled_industry": IND_12,
        "bmi_mechanism": bmi(ME_12["rows"]),
        "bmi_industry": bmi(IND_12["rows"]),
        "mechanism_pct_of_fatal_delta_vs_main": inc_mech_delta,
        "industry_pct_of_fatal_delta_vs_main": inc_ind_delta,
        "max_abs_mechanism_share_delta_pp": round(max(abs(x["delta_pp"]) for x in inc_mech_delta), 2),
        "max_abs_industry_share_delta_pp": round(max(abs(x["delta_pp"]) for x in inc_ind_delta), 2),
    },
    "exclude_pandemic_sensitivity": {
        "years": EXCL_PANDEMIC_YEARS,
        "fatal_workers": ME_NP["totals"]["fatal_workers"],
        "nonfatal_employees": ME_NP["totals"]["nonfatal_employees"],
        "fatal_share_pct": ME_NP["totals"]["fatal_share_pct"],
        "fatal_share_ci95": ME_NP["totals"]["fatal_share_ci95"],
        "pooled_mechanism": ME_NP,
        "pooled_industry": IND_NP,
        "bmi_mechanism": bmi(ME_NP["rows"]),
        "bmi_industry": bmi(IND_NP["rows"]),
        "mechanism_pct_of_fatal_delta_vs_main": np_mech_delta,
        "industry_pct_of_fatal_delta_vs_main": np_ind_delta,
        "max_abs_mechanism_share_delta_pp": round(max(abs(x["delta_pp"]) for x in np_mech_delta), 2),
        "max_abs_industry_share_delta_pp": round(max(abs(x["delta_pp"]) for x in np_ind_delta), 2),
    },
    "annual": {
        "year_totals": annual_totals,
        "mechanism_fatal_share_pct_by_year": mech_annual,
        "industry_fatal_share_pct_by_year": ind_annual,
    },
    "change": {
        "2014_15_to_2024_25": change_between("2014/15", "2024/25"),
        "2014_15_to_2025_26p": change_between("2014/15", "2025/26"),
    },
    "shift_share_2014_15_to_2024_25": {
        "industry": shift_share("industry"),
        "mechanism": shift_share("mechanism"),
        "formula": "F = sum_i N_i * r_i, r_i = F_i / N_i; delta_F = sum_i dN_i*r_i1 + sum_i N_i1*dr_i + sum_i dN_i*dr_i",
        "note": "Descriptive composition decomposition of reported cases; non-fatal reporting varies by industry, not causal.",
    },
    "ridind_external": rid_ex,
    "lfs_cross_source": {
        "source": "Eurostat Labour Force Survey ad hoc module hsw_ac1/hsw_ac8/hsw_ac11 (updated 2024-01-03), percentage of employed persons reporting an accident at work in the past 12 months (PC_EMP_PREEMP_M12), sex T, age 15-64",
        "uk_lfs_self_reported_pct": {"2007": uk_lfs["2007"]["value"], "2013": uk_lfs["2013"]["value"], "2020": uk_lfs["2020"]["value"]},
        "uk_lfs_status": {"2007": uk_lfs["2007"]["status"], "2013": uk_lfs["2013"]["status"], "2020": uk_lfs["2020"]["status"]},
        "eu27_lfs_self_reported_pct": {"2007": eu_lfs["2007"]["value"], "2013": eu_lfs["2013"]["value"], "2020": eu_lfs["2020"]["value"]},
        "eu27_2020_by_education_pct": {k: v["value"] for k, v in lfs["eu27_2020_by_education"].items()},
        "eu27_2020_by_status_pct": {k: v["value"] for k, v in lfs["eu27_2020_by_status"].items()},
        "uk_riddor_nonfatal_by_year": riddor_rate,
        "ratio_riddor_pct_to_lfs_pct": ratios,
        "interpretation": "LFS is a self-reported 12-month recall measure covering all employed persons. RIDDOR non-fatal covers reportable injuries with at least 7 days absence or specified injuries. RIDDOR reported rates are about one-tenth of LFS self-reported prevalence. The contrast gives scale context on under-reporting and definitional differences, not a validation.",
    },
    "cross_cell_min_count": cross,
}

(OUT / "results_stage2.json").write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")

# ---------- markdown result summary generated from results ----------
def f3(x):
    return "NA" if x is None else f"{x:.3f}"


lines = []
lines.append("# 阶段 2 结果 · round-015 候选 1（英国 HSE RIDDOR 致命与非致命工伤行业与事故机制错位及致死性梯度）")
lines.append("")
lines.append("数据来源：HSE RIDKIND（Table 1 致命、Table 2 非致命，2026-11-19 发布，2026-12-26 本地缓存）与 RIDIND（Table 1 致命率、Table 3 非致死率）。全部结果为报告口径的描述性统计，不做因果推断。报告口径致死份额不是个体条件死亡概率。")
lines.append("")
lines.append("## 1. 主样本")
lines.append("")
lines.append(f"主分析为 2014/15 至 2024/25 共 11 个年度，剔除 2025/26p 临时值。全部行业（A-U）合计致命 1,497 人（雇员 1,015、自雇 482），非致死雇员 720,618 人，报告口径致死份额 {f3(ME['totals']['fatal_share_pct'])}%（95% CI {ME['totals']['fatal_share_ci95'][0]:.3f} 至 {ME['totals']['fatal_share_ci95'][1]:.3f}），约每 {ME['totals']['one_death_per_reported_injuries']:.1f} 例报告伤害对应 1 例死亡。雇员口径致死份额 {f3(ME['totals']['fatal_share_employee_pct'])}%。")
lines.append("")
lines.append("## 2. 事故机制维度（2014/15–2024/25 汇总，16 类）")
lines.append("")
lines.append("| 机制 | 致命 | 非致死 | 致死份额% | 95% CI | 占致命% | 占非致死% | 错位pp |")
lines.append("|---|---:|---:|---:|---|---:|---:|---:|")
for r in ME["rows"]:
    lines.append(f"| {r['kind']} | {r['fatal_workers']} | {r['nonfatal_employees']} | {r['fatal_share_pct']} | {r['fatal_share_ci95'][0]:.2f}–{r['fatal_share_ci95'][1]:.2f} | {r['pct_of_fatal']} | {r['pct_of_nonfatal']} | {r['mismatch_pp']} |")
lines.append("")
lines.append(f"机制维度的负担错位指数 BMI 为 {bmi_all['mechanism_main']['bmi_pp']} 个百分点，致命份额与非致死份额的 Spearman 秩相关系数 {bmi_all['mechanism_main']['spearman_share_fatal_vs_nonfatal']}。")
_by_share = sorted(ME["rows"], key=lambda x: -x["fatal_share_pct"])
lines.append("")
lines.append("按报告口径致死份额排序最高的四类机制：" + "，".join(f"{r['kind']} {r['fatal_share_pct']}%（{r['fatal_workers']}/{r['fatal_workers'] + r['nonfatal_employees']}）" for r in _by_share[:4]) + "。" + f"致死份额最低的机制为 {_by_share[-1]['kind']} {_by_share[-1]['fatal_share_pct']}%。")
lines.append("")
lines.append("## 3. 行业维度（2014/15–2024/25 汇总，14 个 SIC 主行业）")
lines.append("")
lines.append("| 行业 | 名称 | 致命 | 非致死 | 致死份额% | 95% CI | 占致命% | 占非致死% | 错位pp |")
lines.append("|---|---|---:|---:|---:|---|---:|---:|---:|")
for r in IND["rows"]:
    lines.append(f"| {r['section']} | {r['section_name']} | {r['fatal_workers']} | {r['nonfatal_employees']} | {r['fatal_share_pct']} | {r['fatal_share_ci95'][0]:.2f}–{r['fatal_share_ci95'][1]:.2f} | {r['pct_of_fatal']} | {r['pct_of_nonfatal']} | {r['mismatch_pp']} |")
lines.append("")
lines.append(f"行业维度的负担错位指数 BMI 为 {bmi_all['industry_main']['bmi_pp']} 个百分点，致命份额与非致死份额的 Spearman 秩相关系数 {bmi_all['industry_main']['spearman_share_fatal_vs_nonfatal']}。建筑业占致命 28.32% 对非致死 6.66%（差 +21.66 pp），农业 19.51% 对 1.20%（+18.31 pp），卫生与社会工作 0.87% 对 18.32%（−17.45 pp）。")
lines.append("")
lines.append("## 4. 年度变化与 shift-share 分解")
lines.append("")
c1 = results["change"]["2014_15_to_2024_25"]
c2 = results["change"]["2014_15_to_2025_26p"]
lines.append(f"2014/15 至 2024/25 致命由 {c1['fatal_workers']['from']} 人变为 {c1['fatal_workers']['to']} 人（{c1['fatal_workers']['pct']}%），非致死由 {c1['nonfatal_employees']['from']} 人变为 {c1['nonfatal_employees']['to']} 人（{c1['nonfatal_employees']['pct']}%），致死份额由 {c1['fatal_share_pct']['from']}% 变为 {c1['fatal_share_pct']['to']}%（{c1['fatal_share_pct']['change_pp']} 个百分点）。含 2025/26p 时致命 {c2['fatal_workers']['to']} 人（{c2['fatal_workers']['pct']}%），非致死 {c2['nonfatal_employees']['to']} 人（{c2['nonfatal_employees']['pct']}%）。")
s1 = results["shift_share_2014_15_to_2024_25"]["industry"]
s2 = results["shift_share_2014_15_to_2024_25"]["mechanism"]
lines.append("")
lines.append(f"行业层 shift-share 分解：Δ致命 = {s1['total_delta_fatal']}，非致死计数效应 {s1['nonfatal_change_effect']}，致死比效应 {s1['lethality_change_effect']}，交互项 {s1['interaction_effect']}。机制层：Δ致命 = {s2['total_delta_fatal']}，非致死计数效应 {s2['nonfatal_change_effect']}，致死比效应 {s2['lethality_change_effect']}，交互项 {s2['interaction_effect']}。")
lines.append("")
lines.append("## 5. 敏感性分析")
lines.append("")
emp_mech = results["employee_only_sensitivity"]
emax_m = max(emp_mech["mechanism_share_delta_vs_main"], key=lambda x: abs(x["delta_pp"]))
emax_i = max(emp_mech["industry_share_delta_vs_main"], key=lambda x: abs(x["delta_pp"]))
lines.append(f"雇员口径（致命仅计雇员）：合计致命 1,015 人，致死份额 {f3(emp_mech['pooled_mechanism']['totals']['fatal_share_pct'])}%，机制 BMI {emp_mech['bmi_mechanism']['bmi_pp']} 个百分点，行业 BMI {emp_mech['bmi_industry']['bmi_pp']} 个百分点，最大份额变化机制为 {emax_m['kind']}（{emax_m['delta_pp']} 个百分点），行业为 {emax_i['section']}（{emax_i['delta_pp']} 个百分点）。")
inc = results["include_2025_26p_sensitivity"]
lines.append(f"含 2025/26p：合计致命 1,623 人（14 行业合计 1,622，另 1 例行业缺失 Z），非致死 {inc['nonfatal_employees']} 人，致死份额 {inc['fatal_share_pct']}%，机制 BMI {inc['bmi_mechanism']['bmi_pp']} 个百分点，行业 BMI {inc['bmi_industry']['bmi_pp']} 个百分点，最大份额变化机制 {inc['max_abs_mechanism_share_delta_pp']} 个百分点，行业 {inc['max_abs_industry_share_delta_pp']} 个百分点。")
exp = results["exclude_pandemic_sensitivity"]
lines.append(f"剔除 2020/21 与 2021/22 疫情年：{len(exp['years'])} 个年度，合计致命 {exp['fatal_workers']} 人，非致死 {exp['nonfatal_employees']} 人，致死份额 {exp['fatal_share_pct']}%，机制 BMI {exp['bmi_mechanism']['bmi_pp']} 个百分点，行业 BMI {exp['bmi_industry']['bmi_pp']} 个百分点，最大份额变化机制 {exp['max_abs_mechanism_share_delta_pp']} 个百分点，行业 {exp['max_abs_industry_share_delta_pp']} 个百分点。")
lines.append("")
lines.append("## 6. RIDIND 外部率对照")
lines.append("")
for y in ("2014/15", "2024/25"):
    r = rid_ex[y]
    lines.append(f"{y}：全部行业致命率 {r['all_fatal_rate_per_100k_workers']} /10 万工作者，非致死率 {r['all_nonfatal_rate_per_100k_employees']} /10 万雇员，RIDIND 致命数 {r['all_fatal_count_ridind']} 对 RIDKIND {r['all_fatal_count_ridkind']}，非致死数 {r['all_nonfatal_count_ridind']} 对 {r['all_nonfatal_count_ridkind']}。RIDIND 致命率与非致死率 Spearman {r['spearman_ridind_fatal_rate_vs_nonfatal_rate']}，RIDKIND 行业致死份额与 RIDIND 致命率 Spearman {r['spearman_ridkind_fatal_share_vs_ridind_fatal_rate']}。")
lines.append("")
lines.append("## 7. LFS 异源对照")
lines.append("")
lines.append(f"欧洲 LFS 自报过去 12 个月工伤比例（15–64 岁，男女合计）：英国 2007 年 {uk_lfs['2007']['value']}%、2013 年 {uk_lfs['2013']['value']}%、2020 年缺失（{uk_lfs['2020']['status']}），EU27 2007 年 {eu_lfs['2007']['value']}%、2013 年 {eu_lfs['2013']['value']}%、2020 年 {eu_lfs['2020']['value']}%。英国 RIDDOR 非致死报告率：2014/15 年 {riddor_rate['2014/15']['rate_per_100k_employees']}/10 万雇员（{riddor_rate['2014/15']['pct_of_employees']}%），2020/21 年 {riddor_rate['2020/21']['rate_per_100k_employees']}/10 万雇员（{riddor_rate['2020/21']['pct_of_employees']}%），2024/25 年 {riddor_rate['2024/25']['rate_per_100k_employees']}/10 万雇员（{riddor_rate['2024/25']['pct_of_employees']}%）。")
lines.append("")
lines.append(f"RIDDOR 报告率与 LFS 自报比例之比：英国 LFS 2013 对 RIDDOR 2014/15 为 {ratios.get('uk_lfs_2013_vs_riddor_2014_15')}，EU27 LFS 2020 对 RIDDOR 2020/21 为 {ratios.get('eu27_lfs_2020_vs_riddor_2020_21')}，英国 LFS 2013 对 RIDDOR 2024/25 为 {ratios.get('uk_lfs_2013_vs_riddor_2024_25')}，EU27 LFS 2020 对 RIDDOR 2024/25 为 {ratios.get('eu27_lfs_2020_vs_riddor_2024_25')}。RIDDOR 报告率约为 LFS 自报的 7% 至 9%，只作口径与低报量级参照，不作验证。")
lines.append("")
lines.append("## 8. 交叉格最小计数与合并规则")
lines.append("")
cr = cross
lines.append(f"14 个行业 × 16 个机制在 11 个主年度汇总共 {cr['matrix_cells_total']} 个交叉格。致命数为 0 的格 {cr['fatal_zero_cells']} 个，1–4 例 {cr['fatal_1_4_cells']} 个，5–9 例 {cr['fatal_5_9_cells']} 个，≥10 例 {cr['fatal_ge10_cells']} 个。非致死不足 100 的格 {cr['nonfatal_lt100_cells']} 个，100–999 {cr['nonfatal_100_999_cells']} 个，≥1000 的格 {cr['nonfatal_ge1000_cells']} 个。按规则（致命 ≥10 且非致死 ≥1000）可报告致死份额的格 {cr['eligible_cells']} 个，被压制 {cr['suppressed_cells']} 个，覆盖全部致命 {cr['eligible_fatal_captured_pct']}%、非致死 {cr['eligible_nonfatal_captured_pct']}%。每个行业被压制的机制合并为 Other mechanisms (merged below threshold) 一行，详见 ridkind_cross_cell_display_merged.csv 与 ridkind_cross_cell_section_kind_pooled.csv。机制层面汇总 11 年致命不足 20 的机制 {len(cr['small_mechanisms_pooled_lt20'])} 个：{'，'.join(cr['small_mechanisms_pooled_lt20'])}。")
lines.append("")
lines.append("## 9. 口径与局限")
lines.append("")
lines.append("非致死伤害存在明显低报（HSE Note c 估计约一半报告），且行业间报告水平可能不同。致命表含自雇者，非致死表只含雇员，雇员口径敏感性已并列。2025/26p 为临时值，2024/25r 为修订值。2020/21 与 2021/22 受疫情影响，RIDIND 率分母含临时离岗者。卫生与社会工作部门 2015/16 起排除 CQC 注册场所患者与使用者死亡（RIDIND Note 15），该部门致命数年度比较需谨慎。非致死自 2024/25 起排除 ONR 管辖工作场所，致命表运输仓储含铁路致命。")
lines.append("")
lines.append("## 10. 附录 年度汇总（12 个年度）")
lines.append("")
lines.append("| 年度 | 状态 | 致命（工人） | 致死（雇员） | 致命（自雇） | 非致死（雇员） | 致死份额% | 95% CI |")
lines.append("|---|---|---:|---:|---:|---:|---:|---|")
for r in annual_totals:
    lines.append(f"| {r['year']} | {r['year_status']} | {r['fatal_workers']} | {r['fatal_employees']} | {r['fatal_self_employed']} | {r['nonfatal_employees']} | {r['fatal_share_pct']} | {r['fatal_share_ci95'][0]:.3f}–{r['fatal_share_ci95'][1]:.3f} |")
lines.append("")

(OUT / "结果.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("written results_stage2.json", (OUT / "results_stage2.json").stat().st_size, "bytes")
print("written 结果.md", (OUT / "结果.md").stat().st_size, "bytes")
print("main fatal share", ME["totals"]["fatal_share_pct"], "BMI industry", bmi_all["industry_main"]["bmi_pp"], "BMI mech", bmi_all["mechanism_main"]["bmi_pp"])
print("spearman ind", bmi_all["industry_main"]["spearman_share_fatal_vs_nonfatal"], "spearman mech", bmi_all["mechanism_main"]["spearman_share_fatal_vs_nonfatal"])
print("cross eligible", cross["eligible_cells"], "suppressed", cross["suppressed_cells"], "fatal captured", cross["eligible_fatal_captured_pct"])
print("lfs ratios", ratios)
print("ridind spearman", rid_ex["2014/15"]["spearman_ridind_fatal_rate_vs_nonfatal_rate"], rid_ex["2024/25"]["spearman_ridind_fatal_rate_vs_nonfatal_rate"])
