# Module 8, Part II: final parameter table, Monte Carlo uncertainty, and physical checks.
#
# Inputs (written by module_08_angstrom_fit.py, nothing is refitted from the raw files):
#   data/module_08/analysis/angstrom_production.csv          one row per forcing period
#   data/module_08/analysis/angstrom_production_sensors.csv  per-sensor amplitude and phase
#
# What it does
#   1. Monte Carlo propagation (default 4000 draws). Each draw
#        - moves every sensor by its own position error (+-1.3 mm, Gaussian), the SAME
#          offsets at all five periods (one probe per hole for the whole production run),
#        - draws the analysis length L (+-0.5 mm), the rod diameter d (+-0.02 mm), and the
#          material properties rho and c,
#        - redraws every ln B_i and unwrapped phase phi_i from its fit uncertainty
#          (independently per period),
#        - refits q and q' at every period with the model used in Part I (semi-infinite
#          at 100 s, finite insulated tip from 200 s on), converts to kappa and nu, and
#          combines the five periods with the statistical weights of the nominal fit,
#        - gives k = kappa rho c and h = nu rho c d / 4.
#      Because the position offsets are shared by all periods, the combined value keeps
#      the position error instead of averaging it down.
#   2. Error budget: the same propagation with one source switched on at a time.
#   3. Physical and model checks with the final parameters: accepted k for 6061, expected
#      h for natural convection plus radiation, stationary m^2 against nu/kappa, h from the
#      stationary profile, mL, the finite-length bound at T5, and the transverse Biot number.
#
# Outputs
#   data/module_08/analysis/final_parameters.csv   the Stage 1 table (value, uncertainty, unit, source)
#   data/module_08/analysis/final_mc_budget.csv    error budget for kappa, nu, k, h
#   docs/figures/module_08/final_k_h_mc.png        Monte Carlo distributions and accepted ranges
#
# Usage (from the repository root):
#   python python/analysis/module_08_final_analysis.py [--draws 4000] [--seed 39]

import argparse
import csv
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import angstrom_lib as al  # noqa: E402

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ANALYSIS = al.REPO_ROOT / "data" / "module_08" / "analysis"
FIGS = al.REPO_ROOT / "docs" / "figures" / "module_08"

# Material and geometry inputs (value, standard uncertainty, unit, source)
RHO = (2700.0, 10.0, "kg/m^3", "6061-T6: 2.70 g/cm^3 (ASM/Aluminum Association typical); +-10 for alloy range")
C_P = (896.0, 10.0, "J/(kg K)", "6061: 0.896 J/(g C) (ASM/AA typical); +-10 covers 25-40 C")
D_ROD = (12.70e-3, 0.02e-3, "m", "caliper, Module 7")
L_ROD = (26.90e-2, 0.05e-2, "m", "first hole to tip, Module 7")
SIGMA_X = 1.3e-3      # m, half the 2.5 mm hole diameter (probe position inside the hole)
# Accepted conductivity of 6061 by temper (ASM Handbook Vol. 2; MatWeb)
# The course handout specifies 6061-T6. Typical values at 77 F (Aluminum Association / ASM data,
# also Kaiser and Protolabs sheets): T6 167, T451 154, O (annealed) 180 W/(m K).
K_ACCEPTED = {"6061-T6": 167.0, "6061-T451": 154.0, "6061-O": 180.0}
ROD_HEIGHT = 0.2866          # m, overall rod length; the rod stands vertically on the TEC
THETA_MEAN = 9.0             # K, rod-averaged excess temperature, theta0 tanh(mL)/(mL) with theta0 = 13 K


