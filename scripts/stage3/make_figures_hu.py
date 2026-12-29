# -*- coding: utf-8 -*-
"""Generate the three 600-dpi manuscript figures for the round-027 Hungary
work accident statistics measurement audit.

Inputs are the frozen Stage 2 panels in 阶段2-B-匈牙利工作事故统计测量审计.
Outputs go to 阶段3-B-匈牙利工作事故统计测量审计/figures/:
  Figure{1,2,3}_*.png/.tif, Figure{1,2,3}_source.csv, figure_captions.md,
  figure_sources.json.
"""
import csv
import hashlib
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PIPE = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
S2 = os.path.join(PIPE, "阶段2-B-匈牙利工作事故统计测量审计")
S3 = os.path.join(PIPE, "阶段3-B-匈牙利工作事故统计测量审计")
FIG = os.path.join(S3, "figures")
os.makedirs(FIG, exist_ok=True)

W = 4016.0 / 600.0  # 6.6933 in -> 4016 px at 600 dpi


def rd(name):
    with open(os.path.join(S2, name), encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


annual = rd("annual_ege0042_1990_2025.csv")
recon = rd("reconciliation_ege0042_ege0043.csv")
closure = rd("industry_closure_residuals.csv")
esaw = rd("external_eurostat_esaw_panel.csv")

years = [int(r["year"]) for r in annual]
acc = [int(r["accidents_total"]) for r in annual]
rate = [float(r["rate_per_1000"]) for r in annual]
fatal = [int(r["fatal_work"]) for r in annual]
denom = [int(r["implied_denominator"]) for r in annual]
rate_break = [int(r["rate_break_before"]) for r in annual]
prelim = [int(r["preliminary_flag"]) for r in annual]

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 8.0,
    "axes.titlesize": 8.8,
    "axes.labelsize": 8.0,
    "xtick.labelsize": 7.2,
    "ytick.labelsize": 7.2,
    "legend.fontsize": 7.0,
    "axes.linewidth": 0.8,
    "savefig.dpi": 600,
    "figure.dpi": 600,
})

C_ACC = "#1F4E79"
C_RATE = "#0072B2"
C_DEN = "#D55E00"
C_FAT = "#7A3B2E"
C_POS = "#0072B2"
C_NEG = "#D55E00"
C_ZERO = "#999999"
C_MATCH = "#009E73"
C_MISMATCH = "#D55E00"
C_NF_ONLY = "#777777"


def save(fig, stem):
    png = os.path.join(FIG, stem + ".png")
    tif = os.path.join(FIG, stem + ".tif")
    tmp = os.path.join(FIG, "_tmp_" + stem + ".png")
    fig.savefig(tmp, dpi=600, facecolor="white")
    im = Image.open(tmp).convert("RGB")
    im.save(png, dpi=(600, 600))
    im.save(tif, compression="tiff_lzw", dpi=(600, 600))
    os.remove(tmp)
    return png, tif


def panel_label(ax, letter, title):
    ax.set_title(f"{letter}  {title}", loc="left", fontweight="bold", pad=4)


def break_lines(ax, lw=0.8):
    for y in (1994, 2009, 2025):
        ax.axvline(y, color="#555555", lw=lw, ls=(0, (2.5, 2.0)), zorder=0)


# ================================================================== Figure 1
fig, axes = plt.subplots(3, 1, figsize=(W, 9.2), sharex=True)
fig.subplots_adjust(left=0.105, right=0.915, top=0.955, bottom=0.075, hspace=0.36)

# ---- Panel A: annual work accidents
ax = axes[0]
break_lines(ax)
ax.plot(years, acc, color=C_ACC, lw=1.3, marker="o", ms=2.2, mfc="white", mew=0.6, zorder=3)
ax.plot([2025], [acc[-1]], marker="o", ms=5.5, mfc="white", mec=C_ACC, mew=1.3, zorder=5)
ax.axvspan(2024.55, 2025.45, color=C_ACC, alpha=0.10, lw=0)
ax.annotate("88,684\n(1990)", xy=(1990, 88684), xytext=(1991.6, 73500), fontsize=6.6,
            ha="left", va="center", color="#222222",
            arrowprops=dict(arrowstyle="-", lw=0.5, color="#666666"))
