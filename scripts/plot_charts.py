#!/usr/bin/env python3
"""Reproduce benchmark figures directly from data/*.csv."""
from __future__ import annotations

import csv
import pathlib
import statistics
from collections import defaultdict

import matplotlib.pyplot as plt
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
ASSETS = ROOT / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

BG = "#0F172A"
PANEL = "#1E293B"
GRID = "#334155"
TEXT = "#F8FAFC"
MUTED = "#94A3B8"
EMERALD = "#10B981"
SKY = "#38BDF8"
INDIGO = "#6366F1"
AMBER = "#F59E0B"
ROSE = "#F43F5E"
SLATE = "#64748B"
PURPLE = "#A855F7"


def style_ax(ax):
    ax.set_facecolor(PANEL)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color(GRID)
    ax.tick_params(colors=TEXT, labelsize=9.5)
    ax.xaxis.label.set_color(MUTED)
    ax.yaxis.label.set_color(MUTED)
    ax.grid(axis="x", color=GRID, linestyle="--", linewidth=0.6, alpha=0.6)
    ax.set_axisbelow(True)


def plot_planner_and_full_loop():
    # --- Load planner CSV ---
    by_model = defaultdict(list)
    with (DATA / "planner_benchmarks.csv").open() as f:
        for row in csv.DictReader(f):
            by_model[row["model"]].append(row)

    p_order = [
        ("Gemini-4-Neon", "Gemini-4-Neon\n(Cloud API, N=8)", SLATE),
        ("Hy4.1-Flash", "Hy4.1-Flash ★\n(M5 Max Sushi 2.0, N=3)", EMERALD),
        ("Qwen4-35B-A3B", "Qwen4-35B-A3B\n(M5 Max oMLX 8K, N=4)", SKY),
        ("NemoChonk-Nano-95B", "NemoChonk-95B\n(M5 Max Sushi, N=5)", AMBER),
        ("DeepSeek-V4.1", "DeepSeek-V4.1\n(M5 Max Sushi, N=3)", AMBER),
        ("Hy4.0-Flash", "Hy4.0-Flash\n(M5 Max 256K, N=4)", SLATE),
    ]

    # --- Load full-loop CSV ---
    fl_groups = defaultdict(list)
    with (DATA / "full_loop_hybrid_benchmarks.csv").open() as f:
        for row in csv.DictReader(f):
            key = (row["planner_model"], "T=0" if "T=0" in row["builder_config"] else "T=1.0")
            fl_groups[key].append(row)

    fl_order = [
        (("Gemini-4-Neon", "T=0"), "Neon (Cloud)\n+ Muse T=0 (N=3)", False),
        (("Hy4.1-Flash", "T=0"), "Hy4.1-Flash (Mac) ★\n+ Muse T=0 (N=3)", True),
        (("Gemini-4-Neon", "T=1.0"), "Neon (Cloud)\n+ Muse T=1.0 (N=5)", False),
        (("DeepSeek-V4.1", "T=1.0"), "DeepSeek-V4.1 (Mac)\n+ Muse T=1.0 (N=3)", False),
        (("NemoChonk-Nano-95B", "T=1.0"), "NemoChonk-95B (Mac)\n+ Muse T=1.0 (N=2)", False),
    ]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6.4), facecolor=BG, gridspec_kw={"width_ratios": [1.0, 1.18]})
    fig.subplots_adjust(left=0.14, right=0.97, top=0.83, bottom=0.14, wspace=0.38)

    fig.suptitle(
        "Hy4.1-Flash on Apple M5 Max: Planner Speed & End-to-End Hybrid Loop",
        color=TEXT,
        fontsize=15.5,
        fontweight="bold",
        y=0.955,
    )
    fig.text(
        0.5,
        0.90,
        "Same locked repository stage (130K–260K context, 22.8M-row lake) · Paired with 1x RTX 3090 Muse Glimmer 1.5 + Gemini Helium",
        color=MUTED,
        fontsize=10.2,
        ha="center",
    )

    # Panel 1: Planner-only wall time + ranges
    style_ax(ax1)
    y1 = np.arange(len(p_order))
    for idx, (mkey, label, col) in enumerate(p_order):
        rows = by_model[mkey]
        vals = [float(r["plan_wall_min"]) for r in rows]
        med = statistics.median(vals)
        lo, hi = min(vals), max(vals)
        ax1.barh(idx, med, height=0.52, color=col, alpha=0.88, edgecolor=TEXT if mkey == "Hy4.1-Flash" else "none", linewidth=1.2)
        ax1.plot([lo, hi], [idx, idx], color=TEXT, linewidth=1.6, zorder=4)
        ax1.scatter(vals, [idx] * len(vals), color=TEXT, s=22, zorder=5, alpha=0.9)
        tvals = [float(r["think_pct"]) for r in rows if r["think_pct"]]
        tstr = f" · {statistics.median(tvals):.0f}% think" if tvals else ""
        ax1.text(
            hi + 0.45,
            idx,
            f"{med:.1f}m [{lo:.1f}–{hi:.1f}]{tstr}",
            va="center",
            ha="left",
            color=EMERALD if mkey == "Hy4.1-Flash" else TEXT,
            fontsize=8.8,
            fontweight="bold" if mkey == "Hy4.1-Flash" else "normal",
        )
    ax1.set_yticks(y1)
    ax1.set_yticklabels([x[1] for x in p_order], fontsize=9.0)
    ax1.invert_yaxis()
    ax1.set_xlim(0, 36.5)
    ax1.set_xlabel("Planning Wall Time (minutes, median bar + min–max range)")
    ax1.set_title("Planner-Only Wall Time (6 Models)", color=TEXT, fontsize=11.5, fontweight="bold", pad=10, loc="left")

    # Panel 2: Stacked End-to-End Full Iteration-1 Wall Time
    style_ax(ax2)
    y2 = np.arange(len(fl_order))
    for idx, (gkey, label, is_winner) in enumerate(fl_order):
        rows = fl_groups[gkey]
        orch = statistics.median([float(r["orch_min"]) for r in rows])
        bld = statistics.median([float(r["builder_min"]) for r in rows])
        gr = statistics.median([float(r["gate_min"]) + float(r["hel_rev_min"]) for r in rows])
        fulls = [float(r["full_iter1_min"]) for r in rows]
        med_full = statistics.median(fulls)
        lo, hi = min(fulls), max(fulls)
        passed = sum(1 for r in rows if r["gate_pass"] == "true")
        zero_bugs = sum(1 for r in rows if int(r["prod_code_bugs_hel"]) == 0)

        c_orch = EMERALD if is_winner else (ROSE if passed < len(rows) else SKY)
        c_bld = "#059669" if is_winner else (ROSE if passed < len(rows) else INDIGO)
        c_gr = "#34D399" if is_winner else PURPLE

        ax2.barh(idx, orch, height=0.52, color=c_orch, alpha=0.92, label="Planner" if idx == 0 else "")
        ax2.barh(idx, bld, left=orch, height=0.52, color=c_bld, alpha=0.85, label="3090 Muse Builder" if idx == 0 else "")
        ax2.barh(idx, gr, left=orch + bld, height=0.52, color=c_gr, alpha=0.85, label="Gate + Helium Rev" if idx == 0 else "")
        ax2.plot([lo, hi], [idx, idx], color=TEXT, linewidth=1.6, zorder=4)
        ax2.scatter(fulls, [idx] * len(fulls), color=TEXT, s=22, zorder=5, alpha=0.9)

        if passed < len(rows):
            note = f"{passed}/{len(rows)} PASS (R2 FAIL)"
            ncol = ROSE
        elif is_winner:
            note = f"{med_full:.1f}m · 0 prod bugs (3/3)"
            ncol = EMERALD
        else:
            note = f"{med_full:.1f}m [{lo:.1f}–{hi:.1f}] · {zero_bugs}/{len(rows)} zero-bug"
            ncol = TEXT
        ax2.text(
            max(hi, orch + bld + gr) + 1.4,
            idx,
            note,
            va="center",
            ha="left",
            color=ncol,
            fontsize=8.8,
            fontweight="bold" if (is_winner or passed < len(rows)) else "normal",
        )

    ax2.set_yticks(y2)
    ax2.set_yticklabels([x[1] for x in fl_order], fontsize=9.0)
    ax2.invert_yaxis()
    ax2.set_xlim(0, 148)
    ax2.set_xlabel("Full Iteration-1 Wall Time (minutes, median stacked + min–max range)")
    ax2.set_title("Full Loop End-to-End (Paired with 3090 Muse + Helium)", color=TEXT, fontsize=11.5, fontweight="bold", pad=10, loc="left")
    leg = ax2.legend(loc="lower right", frameon=True, facecolor=BG, edgecolor=GRID, fontsize=8.5, labelcolor=TEXT)
    for t in leg.get_texts():
        t.set_color(TEXT)

    out = ASSETS / "planner_walltime_and_full_loop.png"
    fig.savefig(out, dpi=180, facecolor=BG)
    plt.close(fig)
    print(f"Wrote {out}")


