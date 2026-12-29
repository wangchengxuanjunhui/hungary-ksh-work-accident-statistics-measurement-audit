# -*- coding: utf-8 -*-
"""Build figure_sources.json for the round-027 Hungary figures and verify them
against the frozen Stage 2 panels."""
import csv
import hashlib
import json
import os
import sys
from datetime import datetime

from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PIPE = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
S2 = os.path.join(PIPE, "阶段2-B-匈牙利工作事故统计测量审计")
S3 = os.path.join(PIPE, "阶段3-B-匈牙利工作事故统计测量审计")
FIG = os.path.join(S3, "figures")

FIG_FILES = {
    "Figure1": {
        "stem": "Figure1_Hungary_annual_series_breaks",
        "source_csv": "Figure1_source.csv",
        "source_panels": ["annual_ege0042_1990_2025.csv"],
        "panels": "A accidents, B rate and implied denominator, C fatal",
    },
    "Figure2": {
        "stem": "Figure2_Hungary_source_reconciliation_closure",
        "source_csv": "Figure2_source.csv",
        "source_panels": ["reconciliation_ege0042_ege0043.csv", "industry_closure_residuals.csv"],
        "panels": "A accident difference ege0042 - ege0043, B fatal difference, C industry closure residual",
    },
    "Figure3": {
        "stem": "Figure3_Hungary_vs_Eurostat_ESAW",
        "source_csv": "Figure3_source.csv",
        "source_panels": ["external_eurostat_esaw_panel.csv"],
        "panels": "A totals, B percentage difference, C fatal counts",
    },
}


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def file_meta(p):
    im = Image.open(p)
    dpi = im.info.get("dpi", (0, 0))
    return {
        "bytes": os.path.getsize(p),
        "sha256": sha(p),
        "width_px": im.size[0],
        "height_px": im.size[1],
        "dpi": [float(dpi[0]), float(dpi[1])],
        "mode": im.mode,
    }