ax.annotate("17,164\n(2012 low)", xy=(2012, 17164), xytext=(2005.6, 32500), fontsize=6.6,
            ha="left", va="center", color="#222222",
            arrowprops=dict(arrowstyle="-", lw=0.5, color="#666666"))
ax.annotate("24,055\n(2019 high since 2005)", xy=(2019, 24055), xytext=(2019.4, 43000), fontsize=6.6,
            ha="left", va="center", color="#222222",
            arrowprops=dict(arrowstyle="-", lw=0.5, color="#666666"))
ax.annotate("21,235\n(2025p)", xy=(2025, 21235), xytext=(2021.6, 10300), fontsize=6.6,
            ha="left", va="center", color="#222222",
            arrowprops=dict(arrowstyle="-", lw=0.5, color="#666666"))
for y, lab in [(1994, "1994\nbreak"), (2009, "2009\nbreak"), (2025, "2025\nbreak")]:
    ax.text(y - 0.4, 0.955, lab, transform=ax.get_xaxis_transform(), fontsize=6.0,
            ha="right", va="top", color="#444444", linespacing=1.05)
ax.set_ylim(0, 101000)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, p: f"{v:,.0f}"))
ax.set_ylabel("Work accidents (n)")
panel_label(ax, "A", "Annual work accidents (ege0042), 1990 to 2025")
ax.grid(axis="y", color="#DDDDDD", lw=0.5, zorder=0)
ax.spines[["top", "right"]].set_visible(False)

# ---- Panel B: rate per 1,000 and implied denominator
ax = axes[1]
ax2 = ax.twinx()
for y in (1994, 2009, 2025):
    ax.axvline(y, color="#555555", lw=0.8, ls=(0, (2.5, 2.0)), zorder=0)
# rate: three segments separated at the observed break markers
seg_1990 = [(y, r) for y, r, b in zip(years, rate, rate_break) if y <= 1993]
seg_1994 = [(y, r) for y, r, b in zip(years, rate, rate_break) if 1994 <= y <= 2008]
seg_2009 = [(y, r) for y, r, b in zip(years, rate, rate_break) if y >= 2009]
ax.plot([p[0] for p in seg_1990], [p[1] for p in seg_1990], color=C_RATE, lw=1.2, ls=":",
        marker="o", ms=2.0, mfc="white", mew=0.5, zorder=3, label="Rate per 1,000 employees")
ax.plot([p[0] for p in seg_1994], [p[1] for p in seg_1994], color=C_RATE, lw=1.2,
        marker="o", ms=2.0, mfc="white", mew=0.5, zorder=3)
ax.plot([p[0] for p in seg_2009], [p[1] for p in seg_2009], color=C_RATE, lw=1.2,
        marker="o", ms=2.0, mfc="white", mew=0.5, zorder=3)
ax.plot([2025], [rate[-1]], marker="o", ms=5.2, mfc="white", mec=C_RATE, mew=1.2, zorder=5)
ax2.plot(years, denom, color=C_DEN, lw=1.2, marker="s", ms=1.8, mfc="white", mew=0.5, zorder=2,
         label="Implied denominator")
