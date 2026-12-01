# Instrument development, Modules 4-7, in one figure for the final analysis:
#   (a) Module 4: open-loop steady temperature vs signed PWM (heating and cooling slopes)
#   (b) Module 5: P-only control leaves a droop that falls as 1/(1 + chi Kp)
#   (c) Module 6: P vs PI step responses (integral action removes the droop)
#   (d) Module 7: stationary fin profile, finite insulated-tip vs semi-infinite fit
# Source data: data/history/ (copies from the Module 4-7 repositories; see its README).
#
# Usage (from the repository root): python tools/make_history_figure.py
# Output: docs/figures/module_08/final/final_instrument_history.png
import csv
import math
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO / "python"), str(REPO / "python" / "analysis")]
import angstrom_lib as al  # noqa: E402

HIST = REPO / "data" / "history"
OUT = REPO / "docs" / "figures" / "module_08" / "final"


def rows(path):
    with open(path, newline="") as fh:
        return list(csv.DictReader(fh))


def panel_m4(ax):
    r = rows(HIST / "module_04" / "part4_steady_state.csv")
    u = np.array([float(x["signed_pwm"]) for x in r])
    T = np.array([float(x["steady_temperature_C"]) for x in r])
    heat, cool = u >= 0, u <= 0
    ph = np.polyfit(u[heat], T[heat], 1)
    pc = np.polyfit(u[cool], T[cool], 1)
    ax.plot(u[heat], T[heat], "o", color="#eb6834", ms=5)
    ax.plot(u[cool], T[cool], "s", color="#2a78d6", ms=5)
    uu = np.linspace(0, u.max(), 2)
    ax.plot(uu, np.polyval(ph, uu), color="#eb6834", lw=1.4,
            label=f"heating: $\\chi_H$ = {ph[0]:.3f} °C/PWM")
    uu = np.linspace(u.min(), 0, 2)
    ax.plot(uu, np.polyval(pc, uu), color="#2a78d6", lw=1.4,
            label=f"cooling: $\\chi_C$ = {pc[0]:.3f} °C/PWM")
    ax.set_xlabel("signed PWM (count; + heat, − cool)", fontsize=8.5)
    ax.set_ylabel("steady TEC temperature (°C)", fontsize=8.5)
    ax.set_title(f"(a) Module 4: open-loop calibration, r = {ph[0] / pc[0]:.2f}", fontsize=9,
                 loc="left")
    ax.legend(fontsize=7.5, frameon=False, loc="upper left")
    return ph[0], pc[0]


def panel_m5(ax, chi_h):
    r = [x for x in rows(HIST / "module_05" / "p_runs_summary.csv")
         if x["part"] in ("droop", "highgain") and float(x["setpoint_C"]) == 30.0]
    kp = np.array([float(x["Kp"]) for x in r])
    meas = np.array([float(x["droop_C"]) for x in r])
    tamb = np.array([float(x["t_amb_C"]) for x in r])
    k = np.logspace(math.log10(0.3), math.log10(50), 200)
    lo, hi = tamb.min(), tamb.max()
    ax.fill_between(k, (30 - hi) / (1 + chi_h * k), (30 - lo) / (1 + chi_h * k), color="#2a78d6",
                    alpha=0.18, lw=0, label="model $(T_{set}-T_{amb})/(1+\\chi_H K_p)$")
    ax.plot(kp, meas, "o", color=al.INK, ms=5, label="measured, $T_{set}$ = 30 °C")
    ax.set_xscale("log")
    ax.set_xlabel("$K_p$ (PWM/°C)", fontsize=8.5)
    ax.set_ylabel("droop $T_{set}-T_{ss}$ (°C)", fontsize=8.5)
    ax.set_title("(b) Module 5: P-only control leaves a droop", fontsize=9, loc="left")
    ax.legend(fontsize=7.5, frameon=False, loc="upper right")


def read_m6(name):
    r = rows(HIST / "module_06" / name)
    keys = ("time_s", "temperature_C", "setpoint_C", "control_on")
    return {k: np.array([float(x[k]) for x in r]) for k in keys}


def panel_m6(ax):
    runs = [("p_20261018-054301_Kp8_Ki0_T30-35.csv", "P, $K_p$ 8", "#7fb2ea"),
            ("p_20261018-062146_Kp32_Ki0_T30-35.csv", "P, $K_p$ 32", "#2a78d6"),
            ("pi_20261018-072600_Kp6_Ki0.08_T30-35.csv", "PI, $K_p$ 6, $K_i$ 0.08", "#eb6834")]
    for name, label, col in runs:
        d = read_m6(name)
        on = d["control_on"] == 1
        t, T, s = d["time_s"][on], d["temperature_C"][on], d["setpoint_C"][on]
        up = np.flatnonzero(np.diff(s) > 0)[0] + 1            # the 30 -> 35 C step
        nxt = np.flatnonzero(np.diff(s) != 0)
        end = nxt[nxt >= up][0] if np.any(nxt >= up) else len(t) - 1
        sel = slice(up, end + 1)
        ax.plot(t[sel] - t[up], T[sel], color=col, lw=1.5, label=label)
    ax.axhline(35, color=al.REFERENCE_COLOR, ls="--", lw=1, label="setpoint 35 °C")
    ax.set_xlim(0, 400)
    ax.set_xlabel("time after the 30 → 35 °C step (s)", fontsize=8.5)
    ax.set_ylabel("TEC temperature (°C)", fontsize=8.5)
    ax.set_title("(c) Module 6: integral action removes the droop", fontsize=9, loc="left")
    ax.legend(fontsize=7.5, frameon=False, loc="lower right")


