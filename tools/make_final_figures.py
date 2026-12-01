# Figures for the final thermal-transport analysis (F1 write-up and slides) that the
# analysis scripts do not already make:
#   docs/figures/module_08/final/final_apparatus_chain.png   instrument and control chain
#   docs/figures/module_08/final/final_apparatus_photo.png   labelled photograph (Module 7 setup)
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


def box(ax, x, y, w, h, title, lines, color, fs=10.2):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.012,rounding_size=0.02",
                                fc=color, ec=al.INK_2, lw=1.0))
    ax.text(x + w / 2, y + h - 0.025, title, ha="center", va="top", fontsize=fs + 2.6, weight="bold",
            color=al.INK)
    ax.text(x + w / 2, y + h - 0.08, "\n".join(lines), ha="center", va="top", fontsize=fs,
            color=al.INK_2, linespacing=1.3)


def arrow(ax, p, q, text="", side=0.025, rad=0.0, color=None, fs=9.4):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=15, lw=1.6,
                                 color=color or al.INK_2, connectionstyle=f"arc3,rad={rad}"))
    if text:
        ax.text((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + side, text, ha="center", va="bottom",
                fontsize=fs, color=al.INK_2)


def apparatus():
    """Instrument chain with the real parts (Modules 1-8); the rod stands vertically on the TEC."""
    fig, ax = plt.subplots(figsize=(12.4, 6.2))
    ax.set_xlim(0, 1.32)
    ax.set_ylim(0, 0.72)
    ax.axis("off")
    blue, green, orange, violet = "#e3eefb", "#e2f5ec", "#fdeadf", "#ecebfb"
    box(ax, 0.01, 0.44, 0.22, 0.26, "Python GUI (PC)",
        ["PySide6 + pyqtgraph", "settings, START/STOP", "heartbeat each record",
         "CSV + metadata per run"], violet)
    box(ax, 0.31, 0.40, 0.29, 0.30, "Arduino Uno",
        ["T_set = 40 + 16 sin(2\u03c0t/\u03c4) \u00b0C", "PI: u = Kp e + Ki \u222be dt",
         "Kp = 30 PWM/\u00b0C", "Ki = 0.3 PWM/(\u00b0C s)", "cooling \u00d7 r = 2.82, clamp \u00b1255",
         "limits: TEC 60, T1 56 \u00b0C; HB 3 s"], blue)
    box(ax, 0.31, 0.03, 0.29, 0.27, "6 thermistors \u2192 ADC",
        ["TDK B57861S: 100 k\u03a9, B 4540 K", "2.41 mm bead, \u03c4 \u2248 15 s (air)",
         "100 k\u03a9 dividers \u2192 A0\u2013A5", "10-bit ADC: 4.88 mV per count",
         "500 readings averaged per 1 s"], green)
    box(ax, 1.07, 0.42, 0.22, 0.27, "BTS7960 H-bridge",
        ["12 V supply, 10 A limit", "sign of u: heat or cool", "|u|: duty cycle"], orange)
    box(ax, 1.07, 0.06, 0.22, 0.27, "Laird TEC",
        ["CP14-127-045 Peltier", "thermal switch \u2248 70 \u00b0C", "heat exchanger (pump +", "fans) under the rod base"], orange)
    # vertical rod on the TEC, heat exchanger below
    xr, wr, y0, y1 = 0.83, 0.032, 0.115, 0.58
    ax.add_patch(Rectangle((xr - 0.035, 0.035), wr + 0.07, 0.055, fc="#c9c8c2", ec=al.INK_2, lw=1.0))
    ax.text(xr + wr / 2, 0.0625, "heat exch.", ha="center", va="center", fontsize=8.0, color=al.INK)
    ax.add_patch(Rectangle((xr - 0.02, 0.09), wr + 0.04, 0.025, fc="#f2c6ad", ec=al.INK_2, lw=1.0))
    ax.text(xr - 0.025, 0.1025, "TEC", ha="right", va="center", fontsize=7.2, color=al.INK_2)
    ax.add_patch(Rectangle((xr, y0), wr, y1 - y0, fc="#d9d8d2", ec=al.INK_2, lw=1.0))
    off, span = 1.76, 28.66        # TEC end to the first hole; overall rod length (cm)
    for i, x in enumerate([0.0, 2.4, 5.0, 7.6, 10.2]):
        py = y0 + (y1 - y0) * (off + x) / span
        ax.add_patch(Rectangle((xr - 0.004, py - 0.008), wr + 0.008, 0.016, fc="#3b5bd6",
                               ec="none", alpha=0.55))
        ax.plot([xr + wr / 2], [py], "o", ms=4.5, color=al.SENSOR_COLORS[f"T{i + 1}_C"])
        ax.text(xr + wr + 0.012, py, f"T{i + 1}  {x:g} cm", va="center", fontsize=9.2,
                color=al.INK_2)
    ax.text(xr + wr + 0.012, 0.47, "6061-T6 rod,\nvertical\nd = 12.7 mm\nL = 26.9 cm\n(T1 to tip)",
            va="center", fontsize=9.2, color=al.INK, linespacing=1.25)
    ax.text(xr + wr / 2, y1 + 0.006, "insulated tip", ha="center", va="bottom", fontsize=7.2,
            color=al.INK_2)
    ax.text(xr + wr + 0.012, 0.355, "blue: tape\nover probes", va="center",
            fontsize=8.6, color="#3b5bd6")
    # arrows and labels
    arrow(ax, (0.23, 0.60), (0.31, 0.60), "USB\nserial", 0.008, fs=8.6)
    arrow(ax, (0.31, 0.52), (0.23, 0.52), "DATA,\nEVENT", -0.075, fs=8.6)
    arrow(ax, (0.60, 0.645), (1.07, 0.645), "signed PWM u: 490 Hz on pins 9 / 10", 0.01)
    arrow(ax, (1.18, 0.42), (1.18, 0.33))
    ax.text(1.19, 0.375, "TEC current", fontsize=9.4, color=al.INK_2, va="center")
    arrow(ax, (1.07, 0.10), (xr + wr + 0.022, 0.1025))
    ax.text(0.985, 0.092, "heat in / out\nof the rod base", fontsize=9.0, color=al.INK, ha="center",
            va="top")
    arrow(ax, (xr - 0.006, 0.24), (0.60, 0.17), rad=0.1)
    ax.text(0.71, 0.235, "rod + TEC\ntemperatures", fontsize=9.4, color=al.INK_2, ha="center",
            va="bottom")
    arrow(ax, (0.455, 0.30), (0.455, 0.40))
    ax.text(0.465, 0.35, "every 1 s", fontsize=9.4, color=al.INK_2, va="center")
    ax.text(0.01, 0.38, "Feedback: thermistor in the\nTEC base. Analysis: rod\ntemperatures T1\u2013T5, with the\n"
            "measured T1 (x = 0) as the\nboundary condition.",
            fontsize=10.0, color=al.INK, va="top", linespacing=1.35)
    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / "final_apparatus_chain.png"
    fig.savefig(out, dpi=200, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)
    return out


def apparatus_photo():
    """Module 7 photograph of the apparatus with the main parts labelled. In Module 7 the rod
    thermistors sat in holes 1, 5, 7, 8, 9; Module 8 moved T2-T5 to holes 3, 5, 6, 7."""
    img = plt.imread(OUT / "photos" / "m07_apparatus_wiring.jpg")
    h, w = img.shape[:2]
    fig, ax = plt.subplots(figsize=(8.0, 8.0 * h / w))
    ax.imshow(img)
    ax.axis("off")
    labels = [("6061-T6 rod, vertical;\nprobes under blue tape", (1000, 140), (838, 250)),
              ("12 V supply", (1240, 470), (1200, 640)),
              ("TEC under the white block;\nheat exchanger (pump + fans) below", (300, 520), (745, 640)),
              ("breadboard: 100 k\u03a9 dividers", (300, 770), (650, 790)),
              ("BTS7960 H-bridge", (1250, 1000), (1150, 850)),
              ("Arduino Uno", (560, 990), (880, 960))]
    for text, xy_text, xy in labels:
        ax.annotate(text, xy=xy, xytext=xy_text, fontsize=8.5, color=al.INK, ha="center",
                    va="center", bbox=dict(boxstyle="round,pad=0.3", fc="white", ec=al.INK_2, lw=0.8,
                                           alpha=0.92),
                    arrowprops=dict(arrowstyle="-|>", color="#d62728", lw=1.4))
    out = OUT / "final_apparatus_photo.png"
    fig.savefig(out, dpi=200, bbox_inches="tight", pad_inches=0.02)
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
    print(apparatus_photo())
    print(production_record())