ax2.plot([2025], [denom[-1]], marker="s", ms=4.8, mfc="white", mec=C_DEN, mew=1.2, zorder=5)
ax.set_ylim(0, 40)
ax2.set_ylim(0, 4.6e6)
ax.set_ylabel("Rate per 1,000 employees", color=C_RATE)
ax2.set_ylabel("Implied denominator (million)", color=C_DEN)
ax.tick_params(axis="y", colors=C_RATE)
ax2.tick_params(axis="y", colors=C_DEN)
ax2.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, p: f"{v/1e6:.1f}"))
ax.annotate("1993 to 1994: rate 30.6 to 11.8\n(\u221261.44%); denominator 1,652,092\nto 3,043,983 (+84.25%)",
            xy=(1994, 11.8), xytext=(1995.0, 23.0), fontsize=6.5, ha="left", va="center",
            color="#222222", arrowprops=dict(arrowstyle="-", lw=0.5, color="#666666"))
ax.annotate("Break before 2009:\nrate 6.7 to 5.7 (\u221214.93%)\naccidents \u221216.76%",
            xy=(2009, 5.7), xytext=(2001.2, 13.6), fontsize=6.5, ha="left", va="center",
            color="#222222", arrowprops=dict(arrowstyle="-", lw=0.5, color="#666666"))
ax.text(2024.55, 0.955, "2025\nbreak", transform=ax.get_xaxis_transform(), fontsize=6.0,
        ha="right", va="top", color="#444444", linespacing=1.05)
ax.set_ylabel("Rate per 1,000 employees", color=C_RATE)
panel_label(ax, "B", "Rate per 1,000 employees and implied denominator")
h1, l1 = ax.get_legend_handles_labels()
h2, l2 = ax2.get_legend_handles_labels()
ax.legend(h1 + h2, l1 + l2, loc="upper right", bbox_to_anchor=(1.0, 0.86), frameon=False,
          handlelength=1.6)
ax.spines[["top"]].set_visible(False)

# ---- Panel C: fatal work accidents
ax = axes[2]
break_lines(ax)
ax.plot(years, fatal, color=C_FAT, lw=1.3, marker="o", ms=2.2, mfc="white", mew=0.6, zorder=3)
ax.plot([2025], [fatal[-1]], marker="o", ms=5.5, mfc="white", mec=C_FAT, mew=1.3, zorder=5)
ax.axvspan(2024.55, 2025.45, color=C_FAT, alpha=0.10, lw=0)
ax.annotate("428\n(1990)", xy=(1990, 428), xytext=(1991.0, 360), fontsize=6.6,
            ha="left", va="center", color="#222222",
            arrowprops=dict(arrowstyle="-", lw=0.5, color="#666666"))
ax.annotate("86\n(2015 local peak)", xy=(2015, 86), xytext=(2009.8, 235), fontsize=6.6,
            ha="left", va="center", color="#222222",
            arrowprops=dict(arrowstyle="-", lw=0.5, color="#666666"))
ax.annotate("62\n(2023 low)", xy=(2023, 62), xytext=(2017.0, 38), fontsize=6.6,
            ha="left", va="center", color="#222222",
            arrowprops=dict(arrowstyle="-", lw=0.5, color="#666666"))
ax.annotate("70\n(2025p)", xy=(2025, 70), xytext=(2020.6, 235), fontsize=6.6,
            ha="left", va="center", color="#222222",
            arrowprops=dict(arrowstyle="-", lw=0.5, color="#666666"))
for y, lab in [(1994, "1994\nbreak"), (2009, "2009\nbreak"), (2025, "2025\nbreak")]:
    ax.text(y - 0.4, 0.955, lab, transform=ax.get_xaxis_transform(), fontsize=6.0,
            ha="right", va="top", color="#444444", linespacing=1.05)
ax.set_ylim(0, 480)
ax.set_ylabel("Fatal work accidents (n)")
ax.set_xlabel("Year")
ax.set_xlim(1989.2, 2026.2)
axes[2].set_xticks(list(range(1990, 2026, 2)))
ax.grid(axis="y", color="#DDDDDD", lw=0.5, zorder=0)
ax.spines[["top", "right"]].set_visible(False)
panel_label(ax, "C", "Fatal work accidents")