def read_m7(name):
    r = rows(HIST / "module_07" / name)
    cols = ("time_s", "rod1_C", "rod2_C", "rod3_C", "rod4_C", "rod5_C")
    out = {}
    for k in cols:
        out[k] = np.array([float(x[k]) if x[k] not in ("", "nan") else np.nan for x in r])
    return out


def panel_m7(ax):
    """Module 7 Run 2, as in module_07_stationary_fit.py: baseline 534-834 s of the separate
    baseline file, average of the last 5 min before t = 2230 s, hole positions 0, 5.0, 10.2,
    15.3, 20.4 cm (+-1.3 mm), L = 26.90 cm, 0.05 K floor."""
    run, base = read_m7("rod_20261111-101158.csv"), read_m7("rod_20261111-111314.csv")
    cols = ["rod1_C", "rod2_C", "rod3_C", "rod4_C", "rod5_C"]
    x = np.array([0.0, 5.0, 10.2, 15.3, 20.4]) / 100
    L, dx = 0.2690, 1.3e-3
    tb, t = base["time_s"], run["time_s"]
    inb = (tb >= 534) & (tb <= 834)
    ina = (t > 2230 - 300) & (t <= 2230)
    theta, sig = [], []
    for c in cols:
        b = base[c][inb][~np.isnan(base[c][inb])]
        v = run[c][ina][~np.isnan(run[c][ina])]
        theta.append(v.mean() - b.mean())
        sig.append(math.hypot(v.std(ddof=1) / math.sqrt(len(v)), b.std(ddof=1) / math.sqrt(len(b))))
    theta, sig = np.array(theta), np.hypot(np.array(sig), 0.05)

    def fin(xx, th0, m):
        return th0 * np.cosh(m * (L - xx)) / np.cosh(m * L)

    def semi(xx, th0, m):
        return th0 * np.exp(-m * xx)

    p, _ = curve_fit(fin, x, theta, p0=[theta[0], 5], sigma=sig, absolute_sigma=True)
    slope = np.abs(p[0] * p[1] * np.sinh(p[1] * (L - x)) / np.cosh(p[1] * L))
    s = np.hypot(sig, slope * dx)
    pf, cf = curve_fit(fin, x, theta, p0=p, sigma=s, absolute_sigma=True)
    ps, cs = curve_fit(semi, x, theta, p0=p, sigma=s, absolute_sigma=True)
    xx = np.linspace(0, L, 200)
    ax.errorbar(100 * x, theta, xerr=100 * dx, yerr=s, fmt="o", color=al.INK, ms=4, capsize=2,
                label="Run 2, stationary means")
    ax.plot(100 * xx, fin(xx, *pf), color="#1baf7a", lw=1.6,
            label=f"finite insulated tip: m = {pf[1]:.2f} $\\pm$ {math.sqrt(cf[1, 1]):.2f} m$^{{-1}}$")
    ax.plot(100 * xx, semi(xx, *ps), color="#eb6834", ls="--", lw=1.3,
            label=f"semi-infinite: m = {ps[1]:.2f} m$^{{-1}}$ (rejected)")
    ax.set_xlabel("x from the first hole (cm)", fontsize=8.5)
    ax.set_ylabel("$\\theta = T - T_\\infty$ (K)", fontsize=8.5)
    ax.set_title(f"(d) Module 7: stationary fin, mL = {pf[1] * L:.2f}", fontsize=9, loc="left")
    ax.legend(fontsize=7.5, frameon=False, loc="upper right")
    return pf[1], math.sqrt(cf[1, 1])


def main():
    fig, axes = plt.subplots(2, 2, figsize=(10.5, 7.2))
    chi_h, chi_c = panel_m4(axes[0, 0])
    panel_m5(axes[0, 1], chi_h)
    panel_m6(axes[1, 0])
    m, s_m = panel_m7(axes[1, 1])
    for a in axes.flat:
        al.style_axes(a)
    fig.tight_layout(h_pad=1.2, w_pad=1.5)
    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / "final_instrument_history.png"
    fig.savefig(out, dpi=200)
    plt.close(fig)
    print(f"chi_H = {chi_h:.3f}, chi_C = {chi_c:.3f} C/PWM, r = {chi_h / chi_c:.2f}; "
          f"Module 7 m = {m:.3f} +- {s_m:.3f} 1/m")
    print(out)


if __name__ == "__main__":
    main()
