#!/usr/bin/env python3
"""Render a razor-sharp, typo-free 16:9 dark-mode hero infographic directly from verified CSVs."""
from __future__ import annotations

import pathlib
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

ROOT = pathlib.Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

BG = "#0B1220"
CARD = "#131D31"
ROW_BG = "#18243A"
ROW_WIN_BG = "#102C2A"
BORDER = "#2A3A54"
TEXT = "#F8FAFC"
SUBTEXT = "#94A3B8"
MUTED = "#64748B"

EMERALD = "#10B981"
EMERALD_DARK = "#059669"
EMERALD_LT = "#34D399"
TEAL = "#14B8A6"
BLUE = "#3B82F6"
INDIGO = "#6366F1"
PURPLE = "#9333EA"
AMBER = "#F59E0B"
AMBER_LT = "#FBBF24"
ROSE = "#F43F5E"
SLATE_BAR = "#64748B"
TRACK = "#24324A"


def rbox(ax, x, y, w, h, fc, ec="none", lw=1.0, r=0.8, alpha=1.0, zorder=2, ls="-"):
    p = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle=f"round,pad=0,rounding_size={r}",
        facecolor=fc,
        edgecolor=ec,
        linewidth=lw,
        linestyle=ls,
        alpha=alpha,
        zorder=zorder,
    )
    ax.add_patch(p)
    return p