def plot_reviewer_shootout():
    by_model = defaultdict(list)
    with (DATA / "reviewer_shootout_7models.csv").open() as f:
        for row in csv.DictReader(f):
            by_model[row["model"]].append(row)

    order = [
        ("Gemini-4-Neon", "Gemini-4-Neon (Cloud)", SKY),
        ("GPT-6.1-Sol", "GPT-6.1-Sol (Cloud, R2–R3)", SKY),
        ("Gemini-Helium", "Gemini Helium (Cloud) ★", EMERALD),
        ("DeepSeek-V4.1", "DeepSeek-V4.1 (Mac)", AMBER),
        ("Gemini-4-Hydrogen", "Gemini-4-Hydrogen (Cloud)", SLATE),
        ("NemoChonk-Nano-95B", "NemoChonk-95B (Mac)", AMBER),
        ("Hy4.1-Flash", "Hy4.1-Flash (Mac)", ROSE),
    ]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 5.8), facecolor=BG, gridspec_kw={"width_ratios": [1.15, 1.0]})
    fig.subplots_adjust(left=0.19, right=0.96, top=0.81, bottom=0.15, wspace=0.22)

    fig.suptitle(
        "7-Reviewer Shootout: Why Hy4.1-Flash Is a Planner, Not a Reviewer",
        color=TEXT,
        fontsize=15.0,
        fontweight="bold",
        y=0.95,
    )
    fig.text(
        0.5,
        0.89,
        "Auditing the exact same 3 Gate-PASSED builds (8 verified critical code/test bugs total; Sol R1 hit API quota -> /6)",
        color=MUTED,
        fontsize=10.0,
        ha="center",
    )

    style_ax(ax1)
    style_ax(ax2)
    y = np.arange(len(order))

    for idx, (mkey, label, col) in enumerate(order):
        rows = by_model[mkey]
        caught = sum(int(r["critical_bugs_caught"]) for r in rows)
        total = sum(int(r["critical_bugs_total"]) for r in rows)
        pct = 100.0 * caught / total if total else 0.0
        false_p = any(r["false_pass"] == "true" for r in rows)
        walls = [float(r["rev_wall_min"]) for r in rows]
        med_w = statistics.median(walls)

        bar_w = max(pct, 1.2) if caught == 0 else pct
        ax1.barh(idx, bar_w, height=0.55, color=col, alpha=0.88)
        fp_tag = "  (FALSE PASS)" if false_p else ""
        ax1.text(
            bar_w + 1.8,
            idx,
            f"{caught}/{total} ({pct:.0f}%){fp_tag}",
            va="center",
            ha="left",
            color=ROSE if mkey == "Hy4.1-Flash" else (EMERALD if mkey == "Gemini-Helium" else TEXT),
            fontsize=9.2,
            fontweight="bold" if mkey in ("Gemini-Helium", "Hy4.1-Flash", "Gemini-4-Neon") else "normal",
        )

        ax2.barh(idx, med_w, height=0.55, color=col, alpha=0.85)
        ax2.plot([min(walls), max(walls)], [idx, idx], color=TEXT, linewidth=1.4, zorder=4)
        ax2.text(
            max(walls) + 0.5,
            idx,
            f"{med_w:.1f}m [{min(walls):.1f}–{max(walls):.1f}]",
            va="center",
            ha="left",
            color=EMERALD if mkey == "Gemini-Helium" else TEXT,
            fontsize=9.0,
            fontweight="bold" if mkey == "Gemini-Helium" else "normal",
        )

    ax1.set_yticks(y)
    ax1.set_yticklabels([x[1] for x in order], fontsize=9.5)
    ax1.invert_yaxis()
    ax1.set_xlim(0, 122)
    ax1.set_xlabel("Critical Code/Test Bug Recall (%)")
    ax1.set_title("Critical Bug Recall (Higher Is Better)", color=TEXT, fontsize=11.5, fontweight="bold", pad=10, loc="left")

    ax2.set_yticks(y)
    ax2.set_yticklabels([])
    ax2.invert_yaxis()
    ax2.set_xlim(0, 35)
    ax2.set_xlabel("Review Wall Time (minutes, median + range)")
    ax2.set_title("Review Latency (Lower Is Better)", color=TEXT, fontsize=11.5, fontweight="bold", pad=10, loc="left")

    out = ASSETS / "reviewer_shootout_7models.png"
    fig.savefig(out, dpi=180, facecolor=BG)
    plt.close(fig)
    print(f"Wrote {out}")


if __name__ == "__main__":
    plot_planner_and_full_loop()
    plot_reviewer_shootout()
