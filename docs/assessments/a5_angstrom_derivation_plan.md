# A5 — S18 Evidence, Boundary-Control Analysis, and Angstrom Theory

Phys 39, Module 8. *Name:* Tianren Yin · *Team:* TEC 10 · *Date:* 30 Nov 2026

Repository: <https://github.com/tyin-source/__Lab_Module_8__> — all numbers and figures from
commit [`4c74a25`](https://github.com/tyin-source/__Lab_Module_8__/tree/4c74a25).

---

## Part 1 — Data availability, evidence record, and code provenance

1. **S18 record.** The team evidence table is at
   [`docs/module_notes/module_08_angstrom.md` §4](https://github.com/tyin-source/__Lab_Module_8__/blob/4c74a25/docs/module_notes/module_08_angstrom.md#4-s18-evidence-table);
   it has one row per step S18.1–S18.10. Example row:

   | Step | Run file | Settled interval | Checks passed |
   |---|---|---|---|
   | S18.9 | `angstrom_20261117-132324.csv`, step 22 (100 s pilot, PI Kp 30, Ki 0.3) | 3814–5113 s, 13 cycles (row `p100` of `intervals_production.csv`) | **Settling** (on re-analysis): consecutive one-cycle windows agree in mean, amplitude, and phase within max(3σ, floor); settled 3500 s after start; ≥ 5 cycles required. The schedule's first test used only the fit uncertainty and flagged the step unsettled (departure recorded in the table). **Sensors:** all five measurable (B ≥ 0.54 °C, SNR > 40) |

2. **Data and code.** Raw data are in
   [`data/module_08/`](https://github.com/tyin-source/__Lab_Module_8__/tree/4c74a25/data/module_08).
   The intervals file used by each question is:
   - Q1: `intervals_control.csv`;
   - Q2–Q3: `intervals_production.csv` (rows `p100`–`p500`);
   - Q4: `intervals_production.csv`, row `p300` (`angstrom_20261117-161210.csv`, step 23, 2108–3907 s).

   All results were produced by code at commit
   [**4c74a25**](https://github.com/tyin-source/__Lab_Module_8__/tree/4c74a25);
   reproduction commands are in the README.

3. **Figure sources.** Each figure caption names the run file and the time interval used.

---

## Part 2 — Q1: What made the measured TEC temperature track the setpoint, and why?

**Claim.** The measured TEC temperature tracked the requested setpoint $40+16\sin(2\pi t/\tau)$
only when the controller combined integral action with high proportional gain.
- **Raw PWM** produces a periodic temperature but has no temperature target.
- **Feedforward and P-only** cannot meet the requested mean, amplitude, and phase at once.
- **PI** removes the mean error, but only high loop gain fixes the amplitude ratio and lag.

The selected PI controller, $K_p=30\ \mathrm{PWM/^\circ C}$ and
$K_i=0.3\ \mathrm{PWM/(^\circ C\,s)}$, met the acceptance criteria at $\tau=100$, $200$, and
$300\ \mathrm{s}$. The same gains were used at all three periods; no retuning between
periods was needed.

**Acceptance criteria.** $|\text{mean error}|\le0.2\,^\circ\mathrm{C}$, amplitude ratio
$\ge0.90$, lag $\le20^\circ$, and no sustained saturation.

**Measured results.** Source: `data/module_08/analysis/control_s18_3_7.csv`. Gains are in
PWM/°C and PWM/(°C s). The setpoint is $40+16\sin(2\pi t/\tau)$, and each case uses at
least four settled cycles. Figure 1(a) shows the runs over three settled cycles, grouped by method.

| Method | $\tau$ (s) | $K_p$ | $K_i$ | Mean error (°C) | Amplitude ratio | Lag (°) | RMS error (°C) | Saturated |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Feedforward | 100 | — | — | −2.88 | 0.20 | 76.9 | 11.5 | 0% |
| P | 100 | 6 | 0 | −4.95 | 0.48 | 47.0 | 10.1 | 0% |
| PI, initial | 100 | 6 | 0.04 | −0.01 | 0.50 | 52.4 | 9.2 | 0% |
| PI, initial | 200 | 6 | 0.04 | −0.01 | 0.63 | 35.9 | 7.0 | 0% |
| PI, initial | 300 | 6 | 0.04 | −0.01 | 0.70 | 28.8 | 5.9 | 0% |
| PI, tuning 1 | 100 | 15 | 0.15 | +0.03 | 0.83 | 29.5 | 5.9 | 0% |
| **PI, selected** | 100 | 30 | 0.3 | +0.08 | 0.94 | 15.4 | 3.4 | 0.4% |
| **PI, selected** | 200 | 30 | 0.3 | −0.00 | 0.95 | 9.2 | 2.0 | 0% |
| **PI, selected** | 300 | 30 | 0.3 | −0.00 | 0.96 | 6.9 | 1.5 | 0% |

**Raw PWM** (Figure 1(a)).
- **Zero-centred** PWM with $u_b=50$ raises the mean by $3.7\text{–}3.9\,^\circ\mathrm{C}$ and
  distorts the waveform (residual $0.56\,^\circ\mathrm{C}$ at $100\ \mathrm{s}$), because
  heating is stronger than cooling.
- **Positive-only** PWM is nearly sinusoidal (residual $0.06\,^\circ\mathrm{C}$), but its
  mean of $44.4\,^\circ\mathrm{C}$ is set by the calibration, not by any target
  ($40\,^\circ\mathrm{C}$ is unreachable with $u_b=50$ and $u\ge0$).

**Why the selected PI works.** A sinusoidal output is not the same as correct tracking.
- **Feedforward** gives a clean sinusoid (residual $0.07\,^\circ\mathrm{C}$) but with the
  wrong mean, an amplitude ratio of 0.20, and a lag of $77^\circ$. It is open loop:
  - the rod lowers $\chi_H$ (0.41 against Module 4's 0.485);
  - the one-lump TEC low-pass gives $1/\sqrt{1+\omega^2\tau^2}$ attenuation and
    $\tan^{-1}(\omega\tau)$ lag, with $\tau\approx60\ \mathrm{s}$ including the rod.

  The first feedforward run stopped on a heartbeat timeout and was repeated.
- **P alone** droops by $-5\,^\circ\mathrm{C}$, the proportional offset.

**Integral action fixes the mean but not, by itself, the dynamic response.** At the same
$K_p$, adding $K_i$ removes the mean error ($-4.95\to-0.01\,^\circ\mathrm{C}$), but the
amplitude ratio ($0.48\to0.50$) and the lag barely move. At $100\ \mathrm{s}$,
$K_i/\omega=0.64\ \mathrm{PWM/^\circ C}$ is small next to $K_p=6$. The integral therefore
acts mainly at low frequency (the mean), not at the forcing frequency.

**High-gain PI fixes amplitude and phase** (Figure 1(a)(iv): selected gains at 100, 200, 300 s).
- **Loop gain.** $K_p\chi$ rises from about 2.4 to about 12. The amplitude ratio climbs to
  $0.94\text{–}0.96$ and the lag falls to $7\text{–}15^\circ$.
- **Frequency dependence.** At fixed gains the ratio rises and the lag falls with period,
  because the TEC is a low-pass. $100\ \mathrm{s}$ is the hardest case.
- **Cooling limit at 100 s.** The cooling PWM touched $-255$ in $0.4\%$ of records. That is
  the actuator limit, not a control failure: with $T_b=10\,^\circ\mathrm{C}$ the ratio was
  0.94 with no saturation.

**Focused 100 s simulation** (Figure 1(b)–(c)). At the same $K_p$, adding $K_i$ removes the
mean error in both simulations ($-5.0\to0.0\,^\circ\mathrm{C}$ in our calibrated model, $-6.0\to0.0\,^\circ\mathrm{C}$
in the course simulator) while the ratio barely changes (0.45→0.47; 0.56→0.59). Our model
also reproduces the measured lag (48→$52^\circ$, measured 47→$52^\circ$); the course TEC is
faster. The one tuning step, both gains ×5, raises the model's ratio to 0.90 and cuts its lag
to $16^\circ$ (measured 0.94, $15^\circ$). Gains were converted to % duty (÷2.55); both feed
back from the TEC face.

**Boundary temperature choice.** T1, not $T_\mathrm{set}$ or $T_\mathrm{TEC}$, is the
Angstrom boundary, because the rod equation requires the rod temperature at $x=0$. The
TEC sensor sits in the TEC base behind a contact: T1 has only 0.47 of the TEC amplitude
and lags it by $0.54\ \mathrm{rad}$ at $300\ \mathrm{s}$ (Notes §8.0). Using the measured
T1 absorbs any boundary-control imperfection.

![Figure 1](../figures/module_08/a5/a5_fig1_boundary_control.png)

**Figure 1 — Boundary control.**
- **(a)** Settled TEC response over three cycles (TEC minus its fitted mean, so the mean
  errors are in the table), aligned at a zero phase of the reference and split by method:
  - (i) raw PWM, $u_b=50$: zero-centred at 300/200/100 s, positive-only at 100 s;
  - (ii) feedforward, P, and PI ($K_p$ 6, $K_i$ 0.04) at the same 100 s setpoint;
  - (iii) initial PI at 100/200/300 s;
  - (iv) tuning ($K_p$ 15, $K_i$ 0.15) and selected PI ($K_p$ 30, $K_i$ 0.3) at 100/200/300 s.

  The dashed curve is the requested amplitude $T_b=16$ °C.
- **(b)** Our calibrated TEC–rod model (`sim_control.csv`) and **(c)** the course
  six-sensor simulator (`course_sim_s19.csv`) at 100 s: P ($K_p$ 6), PI ($K_i$ 0.04), and the
  adjusted PI ($K_p$ 30, $K_i$ 0.3), with the PWM below (the model's cooling limit −255 is
  visible; the apparatus touched it in 0.4 % of records).
- **Measured runs:** `angstrom_20261116-211726` (steps 32–35), `angstrom_20261117-083725`
  (steps 20–26), and `-114802` (steps 20–26); intervals in `intervals_control.csv`.

---

## Part 3 — Q2: What do the characteristic lengths mean in $T(x,t)$?

**Expression used.** The boundary is the measured rod temperature at hole 1, not the
requested setpoint:

$$T(0,t)=a_0+B_0\cos(\omega t+\phi_0),\qquad \partial_xT(L,t)=0,\qquad L=26.90\ \mathrm{cm}.$$

Here $T_\infty$ is the room temperature and $a_0$, $B_0$, $\phi_0$ come from the common time fit of T1 (at $300\ \mathrm{s}$:
$a_0=35.81\,^\circ\mathrm{C}$, $B_0=7.26\,^\circ\mathrm{C}$). The settled solution is

$$T(x,t)=T_\infty+(a_0-T_\infty)\frac{\cosh[m(L-x)]}{\cosh mL}+B_0A(x)\cos[\omega t+\phi_0-\phi(x)],$$

$$\frac{\cosh[s(L-x)]}{\cosh sL}=A(x)e^{-i\phi(x)},\qquad s=q+iq'=\sqrt{\frac{\nu+i\omega}{\kappa}},\qquad m^2=\frac{\nu}{\kappa}=q^2-q'^2,\qquad 2qq'=\frac{\omega}{\kappa}.$$

Each length controls one term:
- the $\cosh[m(L-x)]/\cosh mL$ term sets the mean excess, on the scale $\ell_\mathrm{mean}=1/m$;
- $A(x)$ sets the oscillation amplitude ($\approx e^{-x/\ell_\mathrm{amp}}$ away from the tip);
- $\phi(x)$ sets the phase lag ($\approx x/\ell_\mathrm{phase}$).

I used the finite-mean form at every period ($mL=1.33$) and the finite oscillation where
the insulated-tip check requires it ($200\text{–}500\ \mathrm{s}$). The derivation and
Checks 1–4 are in Notes §7.

**Lengths at the measured parameters** ($\kappa=7.57\times10^{-5}\ \mathrm{m^2/s}$,
$\nu=1.91\times10^{-3}\ \mathrm{s^{-1}}$; curves and fitted points over 100–500 s in Figure 2):

Lengths fitted at each period ($\pm1\sigma$), with the curve values from the shared
$\kappa,\nu$ in parentheses:

| $\tau$ (s) | $\Omega=\omega/\nu$ | $\ell_\mathrm{amp}=1/q$ (cm) | $\ell_\mathrm{phase}=1/q'$ (cm) | $\ell_\mathrm{mean}=1/m$ (cm), mean-profile fit |
|---:|---:|---|---|---|
| 100 | 32.9 | 4.78 ± 0.09 (4.83) | 5.03 ± 0.09 (4.98) | 20.7 ± 0.5 |
| 200 | 16.4 | 6.73 ± 0.11 (6.73) | 7.18 ± 0.12 (7.15) | 19.9 ± 0.5 |
| 300 | 11.0 | 8.13 ± 0.14 (8.12) | 8.83 ± 0.15 (8.90) | 20.2 ± 0.2 |
| 400 | 8.2 | 9.26 ± 0.17 (9.24) | 10.41 ± 0.19 (10.43) | 20.3 ± 0.2 |
| 500 | 6.6 | 10.18 ± 0.19 (10.17) | 11.90 ± 0.23 (11.84) | 20.1 ± 0.2 |
| all | | | | 20.2 ± 0.1 (19.9 from $\sqrt{\kappa/\nu}$) |

The fitted lengths agree with the curves within 0.05 cm ($\ell_\mathrm{amp}$) and 0.07 cm
($\ell_\mathrm{phase}$), within $1\sigma$, so one parameter pair describes all five periods.

The mean profiles, fitted on their own, give $\ell_\mathrm{mean}=20.2\pm0.1\ \mathrm{cm}$
($m=4.95\pm0.03\ \mathrm{m^{-1}}$). This agrees with $\sqrt{\kappa/\nu}=19.9\ \mathrm{cm}$:
the steady mean and the oscillation imply the same heat loss.

**What each length means.**
- **$\ell_\mathrm{mean}$:** the mean excess decays over about $20\ \mathrm{cm}$.
- **$\ell_\mathrm{amp}$:** the oscillation amplitude falls by $e$ over this distance.
- **$\ell_\mathrm{phase}$:** the distance for one radian of lag, i.e. a time lag
  $\Delta t=\Delta\phi/\omega$.

**Period dependence.** $\ell_\mathrm{mean}=\sqrt{\kappa/\nu}$ contains no frequency: it is the
steady balance of conduction along the rod and loss from its side. The oscillation lengths
follow from $\Omega$:

$$\frac{\ell_\mathrm{mean}}{\ell_\mathrm{amp}}=\sqrt{\tfrac{\sqrt{1+\Omega^2}+1}{2}},\qquad \frac{\ell_\mathrm{mean}}{\ell_\mathrm{phase}}=\sqrt{\tfrac{\sqrt{1+\Omega^2}-1}{2}}.$$

- **At short periods** ($\Omega\gg1$), both ratios approach $\sqrt{\Omega/2}$. Then
  $\ell_\mathrm{amp}\approx\ell_\mathrm{phase}\approx\sqrt{2\kappa/\omega}\ll\ell_\mathrm{mean}$
  (at 100 s: 4.8 and 5.0 cm against 19.9 cm).
- **As the period grows,** there is more time per cycle for diffusion. Both lengths grow
  and separate ($q>q'$) as $\Omega$ falls from 33 to 6.6.

**What the finite tip does to the actual decay.** These effects are visible in the Q4
temperature histories (Figure 4(a), top panel). At $300\ \mathrm{s}$, from T1 to T5 (10.2 cm):
- **Mean excess:** falls to $67\%$, not the $e^{-10.2/20.2}=60\%$ of a pure exponential. The
  insulated tip holds the far end up ($mL=1.33$), so the mean needs the $\cosh$ form.
- **Oscillation:** decays to $28\%$, as $e^{-10.2/8.1}$ predicts, because
  $\ell_\mathrm{amp}=8.1\ \mathrm{cm}\ll L$.
- **Peak:** arrives $54\ \mathrm{s}$ later ($1.14\ \mathrm{rad}$). One radian is reached
  near $8.9\ \mathrm{cm}$, between T4 and T5, so it is resolved inside the measurable
  region.

**Signal quality and sensor placement.** Over the 10.2 cm span the amplitude falls to $12\%$
at 100 s (T5 $0.54\,^\circ\mathrm{C}$, SNR $\approx45$) but only to $35\%$ at 500 s, so the sensors sit
toward the base (holes 1, 3, 5, 6, 7): all are measurable at 100 s and the farthest is as far
from the tip reflection as possible at 500 s.

![Figure 2](../figures/module_08/a5/a5_fig2_characteristic_lengths.png)

**Figure 2 — Characteristic lengths.** $1/m$, $1/q$, and $1/q'$ against forcing period.
- **Curves:** from the weighted $\kappa,\nu$ of the five production intervals (bands: 16–84%
  from their uncertainties).
- **Points** (±1σ, most bars smaller than the markers): $1/q$, $1/q'$, and the mean-profile
  $1/m$ fitted at each period, and Module 7's stationary $1/m$.
- **Dotted line:** the analysis length $L$.
- **Intervals:** `intervals_production.csv` (runs `angstrom_20261117-132324`, steps 22–23,
  and `-161210`, steps 23–25).

---

## Part 3 — Q3: How do the measurements determine diffusivity and heat loss?

**Claim.** At each forcing period, the measured amplitude decay $q$ and phase rate $q'$
determine the diffusivity and the side-loss rate independently. All five periods agree:
$\kappa=(7.57\pm0.09)\times10^{-5}\ \mathrm{m^2/s}$ ($\chi^2=0.12$ for 4 dof) and
$\nu=(1.91\pm0.22)\times10^{-3}\ \mathrm{s^{-1}}$ ($\chi^2=0.90$ for 4 dof). The steady mean
profile gives the same heat loss independently, and the Biot and finite-length checks
justify the one-dimensional model. The main model limitation is the finite tip at long
periods.

**From measurements to $\kappa$ and $\nu$.** For each period:
1. Each sensor's settled record is fitted to $a_i+B_i\cos(\omega t+\phi_i)$ (common time fit).
2. $\ln B_i$ and the unwrapped $\phi_i$ are fitted against position. In the semi-infinite
   limit the slopes are $-q$ and $-q'$. Where the tip check requires it
   ($200\text{–}500\ \mathrm{s}$), the same data are fitted to the finite insulated-tip rod.
3. Then

   $$\kappa=\frac{\omega}{2qq'},\qquad \nu=\kappa\,(q^2-q'^2).$$

   $\kappa$ needs only the product $qq'$, so no heat-transfer coefficient is needed. $\nu$
   is a small difference: $q^2-q'^2$ is only $10\text{–}27\%$ of $q^2$, hence its larger
   uncertainty.

The five per-period values are then combined by a weighted mean with a $\chi^2$ test
(Figure 3(b)).

| $\tau$ (s) | Cycles | $q$ (m⁻¹) | $q'$ (m⁻¹) | $\kappa$ (10⁻⁵ m²/s) | $\nu$ (10⁻³ s⁻¹) | Model |
|---:|---:|---:|---:|---:|---:|---|
| 100 | 13 | 20.93 ± 0.38 | 19.88 ± 0.36 | 7.55 ± 0.19 | 3.2 ± 1.6 | semi-infinite |
| 200 | 5 | 14.86 ± 0.25 | 13.94 ± 0.23 | 7.58 ± 0.18 | 2.0 ± 0.7 | finite |
| 300 | 6 | 12.29 ± 0.21 | 11.32 ± 0.19 | 7.53 ± 0.18 | 1.73 ± 0.51 | finite |
| 400 | 6 | 10.80 ± 0.20 | 9.61 ± 0.17 | 7.57 ± 0.20 | 1.83 ± 0.41 | finite |
| 500 | 6 | 9.82 ± 0.19 | 8.40 ± 0.16 | 7.61 ± 0.21 | 1.97 ± 0.34 | finite |
| **weighted** | | | | **7.57 ± 0.09** | **1.91 ± 0.22** | |

With the course $\rho=2700\ \mathrm{kg/m^3}$ and $c=896\ \mathrm{J/(kg\,K)}$, these give:
- $k=\kappa\rho c\approx183\ \mathrm{W/(m\,K)}$, $9\%$ above the handbook value for 6061-T6
  ($167$);
- $h=\nu\rho c\,d/4\approx15\ \mathrm{W/(m^2\,K)}$, typical of natural convection plus
  radiation.

Both are examined in Module 8, Part II.

**Fit outputs and algebra.**
- Per-interval results: [`angstrom_production.csv`](https://github.com/tyin-source/__Lab_Module_8__/blob/4c74a25/data/module_08/analysis/angstrom_production.csv).
- Per-sensor fits and finite-tip corrections:
  [`angstrom_production_sensors.csv`](https://github.com/tyin-source/__Lab_Module_8__/blob/4c74a25/data/module_08/analysis/angstrom_production_sensors.csv).
- Derivation and Checks 1–4, mean-profile and finite-length tables, five-period results:
  [team notes](https://github.com/tyin-source/__Lab_Module_8__/blob/4c74a25/docs/module_notes/module_08_angstrom.md) §§7, 9, 10.
- Fitting code: [`module_08_angstrom_fit.py`](https://github.com/tyin-source/__Lab_Module_8__/blob/4c74a25/python/analysis/module_08_angstrom_fit.py).

**Departing period.** $100\ \mathrm{s}$ departs most, in $\nu$ ($3.2$ against $1.9$,
$0.8\sigma$), because $q\approx q'$ there; $\kappa$ agrees at every period.

**Mean-profile check of the heat loss.** The mean profile, fitted on its own as
$\theta_0\cosh[\mu(1-x/L)]/\cosh\mu$ with $\mu=mL$ and the uncertainty of $L$ propagated,
gives $m=4.83\text{–}5.03\ \mathrm{m^{-1}}$ at the five periods (weighted
$4.95\pm0.03\ \mathrm{m^{-1}}$). This agrees with:
- $\sqrt{\nu/\kappa}=5.03\pm0.29\ \mathrm{m^{-1}}$ from the oscillation ($0.3\sigma$);
- Module 7's $4.90\pm0.04\ \mathrm{m^{-1}}$.

The steady mean and the oscillation use different parts of the signal, so they confirm the
same side loss independently.

**Validity checks and retained sensors.** *Transverse Biot:*
$\mathrm{Bi}_\perp=\nu d^2/(16\kappa)\le4\times10^{-4}$, $q'R\le0.13$, so the rod is
one-dimensional. *Finite length:* the mean needs the $\cosh$ form at every period ($mL=1.33$);
the oscillation's tip correction exceeds the uncertainty from 200 s on, so the finite fit is
used there. *Residuals:* all five sensors are kept, within $\pm1\%$ in $\ln B$,
$\pm8\ \mathrm{mrad}$ in phase, and $\pm0.07\ \mathrm{K}$ in the mean (Figure 3(a)). *T2* is
the one systematic outlier ($-1.2\%$ in $\ln B$, normal phase); it read $-2.1\%$ in Module 7
in a different hole, a gain error. Excluding it changes $\kappa$ by $-0.5\%$ and $\nu$ by
$+5\%$.

**Main limitation: the finite-tip boundary at long periods.** The insulated-tip condition
$\partial_xT(L,t)=0$ is an assumption, not a measured boundary. As the period increases,
$\ell_\mathrm{amp}$ and $\ell_\mathrm{phase}$ grow to $10.2$ and $11.9\ \mathrm{cm}$ at
$500\ \mathrm{s}$, so the wave reflected from the tip reaches the sensors: from $200\ \mathrm{s}$
on the tip correction exceeds the measurement uncertainty, reaching $-3.2\%$ in amplitude at T5
at $500\ \mathrm{s}$. Ignoring it would bias $\kappa$ by $-5\%$ and $\nu$ by $+10\%$ at
$500\ \mathrm{s}$, and $\nu$ by $+15\%$ over all periods, and would give a $\kappa$ that falls
steadily with period. The finite insulated-tip fit removes this bias; what remains is the tip
condition itself (end loss from the tip face acts like $d/4\approx3\ \mathrm{mm}$ of extra
length). This is a model-structure limitation.

**Sensor position: the largest uncertainty, not a model limitation.** The positions are known
to $\pm1.3\ \mathrm{mm}$ (the $\varnothing2.41\ \mathrm{mm}$ bead fills the $2.5\ \mathrm{mm}$
hole, but the sensing element's place in it is unknown). The error is common to all periods, so
it does not average down; it shifts $\kappa$ by about $2\%$ ($\kappa\propto x^2$), giving
so the combined value is
$(7.57\pm0.17)\times10^{-5}\ \mathrm{m^2/s}$, not $\pm0.09$.

![Figure 3](../figures/module_08/a5/a5_fig3_spatial_fits.png)

**Figure 3 — Spatial fits.**
- **(a)** Common-time-fit amplitudes, unwrapped phases, and means at T1–T5 (holes 1, 3, 5,
  6, 7) for the five production intervals, with the model used and the residuals.
  Horizontal bars are $\pm1.3\ \mathrm{mm}$.
- **(b)** $\kappa$ and $\nu$ against period, with their weighted means.
- **Intervals:** `intervals_production.csv` (runs `angstrom_20261117-132324`, steps 22–23,
  and `-161210`, steps 23–25).

---

## Part 3 — Q4: How well do theory, experiment, and simulation agree?

**Claim** (Figure 4). At the matched $300\ \mathrm{s}$ run, the analytical theory and our TEC–rod model
reproduce the measured rod response within $1.3\%$ in amplitude and $0.6^\circ$ in lag (T2
excepted). The course six-sensor simulator disagrees in absolute amplitude. That
difference comes from where its control loop is closed, plus its handbook material, not
from the rod equation: normalised to T1 it agrees within $0.011$ in $B/B_1$.

**Matched run.** `angstrom_20261117-161210`, step 23, $2108\text{–}3907\ \mathrm{s}$, 6
cycles. Amplitudes in °C.

| Sensor | Measured | Analytical (reference $\kappa,\nu$, measured T1) | Our TEC–rod model ($\kappa,\nu$ from other periods) | Course six-sensor simulator (handbook 6061) |
|---|---:|---:|---:|---:|
| T1 | 7.26 | 7.26 (boundary) | 7.28 | 11.89 |
| T3 | 3.88 | 3.92 | 3.93 | 6.34 |
| T5 | 2.03 | 2.04 | 2.04 | 3.26 |
| T5/T1 | 0.279 | 0.281 | 0.280 | 0.274 |
| T1→T5 lag (°) | 65.6 | 65.1 | 65.1 | 68.4 |

**Agreement.** *Analytical theory* (Figure 4(a)): with the reference $\kappa,\nu$, $m$ from
the mean profiles, and the measured T1 as boundary, it predicts T3–T5 within $1\%$ in amplitude,
$0.007\ \mathrm{rad}$ ($0.4^\circ$) in lag, and $0.04\,^\circ\mathrm{C}$ in mean; the residual RMS is
$\le0.06\,^\circ\mathrm{C}$, mostly slow room-air wander common to all sensors. *Our numerical model*
(Figure 4(b)), run from the setpoint under the same PI settings, matches the measured TEC within
$0.3\%$ and $0.2^\circ$ and T1 within $0.3\%$ and $0.6^\circ$, then carries that boundary down
the rod (T3–T5 within $1.3\%$ and $0.2^\circ$). These differences are within the
$\pm1.3\ \mathrm{mm}$ position uncertainty ($1.6\%$ in amplitude, $0.8^\circ$ in lag at
300 s); the fit uncertainty of each amplitude is only $\pm0.01\,^\circ\mathrm{C}$.

**Meaningful discrepancy: where the loop is closed.** I use this rather than the T2 sensor
error because it separates boundary control from heat transport in the rod. In Figure 4(c) the
course simulator's T1 swings $11.9\,^\circ\mathrm{C}$ against the measured $7.3\,^\circ\mathrm{C}$ and leads by
$23^\circ$, although both controllers track their own feedback sensor well (ratio 0.93 and
0.96). The simulator's PID sensor T0 is the rod end itself, so its T1 is simply $0.80$ of T0, the
rod's decay over $17.6\ \mathrm{mm}$; our feedback thermistor sits in the TEC base behind a
contact that acts like about $4.6\ \mathrm{cm}$ of rod, so the rod receives only $0.47$ of the
TEC amplitude, $0.54\ \mathrm{rad}$ later. Normalized to T1, the simulator agrees within $0.011$
in $B/B_1$, and its extra lag of $4.4\text{–}5.7\%$ matches its handbook $k$
($\sqrt{183/167}$ predicts $4.7\%$): a boundary-control plus material difference, not a
failure of the rod equation. The T2 gain error (Q3) appears in Figure 4(a) as a residual that
grows with temperature.

**Inputs and independence.** *Measured:* positions, room temperature, controller settings, the
T1 boundary. *Fitted:* the analytical $\kappa,\nu,m$ to all five periods (p300 included), so
that comparison is a **consistency check**; our model's $\kappa,\nu$ to the other four periods,
its contact and TEC lump to separate runs, so it is an **independent test**. *Assumed:* the
course simulator's handbook values ($k=167\ \mathrm{W/(m\,K)}$, $h=10\ \mathrm{W/(m^2\,K)}$),
so it is **fully independent**.

![Figure 4](../figures/module_08/a5/a5_fig4_integrated_comparison.png)

**Figure 4 — Integrated comparison, 300 s** (`angstrom_20261117-161210`, step 23,
2108–3907 s).
- **(a)** Analytical $T(x,t)$ at T1–T5 from $\kappa=7.566\times10^{-5}\ \mathrm{m^2/s}$ and
  $\nu=1.912\times10^{-3}\ \mathrm{s^{-1}}$ (all periods), $m=4.95\ \mathrm{m^{-1}}$ (mean
  profiles), with the measured T1 as boundary. Shown as theory only, then with the
  measured traces (aligned on the T1 phase), then residuals.
- **(b)** Our TEC–rod model with $\kappa,\nu$ from the other four periods only
  (`sim_rod_p300_independent.csv`).
- **(c)** The course six-sensor simulator (`course_sim_rod.csv`).
- In (b) and (c), the boundary is shown first, the curves are aligned on the setpoint
  phase, and the residuals or T1-normalised amplitudes are included.

---

## Conclusion

Axial diffusion and side loss separate cleanly in the measured $T(x,t)$: diffusion sets the
decay and lag of the oscillation, side loss the mean profile and the small $q>q'$ split. One
$\kappa=(7.57\pm0.17)\times10^{-5}\ \mathrm{m^2/s}$ fits all five periods, and the
oscillation's $\nu=(1.91\pm0.22)\times10^{-3}\ \mathrm{s^{-1}}$ agrees with the independent
mean profile ($m=4.95$ against $\sqrt{\nu/\kappa}=5.03\ \mathrm{m^{-1}}$). Theory, our TEC–rod
model, and the course simulator agree with the rod once the boundary is matched. The limits are
the $\pm1.3\ \mathrm{mm}$ positions ($2\%$ in $\kappa$), the $12\%$ precision of $\nu$, the
insulated tip at long periods, and the T2 gain error. The discrepancy that matters
is the $9\%$ excess of $k=\kappa\rho c$ over the handbook value, of which the positions explain
only $2\%$. The single most useful next measurement is the same run on a reference rod of known
alloy and temper: a matching excess would point to the method, none to this rod's material.

---

## Git checkpoint and AI use

Built from commit `4c74a25`; text in `docs/assessments/a5_angstrom_derivation_plan.md`, source
in `docs/assessments/a5_latex/A5_Yin.tex`. I conducted the S18 and production measurements, selected the sensor holes (1, 3, 5, 6, 7), and provided the hole and thermistor sizes used for the position uncertainty. I chose where the control loop is closed as the Q4 discrepancy and the finite tip as the main Q3 limitation, and decided which figures and panels to keep. I checked the final numbers against the analysis outputs. Claude Code (an AI coding assistant) wrote the
sketch, GUI, analysis, and simulation code and the figures, organized the team notes, and
revised my drafts into this text.