def load():
    periods = list(csv.DictReader((ANALYSIS / "angstrom_production.csv").open()))
    sensors = list(csv.DictReader((ANALYSIS / "angstrom_production_sensors.csv").open()))
    out = []
    for p in periods:
        rows = sorted((r for r in sensors if r["label"] == p["label"] and r["status"] == "retained"),
                      key=lambda r: float(r["x_cm"]))
        out.append(dict(
            label=p["label"], period=float(p["period_s"]), omega=float(p["omega_rad_s"]),
            finite=p["model_used"] == "finite",
            sensors=[r["sensor"] for r in rows],
            x=np.array([float(r["x_cm"]) / 100 for r in rows]),
            lnB=np.log([float(r["amp_C"]) for r in rows]),
            s_lnB=np.array([float(r["sigma_lnB"]) for r in rows]),
            ph=np.array([float(r["phase_unwrapped_rel_rad"]) for r in rows]),
            s_ph=np.array([float(r["sigma_phase_fit"]) for r in rows]),
            m=float(p["m_mean_fit_per_m"]), s_m=float(p["m_mean_fit_sigma"]),
            T1_amp=float(p["T1_amp_C"]), n_cycles=int(float(p["n_cycles"])),
            q_used=float(p["q_used"]), qp_used=float(p["qp_used"])))
    return out


def fit_q(per, x, lnB, ph, L):
    """q, q' for one period with the Part I model (no position term: positions are drawn)."""
    af = al.weighted_line(x, lnB, per["s_lnB"])
    pf = al.weighted_line(x, ph, per["s_ph"])
    q, qp = -af.slope, -pf.slope
    if not per["finite"]:
        return q, qp
    sp = al.SpatialFit(per["sensors"], x, lnB, per["s_lnB"], ph, per["s_ph"], af, pf,
                       q, af.sigma_slope, qp, pf.sigma_slope)
    f = al.finite_spatial_fit(sp, L=L, sigma_x_m=0.0)
    return f.q, f.qp


def nominal(data):
    """Nominal fit without position term: values and statistical weights per period."""
    res = []
    for per in data:
        q, qp = fit_q(per, per["x"], per["lnB"], per["ph"], L_ROD[0])
        # statistical spread from a small resampling of the fit inputs only
        rng = np.random.default_rng(7)
        ks, ns = [], []
        for _ in range(400):
            qq, qqp = fit_q(per, per["x"], per["lnB"] + rng.normal(0, per["s_lnB"]),
                            per["ph"] + rng.normal(0, per["s_ph"]), L_ROD[0])
            k_, n_ = per["omega"] / (2 * qq * qqp), per["omega"] / (2 * qq * qqp) * (qq**2 - qqp**2)
            ks.append(k_)
            ns.append(n_)
        kappa = per["omega"] / (2 * q * qp)
        res.append(dict(q=q, qp=qp, kappa=kappa, nu=kappa * (q**2 - qp**2),
                        s_kappa_stat=float(np.std(ks)), s_nu_stat=float(np.std(ns))))
    return res


def birge(values, sigmas):
    """chi^2 of the periods about their weighted mean, and the extra spread (beyond the
    fit uncertainties) that a Birge ratio sqrt(chi^2/dof) > 1 implies for the mean."""
    v, sg = np.asarray(values), np.asarray(sigmas)
    w = 1 / sg**2
    mean = np.sum(w * v) / w.sum()
    chi2 = float(np.sum(w * (v - mean) ** 2))
    dof = len(v) - 1
    s_mean = 1 / math.sqrt(w.sum())
    extra = s_mean * math.sqrt(max(0.0, chi2 / dof - 1))
    return chi2, dof, extra


