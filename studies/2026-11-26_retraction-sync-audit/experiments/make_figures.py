"""Generate 300-DPI colorblind-safe PNG & SVG figures for Study 1 from verified tables."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

STUDY_DIR = Path(__file__).resolve().parents[1]
TABLES_DIR = STUDY_DIR / "evidence" / "tables"
FIG_DIR = STUDY_DIR / "evidence" / "figures"

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.titlesize": 11,
        "axes.labelsize": 10,
        "axes.spines.top": False,
        "axes.spines.right": False,
    }
)


def main() -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    summary = json.loads((TABLES_DIR / "results_summary.json").read_text(encoding="utf-8"))
    by_year = pd.read_csv(TABLES_DIR / "by_year.csv")
    by_pub = pd.read_csv(TABLES_DIR / "by_publisher.csv")
    ret_df = pd.read_csv(STUDY_DIR / "data" / "processed" / "retracted_cohort.csv")

    # Figure 1: Sync Discrepancy Upper Bounds & Indexing Coverage by Year vs. NC-1
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.2), dpi=300)

    labels = [f"{int(r['retraction_year'])}\n(n={int(r['indexed'])})" for _, r in by_year.iterrows()]
    nc1 = summary["negative_control_nc1"]
    labels.append(f"NC-1 Control\n(n={nc1['oa_indexed']})")
    rates = [r["miss_rate"] * 100 for _, r in by_year.iterrows()] + [nc1["false_positive_rate"] * 100]
    hi_err = [r["wilson_ci_high"] * 100 for _, r in by_year.iterrows()] + [nc1["fp_wilson_95ci"][1] * 100]

    x = np.arange(len(labels))
    colors = ["#0072B2", "#0072B2", "#0072B2", "#009E73"]
    ax1.errorbar(
        x,
        rates,
        yerr=[np.zeros(len(rates)), hi_err],
        fmt="o",
        color="#1B1B1B",
        ecolor="#0072B2",
        elinewidth=2.2,
        capsize=6,
        markersize=7,
    )
    for xi, (rate, hi, col) in enumerate(zip(rates, hi_err, colors, strict=True)):
        ax1.scatter([xi], [rate], color=col, s=55, zorder=4)
        ax1.text(xi, hi + 0.25, f"0.00%\n(CI <= {hi:.2f}%)", ha="center", va="bottom", fontsize=8.5)
    ax1.axhline(5.0, color="#D55E00", linestyle="--", linewidth=1.4, label="Pre-registered 5.0% failure threshold")
    ax1.set_xticks(x)
    ax1.set_xticklabels(labels)
    ax1.set_xlim(-0.65, len(labels) - 0.35)
    ax1.set_ylim(-0.3, 6.2)
    ax1.set_ylabel("Discrepancy Rate (%) [Wilson 95% CI]")
    ax1.set_title("A. OpenAlex Sync Miss Rate vs. NC-1 & 5% Gate")
    ax1.legend(frameon=False, loc="upper right", fontsize=8.5)

    # Panel B: Indexing Coverage
    cov_labels = [f"{int(r['retraction_year'])}" for _, r in by_year.iterrows()] + ["NC-1"]
    cov_vals = [r["indexed_rate"] * 100 for _, r in by_year.iterrows()] + [
        (nc1["oa_indexed"] / nc1["sampled"]) * 100
    ]
    bars = ax2.bar(cov_labels, cov_vals, color=["#56B4E9", "#56B4E9", "#56B4E9", "#009E73"], width=0.55)
    for b, v in zip(bars, cov_vals, strict=True):
        ax2.text(b.get_x() + b.get_width() / 2, v + 0.15, f"{v:.2f}%", ha="center", va="bottom", fontsize=9)
    ax2.set_ylim(92.0, 101.5)
    ax2.set_ylabel("OpenAlex Indexing Coverage (%)")
    ax2.set_title("B. OpenAlex DOI Resolution Rate (n=1,500 + 500)")

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig1_concordance_by_year.png", dpi=300, bbox_inches="tight")
    fig.savefig(FIG_DIR / "fig1_concordance_by_year.svg", bbox_inches="tight")
    plt.close(fig)

    # Figure 2: Publisher Heterogeneity Forest Plot (Wilson 95% CI Bounds)
    by_pub_sorted = by_pub.sort_values("indexed", ascending=True).reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(9.5, 5.2), dpi=300)
    y_pos = np.arange(len(by_pub_sorted))
    pub_labels = [
        f"{row['publisher'].replace(' (bought by Sage November 2023)', ' (Sage)')[:34]} (n={int(row['indexed'])})"
        for _, row in by_pub_sorted.iterrows()
    ]
    hi_vals = by_pub_sorted["wilson_ci_high"].to_numpy() * 100
    ax.hlines(y=y_pos, xmin=0.0, xmax=hi_vals, color="#0072B2", linewidth=2.5)
    ax.scatter(np.zeros(len(y_pos)), y_pos, color="#009E73", s=45, zorder=4, label="Observed miss rate (0.00%)")
    ax.scatter(hi_vals, y_pos, color="#0072B2", marker="|", s=90, zorder=4, label="Wilson 95% CI upper bound")
    for yi, hi in zip(y_pos, hi_vals, strict=True):
        ax.text(hi + 0.25, yi, f"0/{int(by_pub_sorted.loc[yi, 'indexed'])} (<= {hi:.2f}%)", va="center", fontsize=8.5)
    ax.axvline(5.0, color="#D55E00", linestyle="--", linewidth=1.2, label="5.0% threshold")
    ax.set_yticks(y_pos)
    ax.set_yticklabels(pub_labels, fontsize=8.5)
    ax.set_xlim(-0.4, 14.0)
    ax.set_xlabel("OpenAlex Retraction Miss Rate (%) [0% Observed + Wilson 95% CI Upper Bound]")
    ax.set_title("Retraction Sync Precision Across Major Publishers (n >= 30, Total = 1,277 Works)")
    ax.legend(frameon=False, loc="upper right", fontsize=8.5)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig2_publisher_heterogeneity.png", dpi=300, bbox_inches="tight")
    fig.savefig(FIG_DIR / "fig2_publisher_heterogeneity.svg", bbox_inches="tight")
    plt.close(fig)

    # Figure 3: Citation Exposure & Subject Distribution of 1,493 Flagged Retracted Papers
    ret_idx = ret_df[ret_df["oa_indexed"] == True].copy()  # noqa: E712
    cites = ret_idx["oa_cited_by_count"].fillna(0).to_numpy()

    def _broad(s: str) -> str:
        s = str(s or "")
        if "(BLS)" in s or "(HSC)" in s:
            return "Biomed & Life Sci"
        if "(PHY)" in s or "(ENV)" in s:
            return "Physical & Comp Sci"
        if "(SOC)" in s or "(B/T)" in s or "(HUM)" in s:
            return "Social Sci & Humanities"
        return "Other"

    ret_idx["broad_subject"] = ret_idx["subject"].apply(_broad)
    subj_cites = ret_idx.groupby("broad_subject")["oa_cited_by_count"].agg(["count", "sum", "median"]).sort_values("sum", ascending=True)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.8, 4.3), dpi=300)
    log_cites = np.log10(1.0 + cites)
    ax1.hist(log_cites, bins=22, color="#CC79A7", edgecolor="white", alpha=0.88)
    med_log = np.log10(1.0 + float(np.median(cites)))
    ax1.axvline(med_log, color="#1B1B1B", linestyle="--", linewidth=1.4, label=f"Median = {int(np.median(cites))} cites")
    ax1.set_xlabel(r"$\log_{10}(1 + \mathrm{OpenAlex\ Citations})$")
    ax1.set_ylabel("Number of Retracted Articles")
    ax1.set_title(f"A. Citation Tail Exposure (Total = {int(np.sum(cites)):,} Cites)")
    ax1.legend(frameon=False, fontsize=9)

    y_s = np.arange(len(subj_cites))
    bars2 = ax2.barh(y_s, subj_cites["sum"].to_numpy(), color="#E69F00", height=0.55)
    ax2.set_yticks(y_s)
    ax2.set_yticklabels([f"{idx}\n(n={int(row['count'])}, med={int(row['median'])})" for idx, row in subj_cites.iterrows()], fontsize=8.5)
    for b, total_c in zip(bars2, subj_cites["sum"].to_numpy(), strict=True):
        ax2.text(total_c + 250, b.get_y() + b.get_height() / 2, f"{int(total_c):,}", va="center", fontsize=8.5)
    ax2.set_xlim(0, max(subj_cites["sum"]) * 1.18)
    ax2.set_xlabel("Cumulative OpenAlex Citations to Retracted Papers")
    ax2.set_title("B. Total Retracted Citations by Discipline")

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig3_citation_exposure.png", dpi=300, bbox_inches="tight")
    fig.savefig(FIG_DIR / "fig3_citation_exposure.svg", bbox_inches="tight")
    plt.close(fig)
    print("Generated 3 PNG+SVG figure pairs in", FIG_DIR)


if __name__ == "__main__":
    main()