f1_stem = "Figure1_Hungary_annual_series_breaks"
save(fig, f1_stem)
plt.close(fig)

# source CSV Figure 1 (tidy)
src1 = os.path.join(FIG, "Figure1_source.csv")
with open(src1, "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["panel", "year", "series", "value", "flag"])
    for r in annual:
        y = int(r["year"])
        w.writerow(["A", y, "accidents_total", r["accidents_total"], r["preliminary_flag"]])
        w.writerow(["B", y, "rate_per_1000", r["rate_per_1000"], r["rate_break_before"]])
        w.writerow(["B", y, "implied_denominator", r["implied_denominator"], r["preliminary_flag"]])
        w.writerow(["C", y, "fatal_work", r["fatal_work"], r["preliminary_flag"]])

# ================================================================== Figure 2
ry = [int(r["year"]) for r in recon]
diff_acc = [int(r["diff_42_minus_43"]) for r in recon]
diff_fat = [int(r["fatal_diff_42_minus_43"]) for r in recon]
gap = [int(r["closure_gap"]) for r in recon]

fig, axes = plt.subplots(3, 1, figsize=(W, 8.2))
fig.subplots_adjust(left=0.115, right=0.975, top=0.955, bottom=0.07, hspace=0.46)

def bar_panel(ax, vals, letter, title, ylabel, unit_note):
    x = np.arange(len(ry))
    cols = [C_POS if v > 0 else (C_NEG if v < 0 else C_ZERO) for v in vals]
    ax.bar(x, vals, color=cols, width=0.68, edgecolor="white", linewidth=0.4, zorder=3)
    ax.axhline(0, color="#333333", lw=0.7, zorder=4)
    ax.set_xticks(x)
    ax.set_xticklabels([str(y) for y in ry], rotation=0, fontsize=6.5)
    ax.set_ylabel(ylabel)
    ax.grid(axis="y", color="#DDDDDD", lw=0.5, zorder=0)
    ax.spines[["top", "right"]].set_visible(False)
    panel_label(ax, letter, title)
    ax.text(0.985, 0.94, unit_note, transform=ax.transAxes, fontsize=6.4, ha="right", va="top",
            color="#444444")
    return x


# Panel A
ax = axes[0]
x = bar_panel(ax, diff_acc, "A",
              "Work accidents: ege0042 minus ege0043, 2010 to 2025",
              "Difference (accidents)",
              "15 of 15 years 2010\u20132024 non-zero; 2025 = 0")
ax.set_ylim(-78, 300)
for yr, txt, ylab, va in [(2015, "+233", 257, "bottom"), (2023, "\u221233", -42, "top"),
                          (2024, "+15", 37, "bottom"), (2025, "0", 20, "bottom")]:
    i = ry.index(yr)
    ax.text(i, ylab, txt, ha="center", va=va, fontsize=6.4, color="#222222")

# Panel B
ax = axes[1]
x = bar_panel(ax, diff_fat, "B",
              "Fatal work accidents: ege0042 minus ege0043, 2010 to 2025",
              "Difference (fatal accidents)",
              "9 of 16 years non-zero; +21 in 2013; \u22127 in 2022")
ax.set_ylim(-13, 27)
for i, v in enumerate(diff_fat):
    if v != 0:
        va = "bottom" if v > 0 else "top"
        ax.text(i, v + (0.8 if v > 0 else -0.8), f"{v:+d}", ha="center", va=va, fontsize=6.1,
                color="#222222")

# Panel C
ax = axes[2]
x = bar_panel(ax, gap, "C",
              "Industry closure residual: sum of 19 industries minus Total, 2010 to 2025",
              "Residual (accidents)",
              "7 of 16 years non-zero; minimum \u22126 in 2015")
ax.set_ylim(-8.2, 2.2)
for i, v in enumerate(gap):
    if v != 0:
        ax.text(i, v - 0.45, f"{v:d}", ha="center", va="top", fontsize=6.1, color="#222222")
ax.set_xlabel("Year")

f2_stem = "Figure2_Hungary_source_reconciliation_closure"
save(fig, f2_stem)
plt.close(fig)

src2 = os.path.join(FIG, "Figure2_source.csv")
with open(src2, "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["year", "panel_A_diff_ege0042_minus_ege0043", "panel_B_fatal_diff",
                "panel_C_industry_closure_gap"])
    for r in recon:
        w.writerow([r["year"], r["diff_42_minus_43"], r["fatal_diff_42_minus_43"], r["closure_gap"]])