def monte_carlo(data, nom, draws, seed, stat=True, pos=True, length=True, mat=True):
    rng = np.random.default_rng(seed)
    wk = np.array([1 / n["s_kappa_stat"] ** 2 for n in nom])
    wn = np.array([1 / n["s_nu_stat"] ** 2 for n in nom])
    # period-to-period scatter beyond the fit uncertainties (counted with the statistical part)
    _, _, xk = birge([n["kappa"] for n in nom], [n["s_kappa_stat"] for n in nom])
    _, _, xn = birge([n["nu"] for n in nom], [n["s_nu_stat"] for n in nom])
    nsens = len(data[0]["x"])
    out = {k: np.empty(draws) for k in ("kappa", "nu", "k", "h", "rho", "c", "d")}
    for i in range(draws):
        dx = rng.normal(0, SIGMA_X, nsens) if pos else np.zeros(nsens)   # same at every period
        L = L_ROD[0] + (rng.normal(0, L_ROD[1]) if length else 0.0)
        kap, nus = [], []
        for per in data:
            lnB = per["lnB"] + (rng.normal(0, per["s_lnB"]) if stat else 0)
            ph = per["ph"] + (rng.normal(0, per["s_ph"]) if stat else 0)
            q, qp = fit_q(per, per["x"] + dx, lnB, ph, L)
            kappa = per["omega"] / (2 * q * qp)
            kap.append(kappa)
            nus.append(kappa * (q**2 - qp**2))
        kappa = float(np.sum(wk * kap) / wk.sum()) + (rng.normal(0, xk) if stat else 0.0)
        nu = float(np.sum(wn * nus) / wn.sum()) + (rng.normal(0, xn) if stat else 0.0)
        rho = RHO[0] + (rng.normal(0, RHO[1]) if mat else 0.0)
        c = C_P[0] + (rng.normal(0, C_P[1]) if mat else 0.0)
        d = D_ROD[0] + (rng.normal(0, D_ROD[1]) if mat else 0.0)
        out["kappa"][i], out["nu"][i] = kappa, nu
        out["k"][i], out["h"][i] = kappa * rho * c, nu * rho * c * d / 4
        out["rho"][i], out["c"][i], out["d"][i] = rho, c, d
    return out


def summary(a):
    lo, med, hi = np.percentile(a, [15.865, 50, 84.135])
    return float(np.mean(a)), float(np.std(a)), float(med), float(lo), float(hi)


AIR = dict(nu=1.589e-5, alpha=2.25e-5, k=0.0263, Pr=0.707)   # air near 300 K (Incropera Table A.4)
SIGMA_SB = 5.670e-8


def still_air_h(d, height, dT, T_inf):
    """Expected h for the vertical rod in still air: natural convection bracketed by the
    vertical flat plate of the rod's height (Churchill-Chu; a lower bound, because the transverse
    curvature of a slender rod raises h) and the Churchill-Chu cylinder correlation on the
    diameter (curvature-dominated upper estimate); radiation for bare aluminum (emissivity 0.05)
    and for painter's tape (0.9)."""
    beta = 1 / (T_inf + dT / 2 + 273.15)
    nu, al_, ka, Pr = AIR["nu"], AIR["alpha"], AIR["k"], AIR["Pr"]
    Ra_H = 9.81 * beta * dT * height**3 / (nu * al_)
    Nu_plate = (0.825 + 0.387 * Ra_H ** (1 / 6) / (1 + (0.492 / Pr) ** (9 / 16)) ** (8 / 27)) ** 2
    Ra_d = 9.81 * beta * dT * d**3 / (nu * al_)
    Nu_cyl = (0.60 + 0.387 * Ra_d ** (1 / 6) / (1 + (0.559 / Pr) ** (9 / 16)) ** (8 / 27)) ** 2
    Ts, Ti = T_inf + dT + 273.15, T_inf + 273.15
    h_rad = lambda eps: eps * SIGMA_SB * (Ts**2 + Ti**2) * (Ts + Ti)  # noqa: E731
    return dict(Ra_H=Ra_H, Ra_d=Ra_d, h_plate=Nu_plate * ka / height, h_cyl=Nu_cyl * ka / d,
                h_rad_bare=h_rad(0.05), h_rad_tape=h_rad(0.9), h_rad=h_rad)


def forced_h(U, d):
    """Churchill-Bernstein, cylinder in cross flow."""
    nu, ka, Pr = AIR["nu"], AIR["k"], AIR["Pr"]
    Re = U * d / nu
    Nu = 0.3 + (0.62 * Re**0.5 * Pr ** (1 / 3) / (1 + (0.4 / Pr) ** (2 / 3)) ** 0.25
                * (1 + (Re / 282000) ** (5 / 8)) ** 0.8)
    return Nu * ka / d


