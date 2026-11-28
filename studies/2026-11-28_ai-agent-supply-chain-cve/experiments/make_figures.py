"""Generate 4 publication-grade 300-DPI PNG + SVG figures for Study 3."""
# ruff: noqa: E501

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

STUDY_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(STUDY_DIR / "experiments"))
from evaluate import wilson_ci  # noqa: E402

STUDY_DIR = Path(__file__).resolve().parents[1]
TABLES_DIR = STUDY_DIR / "evidence" / "tables"
FIGS_DIR = STUDY_DIR / "evidence" / "figures"

plt.rcParams.update(
    {
        "font.size": 10,
        "axes.titlesize": 11,
        "axes.titleweight": "bold",
        "axes.labelsize": 10,
        "legend.fontsize": 9,
        "figure.dpi": 300,
    }
)

AI_COL = "#C0392B"
SCI_COL = "#1F618D"
MUTED_COL = "#7F8C8D"


def _save(fig: plt.Figure, name: str) -> None:
    FIGS_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGS_DIR / f"{name}.png", dpi=300, bbox_inches="tight")
    fig.savefig(FIGS_DIR / f"{name}.svg", bbox_inches="tight")
    plt.close(fig)


def _km_curve(days: np.ndarray, events: np.ndarray, max_day: int = 800) -> tuple[np.ndarray, np.ndarray]:
    order = np.argsort(days)
    days = days[order]
    events = events[order]
    xs = [0.0]
    ys = [1.0]
    surv = 1.0
    for t in np.unique(days):
        if t > max_day:
            break
        n_risk = float(np.sum(days >= t))
        m_ev = float(np.sum((days == t) & (events == 1)))
        if n_risk > 0 and m_ev > 0:
            xs.append(float(t))
            ys.append(surv)
            surv *= 1.0 - (m_ev / n_risk)
            xs.append(float(t))
            ys.append(surv)
    xs.append(float(max_day))
    ys.append(surv)
    return np.array(xs), np.array(ys)


