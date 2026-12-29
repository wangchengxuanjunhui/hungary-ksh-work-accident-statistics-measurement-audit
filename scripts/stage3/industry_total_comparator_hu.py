# -*- coding: utf-8 -*-
"""Like-for-like industry-level comparison: ege0043 industry accident counts versus
Eurostat total accidents (hsw_n2_01 non-fatal + hsw_n2_02 fatal) by NACE section.

Addresses Gate B v2 P1-1: the earlier stage 2 industry median compared ege0043
totals (which include fatal accidents) with Eurostat non-fatal counts only.
Reads the frozen JSON-stat files and the frozen ege0043 long panel, checks
internal consistency by industry, and writes results to the stage 3 directory."""
import csv
import hashlib
import json
import statistics
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
S2 = ROOT / "论文流水线" / "阶段2-B-匈牙利工作事故统计测量审计"
S3 = ROOT / "论文流水线" / "阶段3-B-匈牙利工作事故统计测量审计"
CACHE = S2 / "_cache"
OUT = Path(__file__).resolve().parent


def decode_jsonstat(path):
    d = json.loads(path.read_text(encoding="utf-8"))
    ids = d["id"]
    sizes = d["size"]
    dims = d["dimension"]
    cat = {k: {pos: code for code, pos in dims[k]["category"]["index"].items()} for k in ids}
    out = {}
    for flat_s, val in d["value"].items():
        flat = int(flat_s)
        coords = []
        rem = flat
        for s in reversed(sizes):
            coords.append(rem % s)
            rem //= s
        coords = list(reversed(coords))
        codes = tuple(cat[ids[i]][coords[i]] for i in range(len(ids)))
        out[tuple(zip(ids, codes))] = val
    return out


def get(d, **kw):
    return d.get(tuple((k, v) for k, v in kw.items()))


def main():
    n1 = decode_jsonstat(CACHE / "eurostat_hsw_n2_01.json")
    n2 = decode_jsonstat(CACHE / "eurostat_hsw_n2_02.json")
    n4 = decode_jsonstat(CACHE / "eurostat_hsw_n2_04.json")
    codes = list("ABCDEFGHIJKLMNOPQRS")
    checks = []

    def ck(name, cond, detail=""):
        checks.append({"name": name, "ok": bool(cond), "detail": detail})

    # internal consistency by industry for 2008-2024
    bad_tot = 0
    bad_fat = 0
    for y in range(2008, 2025):
        for c in codes + ["TOTAL"]:
            v1 = get(n1, freq="A", unit="NR", nace_r2=c, sex="T", geo="HU", time=str(y))
            v2 = get(n2, freq="A", unit="NR", nace_r2=c, geo="HU", time=str(y))
            v4 = get(n4, freq="A", nace_r2=c, severity="TOTAL", unit="NR", geo="HU", time=str(y))
            vf = get(n4, freq="A", nace_r2=c, severity="FAT", unit="NR", geo="HU", time=str(y))
            if v1 is None or v2 is None or v4 is None:
                continue
            if v4 != v1 + v2:
                bad_tot += 1
            if v2 != vf:
                bad_fat += 1
    ck("n4_total_equals_n1_plus_n2_all_industries_17y", bad_tot == 0, bad_tot)
    ck("n2_fatal_equals_n4_FAT_all_industries_17y", bad_fat == 0, bad_fat)

    rows = list(csv.DictReader(open(S2 / "annual_ege0043_sector_long.csv", encoding="utf-8-sig")))
    acc = {(r["sector_code"], int(r["year"])): int(r["value"]) for r in rows if r["block"] == "accidents"}
    result = {}
    for y in range(2010, 2025):
        pcts = []
        nz = pos = neg = 0
        per_industry = {}
        for c in codes:
            e = acc[(c, y)]
            v1 = get(n1, freq="A", unit="NR", nace_r2=c, sex="T", geo="HU", time=str(y))
            v2 = get(n2, freq="A", unit="NR", nace_r2=c, geo="HU", time=str(y))
            tot = v1 + v2
            d = e - tot
            pct = round(d / tot * 100, 2) if tot else None
            per_industry[c] = {"ege0043": e, "eurostat_total": tot, "diff": d, "pct": pct}
            if d != 0:
                nz += 1
            if d > 0:
                pos += 1
            if d < 0:
                neg += 1
            if pct is not None:
                pcts.append(pct)
        result[str(y)] = {
            "n": len(pcts), "nonzero": nz, "pos": pos, "neg": neg,
            "median_pct": round(statistics.median(pcts), 2) if pcts else None,
            "min_pct": round(min(pcts), 2) if pcts else None,
            "max_pct": round(max(pcts), 2) if pcts else None,
            "industries": per_industry,
        }
        print(y, {k: result[str(y)][k] for k in ["n", "nonzero", "pos", "neg", "median_pct", "min_pct", "max_pct"]})

    # assertions on the 9 mismatch years and 5 match years
    mismatch = [2012, 2013, 2016, 2017, 2020, 2021, 2022, 2023, 2024]
    match = [2011, 2014, 2015, 2018, 2019]
    for y in mismatch:
        r = result[str(y)]
        ck("mismatch_all19_negative_" + str(y), r["n"] == 19 and r["neg"] == 19 and r["nonzero"] == 19 and r["max_pct"] < 0)
    for y in match:
        r = result[str(y)]
        ck("match_zero_" + str(y), r["n"] == 19 and r["nonzero"] == 0 and r["median_pct"] == 0.0)
    r2010 = result["2010"]
    ck("y2010_14_negative_median_-0.23", r2010["n"] == 19 and r2010["neg"] == 14 and r2010["nonzero"] == 14
       and r2010["median_pct"] == -0.23 and r2010["min_pct"] == -2.44 and r2010["max_pct"] == 0.0)
    ck("mismatch_medians_expected",
       [result[str(y)]["median_pct"] for y in mismatch] == [-16.65, -9.07, -16.66, -9.05, -16.67, -9.06, -16.61, -16.63, -23.03])
    ck("match_medians_0", all(result[str(y)]["median_pct"] == 0.0 for y in match))

    n_fail = sum(1 for c in checks if not c["ok"])
    out = {
        "generated_at": "2026-12-29",
        "task": "round-027 Hungary like-for-like industry comparison vs Eurostat total (Gate B v2 P1-1 fix)",
        "source_files": {
            "eurostat_hsw_n2_01": hashlib.sha256((CACHE / "eurostat_hsw_n2_01.json").read_bytes()).hexdigest(),
            "eurostat_hsw_n2_02": hashlib.sha256((CACHE / "eurostat_hsw_n2_02.json").read_bytes()).hexdigest(),
            "eurostat_hsw_n2_04": hashlib.sha256((CACHE / "eurostat_hsw_n2_04.json").read_bytes()).hexdigest(),
            "annual_ege0043_sector_long": hashlib.sha256((S2 / "annual_ege0043_sector_long.csv").read_bytes()).hexdigest(),
        },
        "checks": checks,
        "n_checks": len(checks),
        "n_failed": n_fail,
        "all_pass": n_fail == 0,
        "by_year": result,
    }
    (S3 / "industry_total_comparator_result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2),
                                                              encoding="utf-8")
    (OUT / "industry_total_comparator_result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2),
                                                               encoding="utf-8")
    print("checks:", len(checks), "failed:", n_fail,
          "sha256", hashlib.sha256((S3 / "industry_total_comparator_result.json").read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
