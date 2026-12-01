# Figures for the final thermal-transport analysis (F1 write-up and slides) that the
# analysis scripts do not already make:
#   docs/figures/module_08/final/final_apparatus_chain.png   instrument and control chain
#   docs/figures/module_08/final/final_production_record.png the whole production run
#
# Usage (from the repository root): python tools/make_final_figures.py
import csv
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO / "python"), str(REPO / "python" / "analysis")]
import angstrom_lib as al  # noqa: E402
from module_08_common import read_run_csv  # noqa: E402

OUT = REPO / "docs" / "figures" / "module_08" / "final"
DATA = REPO / "data" / "module_08"


def box(ax, x, y, w, h, title, lines, color):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.012,rounding_size=0.02",
                                fc=color, ec=al.INK_2, lw=1.0))
    ax.text(x + w / 2, y + h - 0.03, title, ha="center", va="top", fontsize=10.5, weight="bold",
            color=al.INK)
    ax.text(x + w / 2, y + h - 0.085, "\n".join(lines), ha="center", va="top", fontsize=8.2,
            color=al.INK_2, linespacing=1.35)


def arrow(ax, p, q, text="", side=0.025, rad=0.0, color=None):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=13, lw=1.4,
                                 color=color or al.INK_2, connectionstyle=f"arc3,rad={rad}"))
    if text:
        ax.text((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + side, text, ha="center", va="bottom",
                fontsize=7.8, color=al.INK_2)


def apparatus():
    fig, ax = plt.subplots(figsize=(12.0, 5.6))
    ax.set_xlim(0, 1.20)
    ax.set_ylim(0, 0.70)
    ax.axis("off")
    blue, green, orange, violet = "#e3eefb", "#e2f5ec", "#fdeadf", "#ecebfb"
    box(ax, 0.01, 0.42, 0.23, 0.26, "Python GUI (PC)",
        ["settings, START/STOP,", "heartbeat HB every record", "live plots of all channels",
         "saves raw CSV + _meta.txt"], violet)
    box(ax, 0.36, 0.38, 0.28, 0.30, "Arduino Uno",
        ["T_set = 40 + 16 sin(2\u03c0t/\u03c4) \u00b0C", "PI: u = Kp e + Ki \u222be dt",
         "Kp 30 PWM/\u00b0C, Ki 0.3 PWM/(\u00b0C s)", "cooling \u00d7 r, clamp \u00b1255",
         "safety: TEC \u2264 60, T1 \u2264 56 \u00b0C", "stop if no HB for 3 s"], blue)
    box(ax, 0.765, 0.46, 0.17, 0.22, "H-bridge",
        ["pins 9 / 10 (PWM)", "sign: heat or cool", "|u|: duty cycle"], orange)
    box(ax, 1.00, 0.46, 0.19, 0.22, "TEC",
        ["Peltier element", "clamped to the", "rod base"], orange)
    box(ax, 0.36, 0.06, 0.28, 0.22, "6 thermistors \u2192 ADC",
        ["NTC 100 k\u03a9, \u03b2 = 4540 K, A0\u2013A5", "100 k\u03a9 dividers, 10-bit ADC",
         "500 samples averaged per 1 s record"], green)
    # rod with the TEC at its base
    x0, x1, yb, hr = 0.765, 1.19, 0.15, 0.05
    ax.add_patch(Rectangle((x0, yb), x1 - x0, hr, fc="#d9d8d2", ec=al.INK_2, lw=1.0))
    ax.add_patch(Rectangle((x0 - 0.02, yb - 0.02), 0.02, hr + 0.04, fc="#f2c6ad", ec=al.INK_2, lw=1.0))
    for i, x in enumerate([0.0, 2.4, 5.0, 7.6, 10.2]):
        px = x0 + 0.012 + (x1 - x0 - 0.02) * x / 26.9
        ax.plot([px], [yb + hr / 2], "o", ms=5.5, color=al.SENSOR_COLORS[f"T{i + 1}_C"])
        ax.text(px, yb - 0.035, f"T{i + 1}", ha="center", fontsize=7.8, color=al.INK_2)
    ax.text((x0 + x1) / 2, 0.055, "6061 Al rod, d = 12.7 mm, L = 26.9 cm, insulated tip\n"
            "sensors at x = 0, 2.4, 5.0, 7.6, 10.2 cm (\u00b11.3 mm)", ha="center", va="top",
            fontsize=7.8, color=al.INK_2)
    # arrows and labels
    arrow(ax, (0.24, 0.60), (0.36, 0.60), "USB serial", 0.01)
    arrow(ax, (0.36, 0.48), (0.24, 0.48), "DATA, EVENT", -0.045)
    arrow(ax, (0.64, 0.57), (0.765, 0.57), "signed PWM", 0.01)
    arrow(ax, (0.935, 0.57), (1.00, 0.57))
    arrow(ax, (1.095, 0.46), (x0 - 0.005, yb + hr + 0.025), rad=-0.25)
    ax.text(0.80, 0.37, "heat flux into the rod base\n\u2192 measured boundary T1(t)",
            fontsize=8.2, color=al.INK, ha="center", weight="bold")
    arrow(ax, (x0 - 0.02, yb + 0.005), (0.64, yb + 0.005), "readings", 0.01)
    arrow(ax, (0.50, 0.28), (0.50, 0.38))
    ax.text(0.51, 0.325, "every 1 s", fontsize=7.8, color=al.INK_2, va="center")
    ax.text(0.01, 0.33, "Feedback uses the TEC thermistor.\nThe Angstrom analysis uses the rod\n"
            "temperatures T1\u2013T5; the measured\nT1 (x = 0) is the boundary condition.",
            fontsize=8.2, color=al.INK, va="top", linespacing=1.4)
    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / "final_apparatus_chain.png"
    fig.savefig(out, dpi=200, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)
    return out


def production_record():
    run = DATA / "angstrom_20261117-161210.csv"
    d = read_run_csv(run)
    t = d["time_s"] / 3600
    ivs = [r for r in csv.DictReader((DATA / "analysis" / "angstrom_production.csv").open())]
    fig, ax = plt.subplots(figsize=(11.5, 3.6))
    ax.plot(t, d["setpoint_C"], color=al.REFERENCE_COLOR, lw=0.6, alpha=0.6, label="setpoint")
    for c, lab in [("TEC_C", "TEC"), ("T1_C", "T1 (x = 0)"), ("T2_C", "T2"), ("T3_C", "T3"),
                   ("T4_C", "T4"), ("T5_C", "T5 (x = 10.2 cm)")]:
        ax.plot(t, d[c], color=al.SENSOR_COLORS[c], lw=0.8, label=lab)
    for r in ivs:
        if Path(r["file"]).name != run.name:
            continue
        t0, t1 = float(r["t_start_s"]) / 3600, float(r["t_end_s"]) / 3600
        ax.axvspan(t0, t1, color=al.GRID, alpha=0.7, lw=0)
        ax.text((t0 + t1) / 2, 59, f"{r['label'][1:]} s: fit interval", ha="center", fontsize=8,
                color=al.INK_2)
    ax.set_ylim(15, 62)
    ax.set_xlabel("time since start (h), run angstrom_20261117-161210", fontsize=9)
    ax.set_ylabel("temperature (°C)", fontsize=9)
    ax.legend(fontsize=7.5, frameon=False, ncol=7, loc="lower left")
    al.style_axes(ax)
    fig.tight_layout()
    out = OUT / "final_production_record.png"
    fig.savefig(out, dpi=200)
    plt.close(fig)
    return out


if __name__ == "__main__":
    print(apparatus())
    print(production_record())