# ================================================================== Figure 3
ey = [int(r["year"]) for r in esaw]
eu_total = [int(r["eurostat_total_n4"]) for r in esaw]
eu_nonfatal = [int(r["eurostat_nonfatal_n1"]) for r in esaw]
eu_fatal = [int(r["eurostat_fatal_n2"]) for r in esaw]
e43_total = [int(r["ege0043_accidents"]) for r in esaw]
e43_fatal = [int(r["ege0043_fatal"]) for r in esaw]
pct = [float(r["pct_diff"]) for r in esaw]
mclass = [r["match_class"] for r in esaw]

fig, axes = plt.subplots(3, 1, figsize=(W, 8.8))
fig.subplots_adjust(left=0.115, right=0.975, top=0.955, bottom=0.07, hspace=0.44)

# Panel A: totals
ax = axes[0]
ax.plot(ey, eu_total, color=C_DEN, lw=1.3, marker="o", ms=2.6, mfc="white", mew=0.6,
        label="Eurostat ESAW total (non-fatal + fatal)", zorder=3)
ax.plot(ey, e43_total, color=C_ACC, lw=1.3, marker="s", ms=2.4, mfc="white", mew=0.6,
        label="ege0043 total", zorder=3)
match_years = [y for y, c in zip(ey, mclass) if c == "exact_match_eurostat_total"]
for y in match_years:
    i = ey.index(y)
    ax.plot([y], [e43_total[i]], marker="o", ms=6.2, mfc="none", mec="#111111", mew=0.9, zorder=5)
ax.plot([2010], [e43_total[0]], marker="D", ms=4.8, mfc="none", mec="#777777", mew=0.9, zorder=5)
ax.annotate("2010: equals Eurostat\nnon-fatal only (\u221296 vs total)", xy=(2010, 19989),
            xytext=(2010.9, 15800), fontsize=6.4, ha="left", va="center", color="#222222",
            arrowprops=dict(arrowstyle="-", lw=0.5, color="#666666"))
ax.annotate("2024: \u22126,044 (\u221223.01%)", xy=(2024, 20225), xytext=(2020.4, 14800),
            fontsize=6.4, ha="left", va="center", color="#222222",
            arrowprops=dict(arrowstyle="-", lw=0.5, color="#666666"))
ax.plot([], [], marker="o", ms=6.2, mfc="none", mec="#111111", mew=0.9, ls="none",
        label="Exact match year (n = 5)")
ax.set_ylim(13000, 29000)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, p: f"{v:,.0f}"))
ax.set_ylabel("Accidents (n)")
ax.grid(axis="y", color="#DDDDDD", lw=0.5, zorder=0)
ax.legend(loc="upper left", frameon=False, ncol=2, handlelength=1.7, columnspacing=1.0,
          bbox_to_anchor=(0.0, 1.02))
ax.spines[["top", "right"]].set_visible(False)
panel_label(ax, "A", "ege0043 total and Eurostat ESAW total, 2010 to 2024")

# Panel B: percentage difference
ax = axes[1]
x = np.arange(len(ey))
cols = []
for c in mclass:
    if c == "exact_match_eurostat_total":
        cols.append(C_MATCH)
    elif c == "equals_eurostat_nonfatal_only":
        cols.append(C_NF_ONLY)
    else:
        cols.append(C_MISMATCH)
