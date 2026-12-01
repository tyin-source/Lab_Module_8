# Slide-sized figures for the F1 presentation, redrawn large enough to read when projected.
# No new analysis:
#  - spatial fits: runs the production fit (python/analysis/module_08_angstrom_fit.py, same
#    intervals and defaults as the README command) into a temporary folder, keeps the fitted
#    per-sensor amplitudes and phases, and replots them; kappa's final band comes from
#    data/module_08/analysis/final_parameters.csv.
#  - boundary control: runs module_08_control_fit.analyse on the S18.6-S18.7 rows of
#    data/module_08/intervals_control.csv and replots the last three settled cycles (the same
#    alignment as control_s18_3_7_comparison_groups.png).
#
# Usage (from the repository root): python tools/make_f1_slide_figures.py
# Output: docs/figures/module_08/final/f1_slide_spatial_fits.png, f1_slide_control.png
import csv
import sys
import tempfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "python"))
sys.path.insert(0, str(REPO / "python" / "analysis"))
import angstrom_lib as al  # noqa: E402
import module_08_angstrom_fit as fit  # noqa: E402
import module_08_control_fit as cfit  # noqa: E402

OUT = REPO / "docs" / "figures" / "module_08" / "final" / "f1_slide_spatial_fits.png"
OUT_CONTROL = OUT.with_name("f1_slide_control.png")
# categorical slots 1-4 (blue, orange, aqua, yellow) in fixed order: the selected controller first
CATEGORICAL = ["#257de0", "#f47230", "#00b894", "#f2a600"]
SAME_SETPOINT = [("s18_7_pi100_t2", "PI  $K_p$ 30, $K_i$ 0.3 (selected)"),
                 ("s18_7_pi100", "PI  $K_p$ 6, $K_i$ 0.04"),
                 ("s18_7_p100", "P  $K_p$ 6"),
                 ("s18_6_ff100", "feedforward")]
SELECTED = [("s18_7_pi100_t2", "100 s"), ("s18_7_pi200_sel", "200 s"), ("s18_7_pi300_sel", "300 s")]
# one blue hue, light (fast wave) to dark (slow wave); validated ordinal ramp
COLORS = ["#84b9f3", "#519ced", "#2370cd", "#1757ac", "#0e3d7e"]
INK, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"


def run_production_fit():
    """Run the production analysis exactly as the README does, capturing each interval's
    result row and fit state."""
    captured = []
    original = fit.analyse

    def recording(seg, args, t_inf):
        r, sensors, st = original(seg, args, t_inf)
        captured.append((r, st))
        return r, sensors, st

    fit.analyse = recording
    try:
        with tempfile.TemporaryDirectory() as tmp:
            fit.main(["--intervals", "data/module_08/intervals_production.csv", "--name", "production",
                      "--fig-dir", tmp, "--out-dir", tmp])
    finally:
        fit.analyse = original
    return captured


def final_kappa():
    for row in csv.DictReader(open(REPO / "data" / "module_08" / "analysis" / "final_parameters.csv")):
        if row["quantity"].startswith("Thermal diffusivity"):
            return float(row["value"]), float(row["uncertainty"])
    raise SystemExit("kappa not found in final_parameters.csv")


def model_curves(r, st, xs):
    """ln B and phase of the model used, as in plot_spatial_all; returns (ln, phase) on xs
    and their values at x = 0 (the fitted base)."""
    sp, fsp, L = st["sp"], st["fsp"], st["L"]
    if r["model_used"] == "finite" and fsp is not None:
        A = al.finite_amplitude(xs, fsp.q, fsp.qp, L)
        return fsp.lnB0 + np.log(np.abs(A)), fsp.phi0 + np.unwrap(np.angle(A)), fsp.lnB0, fsp.phi0
    ln = sp.amp_fit.intercept - sp.q * xs
    ph = sp.phase_fit.intercept - sp.qp * xs
    return ln, ph, sp.amp_fit.intercept, sp.phase_fit.intercept


def style(axes):
    for ax in axes:
        ax.grid(True, color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)