def main():
    # ------------------------------------------------ build manifest
    figs = {}
    for key, cfg in FIG_FILES.items():
        png = os.path.join(FIG, cfg["stem"] + ".png")
        tif = os.path.join(FIG, cfg["stem"] + ".tif")
        src = os.path.join(FIG, cfg["source_csv"])
        n_rows = sum(1 for _ in open(src, encoding="utf-8")) - 1
        entry = {
            "png": {"file": cfg["stem"] + ".png", **file_meta(png)},
            "tif": {"file": cfg["stem"] + ".tif", **file_meta(tif)},
            "source_csv": cfg["source_csv"],
            "source_csv_bytes": os.path.getsize(src),
            "source_csv_sha256": sha(src),
            "source_csv_rows": n_rows,
            "source_panels": cfg["source_panels"],
            "panels": cfg["panels"],
        }
        figs[key] = entry
    script = os.path.join(HERE, "make_figures_hu.py")
    caps = os.path.join(FIG, "figure_captions.md")
    manifest = {
        "generated_at": datetime.now().strftime("%Y-%m-%d"),
        "dpi": 600,
        "script": "_src/round027_hungary/stage3/make_figures_hu.py",
        "generated_script_sha256": sha(script),
        "source_results": "阶段2-B-匈牙利工作事故统计测量审计/results_stage2.json",
        "source_results_sha256": sha(os.path.join(S2, "results_stage2.json")),
        "captions_file": "figure_captions.md",
        "captions_sha256": sha(caps),
        "captions_bytes": os.path.getsize(caps),
        "figures": figs,
    }
    out = os.path.join(FIG, "figure_sources.json")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
        f.write("\n")

    # ------------------------------------------------ verification checks
    checks = []

    def ck(name, ok, detail=None):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})
        if not ok:
            print("FAIL", name, detail)

    # manifest round trip
    m2 = json.load(open(out, encoding="utf-8"))
    ck("manifest_roundtrip", m2 == manifest)
    ck("captions_exist", os.path.exists(caps), os.path.getsize(caps))
    ck("source_results_sha", manifest["source_results_sha256"] == sha(os.path.join(S2, "results_stage2.json")))

    # figure files
    exp_dims = {"Figure1": 5520, "Figure2": 4920, "Figure3": 5280}
    for key, cfg in FIG_FILES.items():
        e = m2["figures"][key]
        for kind in ("png", "tif"):
            p = os.path.join(FIG, e[kind]["file"])
            ck(f"{key}_{kind}_exists", os.path.exists(p))
            ck(f"{key}_{kind}_width_4016", e[kind]["width_px"] == 4016, e[kind]["width_px"])
            ck(f"{key}_{kind}_height", e[kind]["height_px"] == exp_dims[key], e[kind]["height_px"])
            ck(f"{key}_{kind}_dpi_600", abs(e[kind]["dpi"][0] - 600) < 0.01 and abs(e[kind]["dpi"][1] - 600) < 0.01,
               e[kind]["dpi"])
            ck(f"{key}_{kind}_rgb", e[kind]["mode"] == "RGB", e[kind]["mode"])
            ck(f"{key}_{kind}_sha256", e[kind]["sha256"] == sha(p))
        ck(f"{key}_png_tif_dims_equal",
           (e["png"]["width_px"], e["png"]["height_px"]) == (e["tif"]["width_px"], e["tif"]["height_px"]))
        # TIFF compression LZW
        im = Image.open(os.path.join(FIG, e["tif"]["file"]))
        ck(f"{key}_tif_lzw", im.info.get("compression") == "tiff_lzw", im.info.get("compression"))
        ck(f"{key}_source_csv_sha", e["source_csv_sha256"] == sha(os.path.join(FIG, cfg["source_csv"])))

    # ------------------------- numeric checks against frozen Stage 2 panels
    with open(os.path.join(S2, "annual_ege0042_1990_2025.csv"), encoding="utf-8-sig") as f:
        annual = list(csv.DictReader(f))
    with open(os.path.join(S2, "reconciliation_ege0042_ege0043.csv"), encoding="utf-8-sig") as f:
        recon = list(csv.DictReader(f))
    with open(os.path.join(S2, "external_eurostat_esaw_panel.csv"), encoding="utf-8-sig") as f:
        esaw = list(csv.DictReader(f))

    # Figure 1 source CSV == annual panel values
    with open(os.path.join(FIG, "Figure1_source.csv"), encoding="utf-8") as f:
        f1 = list(csv.DictReader(f))
    ck("fig1_rows", len(f1) == 36 * 4, len(f1))
    a_by_year = {int(r["year"]): r for r in annual}
    for r in f1:
        y = int(r["year"])
        a = a_by_year[y]
        col = {"accidents_total": "accidents_total", "rate_per_1000": "rate_per_1000",
               "implied_denominator": "implied_denominator", "fatal_work": "fatal_work"}[r["series"]]
        ck(f"fig1_{r['panel']}_{y}_{r['series']}", str(a[col]) == str(r["value"]),
           (r["value"], a[col]))
    ck("fig1_1990_acc_88684", a_by_year[1990]["accidents_total"] == "88684")
    ck("fig1_2025_acc_21235", a_by_year[2025]["accidents_total"] == "21235")
    ck("fig1_2012_acc_17164", a_by_year[2012]["accidents_total"] == "17164")
    ck("fig1_2019_acc_24055", a_by_year[2019]["accidents_total"] == "24055")
    ck("fig1_1993_94_rate", (a_by_year[1993]["rate_per_1000"], a_by_year[1994]["rate_per_1000"]) == ("30.6", "11.8"))
    ck("fig1_1993_94_denom",
       (a_by_year[1993]["implied_denominator"], a_by_year[1994]["implied_denominator"]) == ("1652092", "3043983"))
    ck("fig1_1990_fatal_428", a_by_year[1990]["fatal_work"] == "428")
    ck("fig1_2025_fatal_70", a_by_year[2025]["fatal_work"] == "70")
    ck("fig1_2015_fatal_86", a_by_year[2015]["fatal_work"] == "86")
    ck("fig1_2023_fatal_62", a_by_year[2023]["fatal_work"] == "62")
    fatal_2011_2025 = {y: int(r["fatal_work"]) for y, r in a_by_year.items() if 2011 <= y <= 2025}
    ck("fig1_2015_is_max_2011_2025", max(fatal_2011_2025, key=fatal_2011_2025.get) == 2015
       and max(fatal_2011_2025.values()) == 86)
    ck("fig1_2023_is_series_min", min((int(r["fatal_work"]) for r in a_by_year.values())) == 62)
    ck("fig1_2025_prelim", a_by_year[2025]["preliminary_flag"] == "1")
    ck("fig1_rate_breaks", [y for y, r in a_by_year.items() if r["rate_break_before"] == "1"] == [1994, 2009, 2025])

    # Figure 2 source CSV == recon panel values
    with open(os.path.join(FIG, "Figure2_source.csv"), encoding="utf-8") as f:
        f2 = list(csv.DictReader(f))
    ck("fig2_rows", len(f2) == 16, len(f2))
    for r, src in zip(f2, recon):
        ck(f"fig2_{r['year']}_diff", str(r["panel_A_diff_ege0042_minus_ege0043"]) == src["diff_42_minus_43"])
        ck(f"fig2_{r['year']}_fatal", str(r["panel_B_fatal_diff"]) == src["fatal_diff_42_minus_43"])
        ck(f"fig2_{r['year']}_gap", str(r["panel_C_industry_closure_gap"]) == src["closure_gap"])
    d = {int(r["year"]): int(r["diff_42_minus_43"]) for r in recon}
    fd = {int(r["year"]): int(r["fatal_diff_42_minus_43"]) for r in recon}
    g = {int(r["year"]): int(r["closure_gap"]) for r in recon}
    ck("fig2_diff_2010_2024_all_nonzero", all(d[y] != 0 for y in range(2010, 2025)))
    ck("fig2_diff_2025_zero", d[2025] == 0)
    ck("fig2_diff_max_233_2015", max(d.values()) == 233 and [y for y, v in d.items() if v == 233] == [2015])
    ck("fig2_diff_min_minus33_2023", min(d.values()) == -33 and [y for y, v in d.items() if v == -33] == [2023])
    ck("fig2_diff_2024_15", d[2024] == 15)
    nz_fatal = {y: v for y, v in fd.items() if v != 0}
    ck("fig2_fatal_nine_nonzero", len(nz_fatal) == 9, nz_fatal)
    ck("fig2_fatal_peak_21_2013", nz_fatal.get(2013) == 21)
    ck("fig2_fatal_min_minus7_2022", nz_fatal.get(2022) == -7)
    nz_gap = {y: v for y, v in g.items() if v != 0}
    ck("fig2_gap_seven_nonzero", len(nz_gap) == 7, nz_gap)
    ck("fig2_gap_min_minus6_2015", min(g.values()) == -6 and [y for y, v in g.items() if v == -6] == [2015])

    # Figure 3 source CSV == esaw panel values
    with open(os.path.join(FIG, "Figure3_source.csv"), encoding="utf-8") as f:
        f3 = list(csv.DictReader(f))
    ck("fig3_rows", len(f3) == 15, len(f3))
    for r, src in zip(f3, esaw):
        ck(f"fig3_{r['year']}_eu_total", str(r["panel_A_eurostat_total"]) == src["eurostat_total_n4"])
        ck(f"fig3_{r['year']}_e43_total", str(r["panel_A_ege0043_total"]) == src["ege0043_accidents"])
        ck(f"fig3_{r['year']}_pct", str(r["panel_B_pct_diff"]) == src["pct_diff"])
        ck(f"fig3_{r['year']}_class", r["panel_B_match_class"] == src["match_class"])
        ck(f"fig3_{r['year']}_eu_fatal", str(r["panel_C_eurostat_fatal"]) == src["eurostat_fatal_n2"])
        ck(f"fig3_{r['year']}_e43_fatal", str(r["panel_C_ege0043_fatal"]) == src["ege0043_fatal"])
    match = [int(r["year"]) for r in esaw if r["match_class"] == "exact_match_eurostat_total"]
    mismatch = [int(r["year"]) for r in esaw if r["match_class"] == "mismatch"]
    nf = [int(r["year"]) for r in esaw if r["match_class"] == "equals_eurostat_nonfatal_only"]
    pct = {int(r["year"]): float(r["pct_diff"]) for r in esaw}
    ck("fig3_match_years", match == [2011, 2014, 2015, 2018, 2019], match)
    ck("fig3_nonfatal_only_2010", nf == [2010], nf)
    ck("fig3_mismatch_years", mismatch == [2012, 2013, 2016, 2017, 2020, 2021, 2022, 2023, 2024], mismatch)
    ck("fig3_min_pct_2024", min(pct.values()) == -23.01 and [y for y, v in pct.items() if v == -23.01] == [2024])
    ck("fig3_minus906_years", [y for y, v in pct.items() if v == -9.06] == [2013, 2017, 2021])
    e43f = {int(r["year"]): int(r["ege0043_fatal"]) for r in esaw}
    euf = {int(r["year"]): int(r["eurostat_fatal_n2"]) for r in esaw}
    ck("fig3_fatal_mismatch_only_2022",
       [y for y in e43f if e43f[y] != euf[y]] == [2022] and (e43f[2022], euf[2022]) == (75, 70))

    failed = [c for c in checks if not c["ok"]]
    result = {
        "n_checks": len(checks),
        "n_failed": len(failed),
        "all_pass": len(failed) == 0,
        "failed": failed,
        "checks": checks,
    }
    rout = os.path.join(FIG, "verify_figures_hu_result.json")
    with open(rout, "w", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"checks={len(checks)} failed={len(failed)} all_pass={result['all_pass']}")
    print("figure_sources.json sha256", sha(out), os.path.getsize(out))
    return 0 if result["all_pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
