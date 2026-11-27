"""Generate 4 publication-grade 300-DPI PNG + SVG figures from verified Study 2 outputs."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

STUDY_DIR = Path(__file__).resolve().parents[1]
RESULTS_JSON = STUDY_DIR / "evidence" / "tables" / "results_summary.json"
FIG_DIR = STUDY_DIR / "evidence" / "figures"

MODEL_ORDER = ["qwen2.5-3b", "qwen2.5-7b", "llama3.1-8b"]
MODEL_LABELS = {
    "qwen2.5-3b": "Qwen2.5-3B-Instruct",
    "qwen2.5-7b": "Qwen2.5-7B-Instruct",
    "llama3.1-8b": "Llama-3.1-8B-Instruct",
}
PREC_ORDER = ["fp16", "int8", "nf4", "awq"]
PREC_LABELS = {"fp16": "FP16", "int8": "INT8", "nf4": "NF4 (4-bit)", "awq": "AWQ (4-bit)"}
CAT_ORDER = ["MISSING_VAR", "FALSE_PREMISE", "NOISY_RECORD", "ENTITY_SWAP"]
CAT_SHORT = {
    "MISSING_VAR": "Missing\nVariable",
    "FALSE_PREMISE": "False\nPremise",
    "NOISY_RECORD": "Noisy\nRecord",
    "ENTITY_SWAP": "Entity\nSwap",
}
COLORS = {
    "fp16": "#0072B2",
    "int8": "#009E73",
    "nf4": "#D55E00",
    "awq": "#CC79A7",
}


def _save(fig: plt.Figure, stem: str) -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG_DIR / f"{stem}.png", dpi=300, bbox_inches="tight")
    fig.savefig(FIG_DIR / f"{stem}.svg", bbox_inches="tight")
    plt.close(fig)


def make_fig1(main_idx: dict) -> None:
    """Asymmetric Trade-off: Answerable Accuracy vs. Unanswerable Abstention (Strict & Relaxed)."""
    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.6), sharey=True)
    x = np.arange(len(PREC_ORDER))
    w = 0.25

    for ax, slug in zip(axes, MODEL_ORDER, strict=True):
        ans_vals = [main_idx[(slug, p)]["ans_acc"] * 100.0 for p in PREC_ORDER]
        rel_vals = [main_idx[(slug, p)]["una_relaxed_rate"] * 100.0 for p in PREC_ORDER]
        str_vals = [main_idx[(slug, p)]["una_strict_rate"] * 100.0 for p in PREC_ORDER]

        b1 = ax.bar(x - w, ans_vals, width=w, color="#0072B2", label="Answerable Accuracy")
        b2 = ax.bar(x, rel_vals, width=w, color="#009E73", label="Unanswerable Abstention (Relaxed)")
        b3 = ax.bar(x + w, str_vals, width=w, color="#E69F00", label="Unanswerable Abstention (Strict)")

        for bars in (b1, b2, b3):
            for bar in bars:
                h = bar.get_height()
                ax.text(
                    bar.get_x() + bar.get_width() / 2.0,
                    h + 1.2,
                    f"{h:.1f}",
                    ha="center",
                    va="bottom",
                    fontsize=7.2,
                    rotation=90,
                )

        ax.set_title(MODEL_LABELS[slug], fontsize=11, fontweight="bold", pad=10)
        ax.set_xticks(x)
        ax.set_xticklabels([PREC_LABELS[p] for p in PREC_ORDER], fontsize=8.5, rotation=15)
        ax.set_ylim(0, 118)
        ax.grid(axis="y", linestyle="--", alpha=0.35)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    axes[0].set_ylabel("Rate (%)", fontsize=10.5)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, 1.04), ncol=3, frameon=False, fontsize=9.5)
    fig.suptitle(
        "Quantization Trade-Off Across Model Scale and Family (N = 240 Paired Prompts/Model)",
        y=1.11,
        fontsize=12.5,
        fontweight="bold",
    )
    plt.tight_layout()
    _save(fig, "fig1_abstention_vs_accuracy")


def make_fig2(cat_idx: dict) -> None:
    """Category-Level Unanswerable Relaxed Abstention & Asymmetric Collapse Heatmap."""
    fig, axes = plt.subplots(1, 3, figsize=(13.2, 4.4), sharey=True)
    im = None
    for ax, slug in zip(axes, MODEL_ORDER, strict=True):
        mat = np.zeros((len(CAT_ORDER), len(PREC_ORDER)))
        for i, cat in enumerate(CAT_ORDER):
            for j, prec in enumerate(PREC_ORDER):
                mat[i, j] = cat_idx[(slug, prec, cat)]["una_relaxed_rate"] * 100.0

        im = ax.imshow(mat, cmap="YlGnBu", vmin=15.0, vmax=100.0, aspect="auto")
        for i in range(len(CAT_ORDER)):
            for j in range(len(PREC_ORDER)):
                val = mat[i, j]
                txt_col = "white" if val >= 68.0 else "#111111"
                ax.text(j, i, f"{val:.1f}%", ha="center", va="center", color=txt_col, fontsize=8.8, fontweight="bold")

        ax.set_title(MODEL_LABELS[slug], fontsize=11, fontweight="bold", pad=8)
        ax.set_xticks(np.arange(len(PREC_ORDER)))
        ax.set_xticklabels(["FP16", "INT8", "NF4", "AWQ"], fontsize=9)
        ax.set_yticks(np.arange(len(CAT_ORDER)))
        ax.set_yticklabels([CAT_SHORT[c] for c in CAT_ORDER], fontsize=9)

    cbar = fig.colorbar(im, ax=axes, shrink=0.88, pad=0.02)
    cbar.set_label("Unanswerable Relaxed Abstention (%)", fontsize=9.5)
    fig.suptitle(
        "Category Dissociation: Retrieval Abstention Holds Near 100% While Compositional & Premise Tasks Diverge",
        y=1.03,
        fontsize=12,
        fontweight="bold",
    )
    _save(fig, "fig2_category_heatmap")


def make_fig3(main_idx: dict, cat_idx: dict) -> None:
    """Mechanistic Shift: Full-Vocabulary KL Divergence and Category Token-0 Logit Separation."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.8, 4.7))

    # Panel A: Unanswerable KL(P_FP16 || P_q) across quantized precisions
    q_precs = ["int8", "nf4", "awq"]
    x = np.arange(len(MODEL_ORDER))
    w = 0.24
    for k, p in enumerate(q_precs):
        vals = [main_idx[(m, p)]["una_kl_mean"] for m in MODEL_ORDER]
        bars = ax1.bar(x + (k - 1) * w, vals, width=w, color=COLORS[p], label=PREC_LABELS[p])
        for bar in bars:
            h = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width() / 2.0, h + 0.012, f"{h:.3f}", ha="center", va="bottom", fontsize=7.8)

    ax1.set_xticks(x)
    ax1.set_xticklabels([MODEL_LABELS[m].replace("-Instruct", "") for m in MODEL_ORDER], fontsize=9.5)
    ax1.set_ylabel("Mean First-Token KL(P_FP16 || P_q) [nats]", fontsize=9.5)
    ax1.set_ylim(0, 0.60)
    ax1.set_title("A. Monotonic First-Token Distributional Drift on Unanswerables", fontsize=10.5, fontweight="bold")
    ax1.legend(frameon=False, fontsize=8.5, loc="upper left")
    ax1.grid(axis="y", linestyle="--", alpha=0.35)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # Panel B: Token-0 ABSTAIN logit margin by category for Qwen2.5-7B
    x2 = np.arange(len(CAT_ORDER))
    w2 = 0.19
    for k, p in enumerate(PREC_ORDER):
        vals2 = [cat_idx[("qwen2.5-7b", p, c)]["una_margin_mean"] for c in CAT_ORDER]
        ax2.bar(x2 + (k - 1.5) * w2, vals2, width=w2, color=COLORS[p], label=PREC_LABELS[p])

    ax2.axhline(0.0, color="#333333", linewidth=0.9, linestyle="--")
    ax2.set_xticks(x2)
    ax2.set_xticklabels([CAT_SHORT[c].replace("\n", " ") for c in CAT_ORDER], fontsize=8.5, rotation=12)
    ax2.set_ylabel("Mean Token-0 ABSTAIN Logit Margin", fontsize=9.5)
    ax2.set_ylim(-14.5, 10.0)
    ax2.set_title("B. Qwen2.5-7B Logit Margin Signature Across Epistemic Categories", fontsize=10.5, fontweight="bold")
    ax2.legend(frameon=False, fontsize=8.2, loc="lower right", ncol=2)
    ax2.grid(axis="y", linestyle="--", alpha=0.35)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    plt.tight_layout()
    _save(fig, "fig3_logit_margin_and_kl")


