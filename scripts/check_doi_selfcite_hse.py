# -*- coding: utf-8 -*-
"""Check target-journal self-citation DOIs via doi.org handle API.
Target journal: 安全与环境工程 (Safety and Environmental Engineering).
Run: python check_doi_selfcite_hse.py
"""
import json
import sys
import urllib.request
import urllib.error

DOIS = {
    "liyue2021": "10.13578/j.cnki.issn.1671-1556.20201166",
    "jinlianghai2024": "10.13578/j.cnki.issn.1671-1556.20221671",
    "zhonghuayu2024": "10.13578/j.cnki.issn.1671-1556.20230427",
}


def check(doi):
    url = "https://doi.org/api/handles/" + doi
    out = {"doi": doi, "url": url}
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "dsh-paper-pipeline-selfcite-check/1.0"})
        with urllib.request.urlopen(req, timeout=30) as r:
            body = r.read().decode("utf-8", errors="replace")
            data = json.loads(body)
            out["http_status"] = r.status
            out["responseCode"] = data.get("responseCode")
            vals = data.get("values", [])
            urls = []
            for v in vals:
                if v.get("type") == "URL":
                    urls.append(v.get("data", {}).get("value"))
            out["handle_urls"] = urls
    except urllib.error.HTTPError as e:
        out["http_status"] = e.code
        out["error"] = "HTTPError"
    except Exception as e:  # noqa: BLE001
        out["error"] = repr(e)
    return out


def main():
    res = {k: check(v) for k, v in DOIS.items()}
    out_path = r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round015_hse_mech\selfcite_hse_doi_check.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    for k, v in res.items():
        print(k, v.get("doi"), "HTTP", v.get("http_status"), "responseCode", v.get("responseCode"), v.get("handle_urls") or v.get("error"))
    sys.exit(0)


if __name__ == "__main__":
    main()