def main() -> None:
    summary = json.loads((TABLES_DIR / "results_summary.json").read_text(encoding="utf-8"))
    recs = [
        json.loads(ln)
        for ln in (STUDY_DIR / "data" / "processed" / "repos_full.jsonl").read_text(encoding="utf-8").splitlines()
        if ln.strip()
    ]
    main_idx = {r["cohort"]: r for r in summary["main_results"]}
    strat_idx = {r["cohort"]: r for r in summary["by_stratum"]}
    ai = main_idx["AI_AGENT"]
    sci = main_idx["SCI_PYTHON"]

    # Figure 1: Pinning Paradox vs Vulnerability Exposure
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.4))
    cats = ["Exact Pin (==)", "Upper Bound (< / ~=)", "Unbounded (>= / bare)"]
    ai_pins = [ai["exact_pin_mean"] * 100, ai["upper_bound_mean"] * 100, ai["unbounded_mean"] * 100]
    sci_pins = [sci["exact_pin_mean"] * 100, sci["upper_bound_mean"] * 100, sci["unbounded_mean"] * 100]
    x = np.arange(len(cats))
    w = 0.35
    b1 = ax1.bar(x - w / 2, ai_pins, w, label="AI_AGENT (N=71)", color=AI_COL, alpha=0.9)
    b2 = ax1.bar(x + w / 2, sci_pins, w, label="SCI_PYTHON (N=71)", color=SCI_COL, alpha=0.9)
    ax1.bar_label(b1, fmt="%.1f%%", padding=3, fontsize=8.5)
    ax1.bar_label(b2, fmt="%.1f%%", padding=3, fontsize=8.5)
    ax1.set_xticks(x)
    ax1.set_xticklabels(cats, rotation=10)
    ax1.set_ylim(0, 102)
    ax1.set_ylabel("Share of Direct Dependencies (%)")
    ax1.set_title("A. Direct Pinning Strictness (H1a Reversed)")
    ax1.legend(loc="upper left", frameon=True)
    ax1.grid(axis="y", alpha=0.25)

    exp_lbls = ["Any CVE\n(Latest)", "HIGH/CRIT\n(Latest)", "Any Active CVE\n(Incl. Lockfiles)"]
    ai_recs = [r for r in recs if r["cohort"] == "AI_AGENT"]
    sci_recs = [r for r in recs if r["cohort"] == "SCI_PYTHON"]

    a_act_p, a_act_lo, a_act_hi = wilson_ci(sum(r["active_cve_count"] > 0 for r in ai_recs), len(ai_recs))
    s_act_p, s_act_lo, s_act_hi = wilson_ci(sum(r["active_cve_count"] > 0 for r in sci_recs), len(sci_recs))

    ai_exp = [ai["has_any_cve_rate"] * 100, ai["has_high_crit_rate"] * 100, a_act_p * 100]
    sci_exp = [sci["has_any_cve_rate"] * 100, sci["has_high_crit_rate"] * 100, s_act_p * 100]
    ai_err = np.array(
        [
            [
                (ai["has_any_cve_rate"] - ai["has_any_cve_ci_low"]) * 100,
                (ai["has_any_cve_ci_high"] - ai["has_any_cve_rate"]) * 100,
            ],
            [
                (ai["has_high_crit_rate"] - ai["has_high_crit_ci_low"]) * 100,
                (ai["has_high_crit_ci_high"] - ai["has_high_crit_rate"]) * 100,
            ],
            [(a_act_p - a_act_lo) * 100, (a_act_hi - a_act_p) * 100],
        ]
    ).T
    sci_err = np.array(
        [
            [
                (sci["has_any_cve_rate"] - sci["has_any_cve_ci_low"]) * 100,
                (sci["has_any_cve_ci_high"] - sci["has_any_cve_rate"]) * 100,
            ],
            [
                (sci["has_high_crit_rate"] - sci["has_high_crit_ci_low"]) * 100,
                (sci["has_high_crit_ci_high"] - sci["has_high_crit_rate"]) * 100,
            ],
            [(s_act_p - s_act_lo) * 100, (s_act_hi - s_act_p) * 100],
        ]
    ).T

    x2 = np.arange(len(exp_lbls))
    c1 = ax2.bar(x2 - w / 2, ai_exp, w, yerr=ai_err, capsize=4, label="AI_AGENT (N=71)", color=AI_COL, alpha=0.9)
    c2 = ax2.bar(x2 + w / 2, sci_exp, w, yerr=sci_err, capsize=4, label="SCI_PYTHON (N=71)", color=SCI_COL, alpha=0.9)
    for idx, (bar, val) in enumerate(zip(c1, ai_exp, strict=True)):
        ax2.text(
            bar.get_x() + bar.get_width() / 2,
            val + ai_err[1, idx] + 2.2,
            f"{val:.1f}%",
            ha="center",
            va="bottom",
            fontsize=8.5,
        )
    for idx, (bar, val) in enumerate(zip(c2, sci_exp, strict=True)):
        ax2.text(
            bar.get_x() + bar.get_width() / 2,
            val + sci_err[1, idx] + 2.2,
            f"{val:.1f}%",
            ha="center",
            va="bottom",
            fontsize=8.5,
        )
    ax2.set_xticks(x2)
    ax2.set_xticklabels(exp_lbls)
    ax2.set_ylim(0, 96)
    ax2.set_ylabel("Vulnerable Repositories (%, 95% Wilson CI)")
    ax2.set_title("B. Canonical OSV CVE Exposure (All q < 4e-6)")
    ax2.legend(loc="upper left", frameon=True)
    ax2.grid(axis="y", alpha=0.25)
    fig.suptitle(
        "Figure 1: Tighter Direct Pinning Coexists with 9x Latest / 2.5x Active CVE Burden", y=1.02, fontweight="bold"
    )
    fig.tight_layout()
    _save(fig, "fig1_pinning_vs_exposure")

    # Figure 2: 2-Hop DAG Topology & Library-vs-App Stratification
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.4))
    ai_nodes = [r["total_dag_nodes"] for r in ai_recs]
    sci_nodes = [r["total_dag_nodes"] for r in sci_recs]
    bp = ax1.boxplot([ai_nodes, sci_nodes], positions=[0, 1], widths=0.45, patch_artist=True, showfliers=False)
    for patch, col in zip(bp["boxes"], [AI_COL, SCI_COL], strict=True):
        patch.set_facecolor(col)
        patch.set_alpha(0.65)
    rng = np.random.default_rng(42)
    ax1.scatter(rng.normal(0, 0.05, len(ai_nodes)), ai_nodes, color=AI_COL, alpha=0.45, s=18)
    ax1.scatter(rng.normal(1, 0.05, len(sci_nodes)), sci_nodes, color=SCI_COL, alpha=0.45, s=18)
    ax1.set_xticks([0, 1])
    ax1.set_xticklabels(
        [f"AI_AGENT\n(mean={ai['dag_nodes_mean']:.1f})", f"SCI_PYTHON\n(mean={sci['dag_nodes_mean']:.1f})"]
    )
    ax1.set_ylabel("Total 2-Hop Dependency DAG Nodes")
    ax1.set_title("A. 2-Hop Dependency Footprint (Cliff's delta=+0.63)")
    ax1.grid(axis="y", alpha=0.25)

    sub_lbls = [
        "Libraries\n(AI=36, Sci=56)",
        "Applications\n(AI=35, Sci=15)",
        "Stars 50-250\n(AI=24, Sci=24)",
        "Stars 251-1k\n(AI=35, Sci=36)",
        "Stars >1k\n(AI=12, Sci=11)",
    ]
    ai_keys = ["AI_AGENT|library", "AI_AGENT|application", "AI_AGENT|50_250", "AI_AGENT|251_1000", "AI_AGENT|1001_plus"]
    sci_keys = [
        "SCI_PYTHON|library",
        "SCI_PYTHON|application",
        "SCI_PYTHON|50_250",
        "SCI_PYTHON|251_1000",
        "SCI_PYTHON|1001_plus",
    ]
    ai_rates = [strat_idx[k]["has_any_cve_rate"] * 100 for k in ai_keys]
    sci_rates = [strat_idx[k]["has_any_cve_rate"] * 100 for k in sci_keys]
    xs = np.arange(len(sub_lbls))
    b1 = ax2.bar(xs - w / 2, ai_rates, w, label="AI_AGENT", color=AI_COL, alpha=0.9)
    b2 = ax2.bar(xs + w / 2, sci_rates, w, label="SCI_PYTHON", color=SCI_COL, alpha=0.9)
    ax2.bar_label(b1, fmt="%.1f%%", padding=2, fontsize=7.5)
    ax2.bar_label(b2, fmt="%.1f%%", padding=2, fontsize=7.5)
    ax2.set_xticks(xs)
    ax2.set_xticklabels(sub_lbls, fontsize=8.5)
    ax2.set_ylim(0, 78)
    ax2.set_ylabel("Latest-Allowed CVE Prevalence (%)")
    ax2.set_title("B. Stratified Persistence Across Type & Star Bins")
    ax2.legend(loc="upper right", frameon=True)
    ax2.grid(axis="y", alpha=0.25)
    fig.suptitle(
        "Figure 2: Structural Dependency Amplification Holds Within Libraries, Apps, and Every Star Tier",
        y=1.02,
        fontweight="bold",
    )
    fig.tight_layout()
    _save(fig, "fig2_dag_and_stratum_breakdown")

    # Figure 3: Lockfile Stale-Pin Trap & Manifest Staleness
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.4))
    lf_ai = [r for r in ai_recs if r["has_lockfile"]]
    lf_sci = [r for r in sci_recs if r["has_lockfile"]]
    groups = [
        ("AI Latest\n(n=24)", [r["total_cve_count"] for r in lf_ai], AI_COL, 0.35),
        ("AI Lockfile\n(n=24)", [r["lockfile_total_cve_count"] for r in lf_ai], AI_COL, 0.9),
        ("Sci Latest\n(n=25)", [r["total_cve_count"] for r in lf_sci], SCI_COL, 0.35),
        ("Sci Lockfile\n(n=25)", [r["lockfile_total_cve_count"] for r in lf_sci], SCI_COL, 0.9),
    ]
    for idx, (_lbl, vals, col, alp) in enumerate(groups):
        ax1.bar(idx, np.mean(vals), width=0.55, color=col, alpha=alp, edgecolor="black", linewidth=0.7)
        ax1.text(
            idx, np.mean(vals) + 3.0, f"{np.mean(vals):.1f}", ha="center", va="bottom", fontweight="bold", fontsize=9
        )
    ax1.set_xticks(range(len(groups)))
    ax1.set_xticklabels([g[0] for g in groups])
    ax1.set_ylim(0, 128)
    ax1.set_ylabel("Mean Canonical CVEs per Lockfile Repo")
    ax1.set_title("A. Lockfile Stale-Pin Trap (Wilcoxon q=2.03e-7)")
    ax1.grid(axis="y", alpha=0.25)

    metrics = ["Manifest Staleness\n(Median Days)", "Unpatched CVE Age\n(Median Days)"]
    ai_days = [ai["staleness_median_days"], ai["unpatched_age_median_days"]]
    sci_days = [sci["staleness_median_days"], sci["unpatched_age_median_days"]]
    xm = np.arange(len(metrics))
    d1 = ax2.bar(xm - w / 2, ai_days, w, label="AI_AGENT", color=AI_COL, alpha=0.9)
    d2 = ax2.bar(xm + w / 2, sci_days, w, label="SCI_PYTHON", color=SCI_COL, alpha=0.9)
    ax2.bar_label(d1, fmt="%.0fd", padding=3, fontsize=9)
    ax2.bar_label(d2, fmt="%.0fd", padding=3, fontsize=9)
    ax2.set_xticks(xm)
    ax2.set_xticklabels(metrics)
    ax2.set_ylim(0, 365)
    ax2.set_ylabel("Median Days Since Last Bump / Advisory")
    ax2.set_title("B. Maintenance Staleness & Advisory Exposure Age")
    ax2.legend(loc="upper right", frameon=True)
    ax2.grid(axis="y", alpha=0.25)
    fig.suptitle(
        "Figure 3: Frozen Lockfiles Harbor 63.1 Hidden CVEs per Repo Alongside 4.5x Higher Staleness",
        y=1.02,
        fontweight="bold",
    )
    fig.tight_layout()
    _save(fig, "fig3_lockfile_stale_pin_trap")

    # Figure 4: Kaplan-Meier Longitudinal Remediation Survival & NC-2b Placebo
    fig, ax = plt.subplots(figsize=(8.2, 4.6))
    d_ai = np.array([ev["days"] for r in ai_recs for ev in r["survival_events"]], dtype=float)
    e_ai = np.array([ev["event"] for r in ai_recs for ev in r["survival_events"]], dtype=float)
    d_sc = np.array([ev["days"] for r in sci_recs for ev in r["survival_events"]], dtype=float)
    e_sc = np.array([ev["event"] for r in sci_recs for ev in r["survival_events"]], dtype=float)
    d_pl = np.array([ev["days"] for r in recs for ev in r["placebo_events"]], dtype=float)
    e_pl = np.array([ev["event"] for r in recs for ev in r["placebo_events"]], dtype=float)

    x_ai, y_ai = _km_curve(d_ai, e_ai)
    x_sc, y_sc = _km_curve(d_sc, e_sc)
    x_pl, y_pl = _km_curve(d_pl, e_pl)

    ax.step(
        x_ai,
        y_ai * 100,
        where="post",
        color=AI_COL,
        lw=2.2,
        label=f"AI_AGENT (n={len(d_ai)} pairs, {np.mean(e_ai) * 100:.1f}% patched)",
    )
    ax.step(
        x_sc,
        y_sc * 100,
        where="post",
        color=SCI_COL,
        lw=2.2,
        label=f"SCI_PYTHON (n={len(d_sc)} pairs, {np.mean(e_sc) * 100:.1f}% patched)",
    )
    ax.step(
        x_pl,
        y_pl * 100,
        where="post",
        color=MUTED_COL,
        lw=1.7,
        ls="--",
        label="NC-2b -180d Placebo (chi2=63.8, q=1.5e-14)",
    )
    ax.set_xlim(0, 800)
    ax.set_ylim(0, 102)
    ax.set_xlabel("Days Since OSV Advisory Risk Onset (t_old -> HEAD Snapshot)")
    ax.set_ylabel("Fraction Remaining Unpatched (%)")
    ax.set_title("Figure 4: Longitudinal Vulnerability Remediation Survival (Log-Rank chi2=454.8, q=1.4e-99)")
    ax.legend(loc="upper right", frameon=True)
    ax.grid(alpha=0.25)
    fig.tight_layout()
    _save(fig, "fig4_longitudinal_remediation_survival")
    print("Generated 4 Study 3 figures successfully.")


if __name__ == "__main__":
    main()