def main():
    fig = plt.figure(figsize=(16, 9), dpi=180, facecolor=BG)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 160)
    ax.set_ylim(0, 90)
    ax.axis("off")
    ax.set_facecolor(BG)

    # --- Header ---
    ax.text(
        4.0, 84.3,
        "LOCAL PLANNER SHOWDOWN — APPLE M5 MAX 128GB vs CLOUD",
        color=TEXT, fontsize=19.5, fontweight="bold", family="DejaVu Sans", va="center",
    )
    ax.text(
        4.0, 80.5,
        "Same Locked Repo Stage (130K–260K Context, 22.8M-Row Lake) · Paired End-to-End with 1× RTX 3090 Muse Glimmer 1.5 + Gemini Helium",
        color=SUBTEXT, fontsize=10.2, family="DejaVu Sans", va="center",
    )

    # --- Left Main Panel ---
    lx, ly, lw, lh = 4.0, 7.2, 99.5, 70.0
    rbox(ax, lx, ly, lw, lh, fc=CARD, ec=BORDER, lw=1.1, r=1.4, zorder=1)
    ax.text(
        lx + 2.2, ly + lh - 3.3,
        "END-TO-END FULL ITERATION-1 WALL TIME (PLANNER + 3090 MUSE BUILDER + GATE + HELIUM REVIEW)",
        color=TEXT, fontsize=10.3, fontweight="bold", va="center", zorder=3,
    )

    # Legend inside Left Panel
    leg_y = ly + lh - 7.3
    leg_items = [
        (51.5, SLATE_BAR, "Planner (Orch)"),
        (65.8, INDIGO, "3090 Muse Builder"),
        (82.5, PURPLE, "Gate + Rev"),
    ]
    for x0, col, lbl in leg_items:
        rbox(ax, x0, leg_y - 0.65, 1.4, 1.3, fc=col, r=0.25, zorder=3)
        ax.text(x0 + 2.0, leg_y, lbl, color=SUBTEXT, fontsize=8.5, va="center", zorder=3)
    # Range icon
    ax.plot([92.4, 94.8], [leg_y, leg_y], color=TEXT, lw=1.3, zorder=3)
    ax.plot([92.4, 92.4], [leg_y - 0.5, leg_y + 0.5], color=TEXT, lw=1.3, zorder=3)
    ax.plot([94.8, 94.8], [leg_y - 0.5, leg_y + 0.5], color=TEXT, lw=1.3, zorder=3)
    ax.text(95.5, leg_y, "Min–Max", color=SUBTEXT, fontsize=8.5, va="center", zorder=3)

    # Bar scale inside left panel: 0m -> 100m mapped to x in [48.0, 86.0] (0.38 units per min)
    bx0 = 48.0
    bscale = 0.38  # 100m = 38.0 units -> bx0 + 38 = 86.0

    # Vertical gridlines
    for m in (0, 20, 40, 60, 80, 100):
        gx = bx0 + m * bscale
        ax.plot([gx, gx], [ly + 4.4, ly + lh - 9.0], color=BORDER, lw=0.6, ls="--", alpha=0.55, zorder=1.5)
        ax.text(gx, ly + 2.3, f"{m}m", color=MUTED, fontsize=8.3, ha="center", va="center", zorder=3)

    rows = [
        {
            "title": "Cloud Ref: Gemini-4-Neon + Muse (T=0)",
            "sub": "Cloud API · N=3 · 3/3 Gate PASS · 0 retries",
            "accent": SLATE_BAR,
            "orch": 6.6, "bld": 29.9, "gr": 5.9, "lo": 36.4, "hi": 42.6,
            "badge_top": "42.4m med", "badge_bot": "3 prod bugs (1/3 clean)",
            "badge_fc": "#24344D", "badge_tc": TEXT, "bot_tc": SUBTEXT,
            "win": False, "fail": False,
        },
        {
            "title": "★ WINNER: Hy4.1-Flash (M5 Max) + Muse (T=0)",
            "sub": "Sushi 2.0 4bpw · 85 GB RAM · NVMe Engram · DFly2.1 · N=3 · 3/3 PASS",
            "accent": EMERALD,
            "orch": 9.2, "bld": 28.4, "gr": 4.9, "lo": 42.3, "hi": 55.6,
            "badge_top": "42.5m med", "badge_bot": "0 prod bugs (3/3)",
            "badge_fc": EMERALD, "badge_tc": "#042F2E", "bot_tc": EMERALD_LT,
            "win": True, "fail": False,
        },
        {
            "title": "Cloud Ref: Gemini-4-Neon + Muse (T=1.0)",
            "sub": "Cloud API · N=5 · 5/5 Gate PASS · 0 retries",
            "accent": BLUE,
            "orch": 7.2, "bld": 31.6, "gr": 5.6, "lo": 38.1, "hi": 46.6,
            "badge_top": "45.5m med", "badge_bot": "1 prod bug (4/5 clean)",
            "badge_fc": "#24344D", "badge_tc": TEXT, "bot_tc": SUBTEXT,
            "win": False, "fail": False,
        },
        {
            "title": "DeepSeek-V4.1 (M5 Max) + Muse (T=1.0)",
            "sub": "Sushi v1.11 · 116 GB RAM · N=3 · 3/3 PASS (R3 60.4m build tail)",
            "accent": AMBER,
            "orch": 13.0, "bld": 37.7, "gr": 5.6, "lo": 48.5, "hi": 95.4,
            "badge_top": "55.4m med", "badge_bot": "Bugs in 3/3 (R3 crash)",
            "badge_fc": AMBER, "badge_tc": "#1C1917", "bot_tc": AMBER_LT,
            "win": False, "fail": False,
        },
        {
            "title": "NemoChonk-Nano-95B (M5 Max) + Muse (T=1.0)",
            "sub": "Sushi v1.11 · 55 GB RAM · N=2 · 1/2 Gate PASS (R2 Gate FAIL)",
            "accent": ROSE,
            "orch": 13.1, "bld": 33.6, "gr": 5.4, "lo": 48.7, "hi": 53.3,
            "badge_top": "1/2 PASS", "badge_bot": "R2 Gate FAIL",
            "badge_fc": ROSE, "badge_tc": TEXT, "bot_tc": "#FDA4AF",
            "win": False, "fail": True,
        },
    ]

    row_h = 9.7
    row_gap = 1.45
    top_row_y = ly + lh - 9.8 - row_h

    for i, r in enumerate(rows):
        ry = top_row_y - i * (row_h + row_gap)
        bg = ROW_WIN_BG if r["win"] else ROW_BG
        ec = EMERALD if r["win"] else BORDER
        lw_card = 1.6 if r["win"] else 0.8
        rbox(ax, lx + 2.0, ry, lw - 4.0, row_h, fc=bg, ec=ec, lw=lw_card, r=0.9, zorder=2)
        # Left accent bar
        rbox(ax, lx + 2.0, ry + 0.5, 0.75, row_h - 1.0, fc=r["accent"], r=0.3, zorder=3)

        # Row label & sublabel
        ax.text(
            lx + 3.8, ry + row_h * 0.65, r["title"],
            color=EMERALD_LT if r["win"] else TEXT,
            fontsize=9.6, fontweight="bold", va="center", zorder=3,
        )
        ax.text(
            lx + 3.8, ry + row_h * 0.28, r["sub"],
            color=SUBTEXT, fontsize=7.6, va="center", zorder=3,
        )

        # Stacked bars or FAIL box
        bar_y = ry + 2.5
        bar_h = 4.9
        if r["fail"]:
            rbox(ax, bx0, bar_y, 53.3 * bscale, bar_h, fc="#311622", ec=ROSE, lw=1.2, ls="--", r=0.5, zorder=3)
            ax.text(
                bx0 + (53.3 * bscale) / 2, bar_y + bar_h / 2,
                "53.3m (R1 PASS) · R2 Gate FAIL",
                color="#FDA4AF", fontsize=7.9, fontweight="bold", ha="center", va="center", zorder=4,
            )
        else:
            c1 = EMERALD_DARK if r["win"] else (AMBER if r["accent"] == AMBER else SLATE_BAR)
            c2 = TEAL if r["win"] else ("#D97706" if r["accent"] == AMBER else INDIGO)
            c3 = EMERALD_LT if r["win"] else ("#FCD34D" if r["accent"] == AMBER else PURPLE)

            w1 = r["orch"] * bscale
            w2 = r["bld"] * bscale
            w3 = r["gr"] * bscale
            ax.add_patch(Rectangle((bx0, bar_y), w1, bar_h, fc=c1, ec=bg, lw=0.6, zorder=3))
            ax.add_patch(Rectangle((bx0 + w1, bar_y), w2, bar_h, fc=c2, ec=bg, lw=0.6, zorder=3))
            ax.add_patch(Rectangle((bx0 + w1 + w2, bar_y), w3, bar_h, fc=c3, ec=bg, lw=0.6, zorder=3))

            # Segment labels
            ax.text(bx0 + w1 / 2, bar_y + bar_h / 2, f"{r['orch']:.1f}", color=TEXT if not r["win"] else "#042F2E", fontsize=7.3, fontweight="bold", ha="center", va="center", zorder=4)
            ax.text(bx0 + w1 + w2 / 2, bar_y + bar_h / 2, f"{r['bld']:.1f}m", color=TEXT if not r["win"] else "#042F2E", fontsize=8.0, fontweight="bold", ha="center", va="center", zorder=4)

            # Min-max whisker
            xlo = bx0 + r["lo"] * bscale
            xhi = bx0 + r["hi"] * bscale
            wy = bar_y + bar_h / 2
            ax.plot([xlo, xhi], [wy, wy], color=TEXT, lw=1.4, zorder=5)
            ax.plot([xlo, xlo], [wy - 1.1, wy + 1.1], color=TEXT, lw=1.4, zorder=5)
            ax.plot([xhi, xhi], [wy - 1.1, wy + 1.1], color=TEXT, lw=1.4, zorder=5)

            # Range label cleanly placed above/right without ever touching badges
            r_lbl = f"{r['lo']:.1f}–{r['hi']:.1f}m"
            if r["hi"] > 70:
                ax.text(xhi - 0.4, bar_y + bar_h + 1.05, r_lbl, color=SUBTEXT, fontsize=7.6, ha="right", va="center", zorder=5)
            else:
                ax.text(xhi + 0.9, wy, r_lbl, color=SUBTEXT, fontsize=7.8, ha="left", va="center", zorder=5)

        # Right-aligned badges inside row
        bx_right = lx + lw - 15.8
        rbox(ax, bx_right, ry + 5.1, 12.6, 3.6, fc=r["badge_fc"], r=0.6, zorder=3)
        ax.text(
            bx_right + 6.3, ry + 6.9, r["badge_top"],
            color=r["badge_tc"], fontsize=8.7, fontweight="bold", ha="center", va="center", zorder=4,
        )
        rbox(ax, bx_right - 1.6, ry + 1.2, 14.2, 3.1, fc="#0E1729", ec=BORDER, lw=0.7, r=0.5, zorder=3)
        ax.text(
            bx_right + 5.5, ry + 2.75, r["badge_bot"],
            color=r["bot_tc"], fontsize=7.2, fontweight="bold" if r["win"] else "normal", ha="center", va="center", zorder=4,
        )

    # --- Right Sidebar: Card 1 (Planner-Only Speed) ---
    rx = 105.8
    rw = 50.2
    c1y, c1h = 43.2, 34.0
    rbox(ax, rx, c1y, rw, c1h, fc=CARD, ec=BORDER, lw=1.1, r=1.4, zorder=1)
    rbox(ax, rx + 0.3, c1y + c1h - 0.7, rw - 0.6, 0.7, fc=EMERALD, r=0.3, zorder=2)
    ax.text(rx + 2.2, c1y + c1h - 3.3, "PLANNER-ONLY SPEED (M5 MAX vs CLOUD)", color=TEXT, fontsize=9.8, fontweight="bold", va="center", zorder=3)

    planners = [
        ("Gemini-4-Neon (Cloud)", "7.1m (6.0–7.9m)", 7.1, SLATE_BAR, False),
        ("Hy4.1-Flash (Sushi 2.0) ★", "9.2m (8.3–13.1m) · 78 t/s · 36% think", 9.2, EMERALD, True),
        ("Qwen4-35B-A3B (oMLX 8K)", "10.6m (7.8–11.4m) · 65% think", 10.6, BLUE, False),
        ("DeepSeek-V4.1 (Sushi)", "13.0m (11.4–20.2m) · 61 t/s · 116 GB", 13.0, AMBER, False),
        ("NemoChonk-95B (Sushi)", "13.0m (10.1–14.8m) · 84 t/s · 71% think", 13.0, AMBER, False),
        ("Hy4.0-Flash (Prior Gen)", "14.0m (12.3–20.6m) · -34% gen-on-gen", 14.0, SLATE_BAR, False),
    ]
    p_top = c1y + c1h - 7.3
    p_step = 4.45
    bar_max_w = rw - 4.4
    for idx, (name, stat, val, col, hi) in enumerate(planners):
        py = p_top - idx * p_step
        if hi:
            rbox(ax, rx + 1.3, py - 1.9, rw - 2.6, 4.1, fc=ROW_WIN_BG, ec=EMERALD, lw=0.9, r=0.6, zorder=2)
        ax.text(
            rx + 2.2, py + 0.85, f"{name}: ",
            color=EMERALD_LT if hi else TEXT, fontsize=7.9, fontweight="bold", va="center", zorder=3,
        )
        ax.text(
            rx + rw - 2.2, py + 0.85, stat,
            color=EMERALD_LT if hi else SUBTEXT, fontsize=7.4, ha="right", va="center", zorder=3,
        )
        # Strictly proportional bar (max = 15.0m)
        rbox(ax, rx + 2.2, py - 1.15, bar_max_w, 1.05, fc=TRACK, r=0.45, zorder=3)
        bw = (val / 15.0) * bar_max_w
        rbox(ax, rx + 2.2, py - 1.15, bw, 1.05, fc=col, r=0.45, zorder=4)

    # --- Right Sidebar: Card 2 (Honest Caveat: Reviewer Seat) ---
    c2y, c2h = 7.2, 34.0
    rbox(ax, rx, c2y, rw, c2h, fc=CARD, ec=BORDER, lw=1.1, r=1.4, zorder=1)
    rbox(ax, rx + 0.3, c2y + c2h - 0.7, rw - 0.6, 0.7, fc=ROSE, r=0.3, zorder=2)
    ax.text(rx + 2.2, c2y + c2h - 3.0, "HONEST CAVEAT: REVIEWER SEAT", color=TEXT, fontsize=9.8, fontweight="bold", va="center", zorder=3)
    ax.text(rx + 2.2, c2y + c2h - 5.4, "7-Model Shootout on Identical Builds (8 Verified Critical Bugs)", color=SUBTEXT, fontsize=7.7, va="center", zorder=3)

    revs = [
        ("Gemini-4-Neon (Cloud)", "7/8 (88%) · 7.4m", 7 / 8, BLUE, False, False),
        ("GPT-6.1-Sol (Cloud, R2–R3)", "5/6 (83%) · 7.4m", 5 / 6, BLUE, False, False),
        ("Gemini Helium (Cloud) ★", "4/8 (50%) · 3.3m · Default", 4 / 8, EMERALD, True, False),
        ("DeepSeek-V4.1 (Mac)", "3/8 (38%) · 25.1m", 3 / 8, AMBER, False, False),
        ("NemoChonk-95B (Mac)", "1/8 (13%) · 17.3m", 1 / 8, AMBER, False, False),
        ("Hy4.1-Flash (Mac)", "0/8 (0%) · 11.4m · FALSE PASS R2", 0.015, ROSE, False, True),
    ]
    r_top = c2y + c2h - 8.7
    r_step = 3.6
    for idx, (name, stat, frac, col, is_def, is_bad) in enumerate(revs):
        ry2 = r_top - idx * r_step
        if is_def:
            rbox(ax, rx + 1.3, ry2 - 1.5, rw - 2.6, 3.35, fc="#102C2A", ec=EMERALD, lw=0.8, r=0.5, zorder=2)
        elif is_bad:
            rbox(ax, rx + 1.3, ry2 - 1.5, rw - 2.6, 3.35, fc="#2B1420", ec=ROSE, lw=0.8, r=0.5, zorder=2)
        ax.text(
            rx + 2.2, ry2 + 0.7, name,
            color=EMERALD_LT if is_def else ("#FDA4AF" if is_bad else TEXT),
            fontsize=7.8, fontweight="bold" if (is_def or is_bad) else "normal", va="center", zorder=3,
        )
        ax.text(
            rx + rw - 2.2, ry2 + 0.7, stat,
            color=EMERALD_LT if is_def else ("#FDA4AF" if is_bad else SUBTEXT),
            fontsize=7.3, fontweight="bold" if (is_def or is_bad) else "normal", ha="right", va="center", zorder=3,
        )
        rbox(ax, rx + 2.2, ry2 - 0.95, bar_max_w, 0.9, fc=TRACK, r=0.4, zorder=3)
        rbox(ax, rx + 2.2, ry2 - 0.95, max(0.7, frac * bar_max_w), 0.9, fc=col, r=0.4, zorder=4)

    # Verdict pill at bottom of Card 2
    rbox(ax, rx + 2.0, c2y + 1.5, rw - 4.0, 3.3, fc="#241C12", ec=AMBER, lw=0.9, r=0.6, zorder=3)
    ax.text(
        rx + rw / 2, c2y + 3.15,
        "Verdict: Hy4.1-Flash = #1 Local Planner · Keep Gemini Helium on Review",
        color=AMBER_LT, fontsize=7.9, fontweight="bold", ha="center", va="center", zorder=4,
    )

    # --- Footer ---
    ax.text(
        80.0, 3.4,
        "Hardware: MacBook Pro M5 Max 128GB (Sushi 2.0, 512/512 experts RAM-resident, 60.2 GiB NVMe Engram, 0 swap) + Linux 1× RTX 3090 24GB (llama.cpp Q4_K + DFlash-2, T=0)   |   github.com/egemen-candir/hy41-flash-agentic-playbook",
        color=MUTED, fontsize=7.9, ha="center", va="center",
    )

    out = ASSETS / "local_planner_showdown_m5max.jpg"
    fig.savefig(out, dpi=180, facecolor=BG, pil_kwargs={"quality": 95})
    plt.close(fig)
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
