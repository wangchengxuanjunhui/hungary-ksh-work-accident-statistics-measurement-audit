# -*- coding: utf-8 -*-
"""Recompute industry-level ege0043 vs Eurostat TOTAL (non-fatal + fatal) differences
from the frozen JSON-stat Eurostat files, and verify internal consistency by industry."""
import csv
import json
import statistics
from pathlib import Path

S2 = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段2-B-匈牙利工作事故统计测量审计")
CACHE = S2 / "_cache"


def decode_jsonstat(path):
    d = json.loads(path.read_text(encoding="utf-8"))
    ids = d["id"]
    sizes = d["size"]
    dims = d["dimension"]
    cat_index = {k: {pos: code for code, pos in dims[k]["category"]["index"].items()} for k in ids}
    values = d["value"]
    out = {}
    for flat_s, val in values.items():
        flat = int(flat_s)
        coords = []
        rem = flat
        for s in reversed(sizes):
            coords.append(rem % s)
            rem //= s
        coords = list(reversed(coords))
        codes = tuple(cat_index[ids[i]][coords[i]] for i in range(len(ids)))
        out[tuple(zip(ids, codes))] = val
    return out


def get(d, **kw):
    key = tuple((k, v) for k, v in kw.items())
    # order must follow ids
    return d.get(key)


def main():
    n1 = decode_jsonstat(CACHE / "eurostat_hsw_n2_01.json")
    n2 = decode_jsonstat(CACHE / "eurostat_hsw_n2_02.json")
    n4 = decode_jsonstat(CACHE / "eurostat_hsw_n2_04.json")
    # quick sanity
    for y in [2010, 2012, 2024]:
        print(y, "n1 TOTAL", get(n1, freq="A", unit="NR", nace_r2="TOTAL", sex="T", geo="HU", time=str(y)),
              "n2 TOTAL", get(n2, freq="A", unit="NR", nace_r2="TOTAL", geo="HU", time=str(y)),
              "n4 TOTAL", get(n4, freq="A", nace_r2="TOTAL", severity="TOTAL", unit="NR", geo="HU", time=str(y)))
    # by industry check n4 TOTAL == n1 + n2
    codes = list("ABCDEFGHIJKLMNOPQRS")
    bad = 0
    for y in range(2008, 2025):
        for c in codes + ["TOTAL"]:
            v1 = get(n1, freq="A", unit="NR", nace_r2=c, sex="T", geo="HU", time=str(y))
            v2 = get(n2, freq="A", unit="NR", nace_r2=c, geo="HU", time=str(y))
            v4 = get(n4, freq="A", nace_r2=c, severity="TOTAL", unit="NR", geo="HU", time=str(y))
            if v1 is None or v2 is None:
                continue
            if v4 != v1 + v2:
                bad += 1
                if bad <= 5:
                    print("MISMATCH n4 total", y, c, v1, v2, v4)
    print("n4 total == n1+n2 mismatches:", bad)
    # check n2 == n4 FAT perhaps
    bad2 = 0
    for y in range(2008, 2025):
        for c in codes + ["TOTAL"]:
            v2 = get(n2, freq="A", unit="NR", nace_r2=c, geo="HU", time=str(y))
            vf = get(n4, freq="A", nace_r2=c, severity="FAT", unit="NR", geo="HU", time=str(y))
            if v2 is None or vf is None:
                continue
            if v2 != vf:
                bad2 += 1
    print("n2 fatal == n4 FAT mismatches:", bad2)

    rows = list(csv.DictReader(open(S2 / "annual_ege0043_sector_long.csv", encoding="utf-8-sig")))
    acc = {(r["sector_code"], int(r["year"])): int(r["value"]) for r in rows if r["block"] == "accidents"}
    result = {}
    for y in range(2010, 2025):
        pcts = []
        nz = pos = neg = 0
        for c in codes:
            e = acc[(c, y)]
            v1 = get(n1, freq="A", unit="NR", nace_r2=c, sex="T", geo="HU", time=str(y))
            v2 = get(n2, freq="A", unit="NR", nace_r2=c, geo="HU", time=str(y))
            if v1 is None or v2 is None:
                print("missing", y, c, v1, v2)
                continue
            tot = v1 + v2
            d = e - tot
            if d != 0:
                nz += 1
            if d > 0:
                pos += 1
            if d < 0:
                neg += 1
            pcts.append(d / tot * 100 if tot else None)
        valid = [p for p in pcts if p is not None]
        result[y] = {
            "n": len(valid), "nonzero": nz, "pos": pos, "neg": neg,
            "median": round(statistics.median(valid), 2) if valid else None,
            "min": round(min(valid), 2) if valid else None,
            "max": round(max(valid), 2) if valid else None,
        }
        print(y, result[y])
    (Path(__file__).resolve().parent / "industry_total_comparator_result.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