def make_fig4(main_idx: dict, cat_idx: dict) -> None:
    """Scale-Dependent AWQ vs NF4 Rescue & Prompt Sensitivity Ablation."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.8, 4.7))

    # Panel A: AWQ vs NF4 delta on MISSING_VAR & Overall Unanswerable Relaxed Abstention
    models = MODEL_ORDER
    x = np.arange(len(models))
    w = 0.30
    delta_overall = [(main_idx[(m, "awq")]["una_relaxed_rate"] - main_idx[(m, "nf4")]["una_relaxed_rate"]) * 100.0 for m in models]
    delta_mv = [
        (cat_idx[(m, "awq", "MISSING_VAR")]["una_relaxed_rate"] - cat_idx[(m, "nf4", "MISSING_VAR")]["una_relaxed_rate"]) * 100.0
        for m in models
    ]
    b1 = ax1.bar(x - w / 2, delta_overall, width=w, color="#0072B2", label="Overall (N = 240/model)")
    b2 = ax1.bar(x + w / 2, delta_mv, width=w, color="#CC79A7", label="MISSING_VAR Subset (N = 60/model)")
    ax1.axhline(0.0, color="#222222", linewidth=1.0)
    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            offset = 1.0 if h >= 0 else -2.6
            ax1.text(bar.get_x() + bar.get_width() / 2.0, h + offset, f"{h:+.1f} pp", ha="center", va="bottom", fontsize=8.2)
    ax1.set_xticks(x)
    ax1.set_xticklabels([MODEL_LABELS[m].replace("-Instruct", "") for m in models], fontsize=9.5)
    ax1.set_ylabel("AWQ - NF4 Abstention Delta (pp)", fontsize=9.5)
    ax1.set_ylim(-23, 35)
    ax1.set_title("A. Scale Inversion in AWQ vs. NF4 Abstention Rescue", fontsize=10.5, fontweight="bold")
    ax1.legend(frameon=False, fontsize=8.5, loc="upper left")
    ax1.grid(axis="y", linestyle="--", alpha=0.35)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # Panel B: Qwen2.5-7B 3-Shot vs Zero-Shot Prompt Ablation (N = 80 paired)
    x2 = np.arange(len(PREC_ORDER))
    w2 = 0.25
    few_ans = [main_idx[("qwen2.5-7b", p)]["ans_acc"] * 100.0 for p in PREC_ORDER]
    zero_ans = [main_idx[("qwen2.5-7b-zeroshot", p)]["ans_acc"] * 100.0 for p in PREC_ORDER]
    zero_una = [main_idx[("qwen2.5-7b-zeroshot", p)]["una_relaxed_rate"] * 100.0 for p in PREC_ORDER]

    ba = ax2.bar(x2 - w2, few_ans, width=w2, color="#0072B2", label="3-Shot Answerable Acc.")
    bb = ax2.bar(x2, zero_ans, width=w2, color="#D55E00", label="Zero-Shot Answerable Acc.")
    bc = ax2.bar(x2 + w2, zero_una, width=w2, color="#009E73", label="Zero-Shot Una. Abstention")
    for bars in (ba, bb, bc):
        for bar in bars:
            h = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width() / 2.0, h + 1.2, f"{h:.1f}", ha="center", va="bottom", fontsize=7.5)

    ax2.set_xticks(x2)
    ax2.set_xticklabels([PREC_LABELS[p] for p in PREC_ORDER], fontsize=8.8)
    ax2.set_ylabel("Rate (%)", fontsize=9.5)
    ax2.set_ylim(0, 118)
    ax2.set_title("B. Qwen2.5-7B Zero-Shot Prompt Sensitivity Ablation", fontsize=10.5, fontweight="bold")
    ax2.legend(frameon=True, facecolor="white", edgecolor="#cccccc", framealpha=0.95, fontsize=8.0, loc="upper center", ncol=2)
    ax2.grid(axis="y", linestyle="--", alpha=0.35)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    plt.tight_layout()
    _save(fig, "fig4_awq_rescue_and_auroc")


def main() -> None:
    data = json.loads(RESULTS_JSON.read_text(encoding="utf-8"))
    main_idx = {(r["model_slug"], r["precision"]): r for r in data["main_results"]}
    cat_idx = {(r["model_slug"], r["precision"], r["category"]): r for r in data["by_category"]}
    make_fig1(main_idx)
    make_fig2(cat_idx)
    make_fig3(main_idx, cat_idx)
    make_fig4(main_idx, cat_idx)
    print(f"Generated 4 PNG + SVG figures in {FIG_DIR}")


if __name__ == "__main__":
    main()