ax.bar(x, pct, color=cols, width=0.68, edgecolor="white", linewidth=0.4, zorder=3)
ax.axhline(0, color="#333333", lw=0.7, zorder=4)
ax.set_xticks(x)
ax.set_xticklabels([str(y) for y in ey], fontsize=6.5)
ax.set_ylim(-27.5, 3.4)
ax.set_ylabel("ege0043 minus Eurostat total (%)")
for i, v in enumerate(pct):
    if v == 0.0:
        ax.text(i, 0.7, "0", ha="center", va="bottom", fontsize=6.0, color="#222222")
    else:
        ax.text(i, v - 0.7, f"{v:.2f}", ha="center", va="top", fontsize=5.9, color="#222222")
# custom legend patches
from matplotlib.patches import Patch
handles = [Patch(facecolor=C_MATCH, label="Exact match (n = 5)"),
           Patch(facecolor=C_NF_ONLY, label="Equals non-fatal only (2010)"),
           Patch(facecolor=C_MISMATCH, label="Mismatch (n = 9)")]
ax.legend(handles=handles, loc="lower left", frameon=False, ncol=3, fontsize=6.4,
          handlelength=1.0, columnspacing=1.0, bbox_to_anchor=(0.0, 0.02))
ax.grid(axis="y", color="#DDDDDD", lw=0.5, zorder=0)
ax.spines[["top", "right"]].set_visible(False)
panel_label(ax, "B", "Percentage difference: ege0043 vs Eurostat ESAW total")

# Panel C: fatal counts
ax = axes[2]
ax.plot(ey, eu_fatal, color=C_DEN, lw=1.2, marker="o", ms=3.2, mfc="white", mew=0.7,
        label="Eurostat ESAW fatal", zorder=3)
ax.plot(ey, e43_fatal, color="#111111", lw=1.2, marker="x", ms=4.0, mew=0.8, ls="--",
        label="ege0043 fatal", zorder=4)
ax.annotate("2022: ege0043 75 vs Eurostat 70 (+5)", xy=(2022, 75), xytext=(2014.8, 47),
            fontsize=6.4, ha="left", va="center", color="#222222",
            arrowprops=dict(arrowstyle="-", lw=0.6, color="#444444"))
ax.annotate("70", xy=(2022, 70), xytext=(2022.25, 60.0), fontsize=6.0, ha="left", va="center",
            color=C_DEN)
ax.set_ylim(40, 110)
ax.set_yticks([40, 50, 60, 70, 80, 90, 100])
ax.set_ylabel("Fatal accidents (n)")
ax.set_xlabel("Year")
ax.set_xticks(ey)
ax.set_xticklabels([str(y) for y in ey], fontsize=6.5)
ax.grid(axis="y", color="#DDDDDD", lw=0.5, zorder=0)
ax.legend(loc="upper right", frameon=False, ncol=2, handlelength=1.7, columnspacing=1.0)
ax.spines[["top", "right"]].set_visible(False)
panel_label(ax, "C", "Fatal work accidents: ege0043 vs Eurostat ESAW")

f3_stem = "Figure3_Hungary_vs_Eurostat_ESAW"
save(fig, f3_stem)
plt.close(fig)

src3 = os.path.join(FIG, "Figure3_source.csv")
with open(src3, "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["year", "panel_A_eurostat_total", "panel_A_eurostat_nonfatal", "panel_A_ege0043_total",
                "panel_B_pct_diff", "panel_B_match_class", "panel_C_eurostat_fatal",
                "panel_C_ege0043_fatal"])
    for r in esaw:
        w.writerow([r["year"], r["eurostat_total_n4"], r["eurostat_nonfatal_n1"], r["ege0043_accidents"],
                    r["pct_diff"], r["match_class"], r["eurostat_fatal_n2"], r["ege0043_fatal"]])

print("figures written to", FIG)