def control_figure():
    """Last three settled cycles of the TEC temperature (minus its mean) against the
    requested 16 C swing: every method at 100 s, then the selected gains at 100-300 s."""
    wanted = {label for label, _ in SAME_SETPOINT + SELECTED}
    intervals = al.read_intervals(REPO / "data" / "module_08" / "intervals_control.csv")
    fits = {}
    for iv in intervals:
        if iv.label in wanted:
            r, f = cfit.analyse(al.select_segment(iv), None, None)
            fits[iv.label] = (r, f)
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 3.7), sharey=True)
    x = np.linspace(0, 3, 400)
    for ax in axes:
        ax.plot(x, 16 * np.cos(2 * np.pi * x), color=MUTED, lw=1.6, ls="--", label="requested, ±16 °C")
        ax.axhline(0, color=MUTED, lw=0.6)
    for (label, text), col in zip(SAME_SETPOINT, CATEGORICAL):
        r, f = fits[label]
        xs, ys = cfit._three_cycles(f)
        axes[0].plot(xs, ys, color=col, lw=2.4, label=text)
    for (label, text), col in zip(SELECTED, [COLORS[0], COLORS[2], COLORS[4]]):
        r, f = fits[label]
        xs, ys = cfit._three_cycles(f)
        axes[1].plot(xs, ys, color=col, lw=2.4,
                     label=f"{text}: ratio {r['amp_ratio']:.2f}, lag {r['TEC_lag_deg']:.0f}°")
    axes[0].set_title("Same 100 s setpoint, four controllers", loc="left", fontsize=13)
    axes[1].set_title("Selected PI at three periods", loc="left", fontsize=13)
    axes[0].set_ylabel("TEC − its mean (°C)")
    for ax in axes:
        ax.set_xlabel("cycles")
        ax.set_ylim(-17, 27)
        ax.set_yticks([-15, -10, -5, 0, 5, 10, 15])
        ax.legend(fontsize=10.5, frameon=False, loc="upper left", ncol=2, handlelength=1.4,
                  columnspacing=0.8, labelspacing=0.25, borderaxespad=0.1)
    style(axes)
    fig.tight_layout(w_pad=1.0)
    fig.savefig(OUT_CONTROL, dpi=220)
    plt.close(fig)
    print(OUT_CONTROL.relative_to(REPO))


def main():
    plt.rcParams.update({"font.size": 13, "axes.labelsize": 13, "xtick.labelsize": 12,
                         "ytick.labelsize": 12, "font.family": "DejaVu Sans",
                         "axes.edgecolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
                         "axes.labelcolor": INK, "text.color": INK})
    control_figure()
    captured = run_production_fit()
    k_mc, k_sig = final_kappa()
    fig, axes = plt.subplots(1, 3, figsize=(10.2, 3.6), gridspec_kw={"width_ratios": [1, 1, 0.82]})
    xs = np.linspace(0, 0.106, 200)
    sx_cm = al.POSITION_UNCERTAINTY_MM / 10
    periods, kap, ksig = [], [], []
    for (r, st), col in zip(captured, COLORS):
        sp = st["sp"]
        ln, ph, ln0, ph0 = model_curves(r, st, xs)
        lab = f"{r['period_s']:.0f} s"
        axes[0].plot(100 * xs, ln - ln0, color=col, lw=2, zorder=2)
        axes[0].errorbar(100 * sp.x, sp.lnB - ln0, yerr=sp.sigma_lnB, xerr=sx_cm, fmt="o", ms=7, color=col,
                         mec="white", mew=1.2, elinewidth=1.2, capsize=0, zorder=3, label=lab)
        axes[1].plot(100 * xs, -(ph - ph0), color=col, lw=2, zorder=2)
        axes[1].errorbar(100 * sp.x, -(sp.phase - ph0), yerr=sp.sigma_phase, xerr=sx_cm, fmt="o", ms=7,
                         color=col, mec="white", mew=1.2, elinewidth=1.2, capsize=0, zorder=3, label=lab)
        periods.append(r["period_s"])
        kap.append(1e5 * r["kappa_used"])
        ksig.append(1e5 * r["kappa_used_sigma"])

    axes[0].set_title("Amplitude decays: slope $-q$", loc="left", fontsize=13)
    axes[0].set_ylabel(r"$\ln(B/B_0)$")
    axes[1].set_title("Phase lags: slope $q'$", loc="left", fontsize=13)
    axes[1].set_ylabel("lag behind base (rad)")
    for ax in axes[:2]:
        ax.set_xlabel("position $x$ (cm)")
        ax.set_xlim(-0.5, 11)
    axes[1].legend(title="period", fontsize=11, title_fontsize=11, frameon=False, loc="upper left",
                   handletextpad=0.2, labelspacing=0.3)

    ax = axes[2]
    ax.axhspan(k_mc - k_sig, k_mc + k_sig, color="#cce3fd", lw=0, zorder=1)
    ax.axhline(k_mc, color="#1b64be", lw=1.5, zorder=2)
    for p, k, s, col in zip(periods, kap, ksig, COLORS):
        ax.errorbar(p, k, yerr=s, fmt="o", ms=8, color=col, mec="white", mew=1.2, elinewidth=1.5,
                    capsize=0, zorder=3)
    ax.text(530, k_mc + k_sig + 0.10, f"Monte Carlo: {k_mc:.2f} ± {k_sig:.2f}", ha="right", va="bottom",
            fontsize=11, color=INK)
    ax.set_title(r"$\kappa=\omega/2qq'$ at each period", loc="left", fontsize=13)
    ax.set_ylabel(r"$\kappa$ ($10^{-5}$ m$^2$/s)")
    ax.set_xlabel("forcing period (s)")
    ax.set_xticks(periods)
    ax.set_xlim(50, 550)
    ax.set_ylim(k_mc - 2.4 * k_sig, k_mc + 2.9 * k_sig)

    style(axes)
    fig.tight_layout(w_pad=1.2)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, dpi=220)
    plt.close(fig)
    print(OUT.relative_to(REPO))


if __name__ == "__main__":
    main()