def air_speed_for(h_conv, d):
    lo, hi = 1e-4, 5.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if forced_h(mid, d) < h_conv else (lo, mid)
    return 0.5 * (lo + hi)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--draws", type=int, default=4000)
    ap.add_argument("--seed", type=int, default=39)
    args = ap.parse_args(argv)

    data = load()
    nom = nominal(data)
    full = monte_carlo(data, nom, args.draws, args.seed)
    budget = {"statistical (amplitude and phase fits)": dict(pos=False, length=False, mat=False),
              "sensor positions (+-1.3 mm, common)": dict(stat=False, length=False, mat=False),
              "analysis length L": dict(stat=False, pos=False, mat=False),
              "rho, c, d": dict(stat=False, pos=False, length=False)}
    parts = {name: monte_carlo(data, nom, max(800, args.draws // 4), args.seed + 1, **kw)
             for name, kw in budget.items()}

    S = {k: summary(full[k]) for k in ("kappa", "nu", "k", "h")}
    print("Per period at the nominal positions (statistical uncertainty only):")
    for per, n in zip(data, nom):
        print(f"  {per['label']}: kappa = {1e5 * n['kappa']:.3f} +- {1e5 * n['s_kappa_stat']:.3f} e-5 m^2/s, "
              f"nu = {1e3 * n['nu']:.2f} +- {1e3 * n['s_nu_stat']:.2f} e-3 1/s")
    for name in ("kappa", "nu"):
        c2, dof, _ = birge([n[name] for n in nom], [n["s_" + name + "_stat"] for n in nom])
        print(f"  frequency consistency of {name}: chi^2 = {c2:.2f} for {dof} dof "
              f"(Birge ratio {math.sqrt(c2 / dof):.2f}; scatter beyond 1 is added to the statistical part)")
    print(f"Monte Carlo, {args.draws} draws (seed {args.seed}); mean +- std [16th, 50th, 84th percentile]")
    for k, unit, sc in (("kappa", "1e-5 m^2/s", 1e5), ("nu", "1e-3 1/s", 1e3), ("k", "W/(m K)", 1),
                        ("h", "W/(m^2 K)", 1)):
        m, s, med, lo, hi = S[k]
        print(f"  {k:5s} = {m * sc:.3f} +- {s * sc:.3f} {unit}  [{lo * sc:.3f}, {med * sc:.3f}, {hi * sc:.3f}]")

    # error budget
    rows_b = []
    print("\nError budget (standard deviation with one source at a time)")
    for name, out in parts.items():
        r = {"source": name}
        for k in ("kappa", "nu", "k", "h"):
            r[k] = float(np.std(out[k])) / S[k][0]
        rows_b.append(r)
        print(f"  {name:42s} kappa {100 * r['kappa']:5.2f} %  nu {100 * r['nu']:5.1f} %  "
              f"k {100 * r['k']:5.2f} %  h {100 * r['h']:5.1f} %")
    rows_b.append({"source": "all (full Monte Carlo)",
                   **{k: S[k][1] / S[k][0] for k in ("kappa", "nu", "k", "h")}})
    with (ANALYSIS / "final_mc_budget.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, ["source", "kappa", "nu", "k", "h"])
        w.writeheader()
        for r in rows_b:
            w.writerow({k: (f"{v:.5f}" if isinstance(v, float) else v) for k, v in r.items()})

    # checks with the final parameters
    kappa, nu, k, h = (S[x][0] for x in ("kappa", "nu", "k", "h"))
    s_kappa, s_nu, s_k, s_h = (S[x][1] for x in ("kappa", "nu", "k", "h"))
    m_w, s_m_w, *_ = al.weighted_mean([p["m"] for p in data], [p["s_m"] for p in data])
    m_osc = math.sqrt(nu / kappa)
    s_m_osc = float(np.std(np.sqrt(full["nu"] / full["kappa"])))
    h_stat = m_w**2 * k * D_ROD[0] / 4
    s_h_stat = h_stat * math.hypot(2 * s_m_w / m_w, s_k / k)
    d, L = D_ROD[0], L_ROD[0]
    bi = h * d / (4 * k)          # = nu d^2 / (16 kappa)
    mL = m_w * L
    worst = max(data, key=lambda p: p["period"])
    q5, qp5 = al.q_qprime(kappa, nu, worst["omega"])
    x5 = worst["x"][-1]
    corr5 = abs(al.finite_complex_correction(x5, q5, qp5, L))
    sa = still_air_h(d, ROD_HEIGHT, THETA_MEAN, 22.8)
    eps_lo, eps_hi = 0.05, 0.5           # bare rod; tape over about half the instrumented section
    still_lo = sa["h_plate"] + sa["h_rad"](eps_lo)
    still_hi = sa["h_cyl"] + sa["h_rad"](eps_hi)
    U_lo = air_speed_for(h - sa["h_rad"](eps_hi), d)
    U_hi = air_speed_for(h - sa["h_rad"](eps_lo), d)
    print(f"\nStationary m (weighted over 5 periods) = {m_w:.3f} +- {s_m_w:.3f} 1/m; "
          f"sqrt(nu/kappa) = {m_osc:.3f} +- {s_m_osc:.3f} 1/m "
          f"({abs(m_w - m_osc) / math.hypot(s_m_w, s_m_osc):.1f} sigma)")
    print(f"h from the stationary profile, m^2 k d / 4 = {h_stat:.1f} +- {s_h_stat:.1f} W/(m^2 K)")
    print(f"mL = {mL:.2f}; Bi_perp = h d / (4 k) = {bi:.2e}; finite-length correction at T5 "
          f"({100 * x5:.1f} cm, {worst['period']:.0f} s) = {100 * corr5:.1f} %")
    print(f"Still air, vertical rod (dT = {THETA_MEAN:g} K): natural convection {sa['h_plate']:.1f} "
          f"(flat plate, Ra_H = {sa['Ra_H']:.2g}) to {sa['h_cyl']:.1f} W/(m^2 K) (cylinder on d, Ra_d = "
          f"{sa['Ra_d']:.0f}); radiation {sa['h_rad_bare']:.2f} (bare Al, eps 0.05) to "
          f"{sa['h_rad_tape']:.1f} (tape, eps 0.9); total {still_lo:.1f}-{still_hi:.1f} W/(m^2 K)")
    print(f"Cross-flow air speed that gives the measured h (Churchill-Bernstein): "
          f"{U_lo:.2f}-{U_hi:.2f} m/s")
    for temper, kv in K_ACCEPTED.items():
        print(f"k / k({temper}) - 1 = {100 * (k / kv - 1):+.1f} %  ({(k - kv) / s_k:+.1f} sigma)")

    # Stage 1 table
    table = [
        ("Forcing periods", "100, 200, 300, 400, 500", "exact", "s", "Arduino schedule (intervals_production.csv)"),
        ("Angular frequency omega", "0.0628 to 0.0126", "exact", "rad/s", "2 pi / period"),
        ("Sensor positions x (T1-T5)", "0, 2.4, 5.0, 7.6, 10.2", "1.3 mm each", "cm", "Module 7 hole map; +-half hole diameter"),
        ("Analysis length L", f"{100 * L:.2f}", f"{100 * L_ROD[1]:.2f}", "cm", L_ROD[3]),
        ("Rod diameter d", f"{1e3 * d:.2f}", f"{1e3 * D_ROD[1]:.2f}", "mm", D_ROD[3]),
        ("Cross-section A = pi d^2 / 4", f"{1e6 * math.pi * d**2 / 4:.1f}", f"{1e6 * math.pi * d * D_ROD[1] / 2:.1f}", "mm^2", "from d"),
        ("Perimeter P = pi d", f"{1e3 * math.pi * d:.2f}", f"{1e3 * math.pi * D_ROD[1]:.2f}", "mm", "from d"),
        ("q (per period)", "20.93 / 14.86 / 12.29 / 10.80 / 9.82", "0.38 / 0.25 / 0.21 / 0.20 / 0.19", "1/m", "angstrom_production.csv (q_used)"),
        ("q' (per period)", "19.88 / 13.94 / 11.32 / 9.61 / 8.40", "0.36 / 0.23 / 0.19 / 0.17 / 0.16", "1/m", "angstrom_production.csv (qp_used)"),
        ("Thermal diffusivity kappa", f"{1e5 * kappa:.3f}", f"{1e5 * s_kappa:.3f}", "1e-5 m^2/s", "omega / (2 q q'), five periods, Monte Carlo"),
        ("Side-loss rate nu", f"{1e3 * nu:.2f}", f"{1e3 * s_nu:.2f}", "1e-3 1/s", "kappa (q^2 - q'^2), five periods, Monte Carlo"),
        ("Density rho", f"{RHO[0]:.0f}", f"{RHO[1]:.0f}", RHO[2], RHO[3]),
        ("Specific heat c", f"{C_P[0]:.0f}", f"{C_P[1]:.0f}", C_P[2], C_P[3]),
        ("Thermal conductivity k = kappa rho c", f"{k:.0f}", f"{s_k:.0f}", "W/(m K)", "Monte Carlo"),
        ("Heat-transfer coefficient h = nu rho c A / P", f"{h:.1f}", f"{s_h:.1f}", "W/(m^2 K)", "Monte Carlo"),
        ("Stationary decay m (mean profiles)", f"{m_w:.3f}", f"{s_m_w:.3f}", "1/m", "finite insulated-tip fit of the means"),
        ("sqrt(nu / kappa) (oscillation)", f"{m_osc:.3f}", f"{s_m_osc:.3f}", "1/m", "Monte Carlo"),
        ("h from the stationary profile, m^2 k d / 4", f"{h_stat:.1f}", f"{s_h_stat:.1f}", "W/(m^2 K)", "m and k above"),
        ("mL", f"{mL:.2f}", f"{mL * math.hypot(s_m_w / m_w, L_ROD[1] / L):.2f}", "1", "m L"),
        ("Transverse Biot h d / (4 k)", f"{bi:.1e}", f"{bi * math.hypot(s_h / h, s_k / k):.0e}", "1", "final h, k"),
        ("Finite-length correction at T5, 500 s", f"{100 * corr5:.1f}", "", "%", "|cosh[s(L-x)]/cosh(sL) e^{sx} - 1|"),
    ]
    with (ANALYSIS / "final_parameters.csv").open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["quantity", "value", "uncertainty", "unit", "source"])
        w.writerows(table)
    print(f"\ntable: {ANALYSIS / 'final_parameters.csv'}")
    print(f"budget: {ANALYSIS / 'final_mc_budget.csv'}")

    # figure: k and h distributions with accepted ranges
    fig, axes = plt.subplots(1, 2, figsize=(9.0, 3.4))
    ax = axes[0]
    ax.hist(full["k"], bins=50, color="#2a78d6", alpha=0.75)
    for temper, kv in K_ACCEPTED.items():
        ax.axvline(kv, color=al.INK_2, ls="--" if temper == "6061-T6" else ":", lw=1.2)
        ax.text(kv, ax.get_ylim()[1] * 0.96, temper, rotation=90, ha="right", va="top", fontsize=7.5,
                color=al.INK_2)
    ax.set_xlabel("k (W m$^{-1}$ K$^{-1}$)", fontsize=9)
    ax.set_ylabel("Monte Carlo draws", fontsize=9)
    ax.set_title(f"k = {k:.0f} $\\pm$ {s_k:.0f} W/(m K)", fontsize=9, loc="left")
    ax = axes[1]
    ax.hist(full["h"], bins=50, color="#1baf7a", alpha=0.75)
    ax.axvspan(still_lo, still_hi, color=al.GRID, alpha=0.8, lw=0,
               label="still air: natural convection\n+ radiation (vertical rod)")
    ax.axvline(h_stat, color=al.INK_2, ls="--", lw=1.2, label="from the stationary profile")
    ax.set_xlabel("h (W m$^{-2}$ K$^{-1}$)", fontsize=9)
    ax.set_title(f"h = {h:.1f} $\\pm$ {s_h:.1f} W/(m$^2$ K)", fontsize=9, loc="left")
    ax.legend(fontsize=7, frameon=False, loc="upper left")
    for a in axes:
        al.style_axes(a)
    fig.tight_layout()
    FIGS.mkdir(parents=True, exist_ok=True)
    out = FIGS / "final_k_h_mc.png"
    fig.savefig(out, dpi=200)
    plt.close(fig)
    print(f"figure: {out}")


if __name__ == "__main__":
    main()
