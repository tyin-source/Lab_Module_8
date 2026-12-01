# Thermal Conductivity and Side Loss of a 6061 Aluminum Rod from the Angstrom Method (Phys 39 Module 8, Part II)

Tianren Yin · Team TEC 10 · Phys 39 F1 final write-up · *Date:* 2 Dec 2026

Repository: <https://github.com/tyin-source/Lab_Module_8>. Every number, table, and figure below
comes from the frozen commit [`0e85096`](https://github.com/tyin-source/Lab_Module_8/tree/0e8509606ef3ea28531dd3aefff344abd9af24ef)
(full hash `0e8509606ef3ea28531dd3aefff344abd9af24ef`). Section 9 lists the commands that reproduce them.

---

## Summary

A thermoelectric (TEC) element drove the base of a 6061 aluminum rod with a sinusoidal temperature
$40+16\sin(2\pi t/\tau)\,^\circ\mathrm{C}$ at five periods, $\tau$ = 100–500 s. Five thermistors
along the rod recorded how the temperature wave shrinks and lags with distance. From the amplitude
decay $q$ and the phase slope $q'$ we obtain

| Result | Value | Accepted or expected |
| --- | --- | --- |
| Thermal diffusivity κ | (7.50 ± 0.31) × 10⁻⁵ m²/s | — |
| Side-loss rate ν | (1.99 ± 0.07) × 10⁻³ s⁻¹ | — |
| **Thermal conductivity k** | **182 ± 8 W m⁻¹ K⁻¹** | 167 (6061-T6), 180 (6061-O) W m⁻¹ K⁻¹ |
| **Heat-transfer coefficient h** | **15.3 ± 0.6 W m⁻² K⁻¹** | 14.1 ± 0.6 from the stationary profile; 7–12 for still air |

Uncertainties are one standard deviation from a Monte Carlo propagation that includes the fit
uncertainties, the ±1.3 mm sensor positions (common to all periods), the rod length, and $\rho$,
$c$, $d$. The sensor positions dominate $k$ (4.2 %). The heat equation with these parameters,
driven by the measured base temperature, reproduces the measured temperature histories within
1 % in amplitude and 0.4° in phase; the residuals are at most 0.06 °C RMS. The conductivity is
1.8σ above the handbook value for 6061-T6 and agrees with annealed 6061-O; whether this reflects
the rod's temper or a method bias is the main open question (Section 8).

---

## 1. Instrument: how the boundary condition is created and measured

![Figure 1](../figures/module_08/final/final_apparatus_chain.png)

**Figure 1 — Instrument and control chain.** The Python GUI sends settings and a heartbeat; the
Arduino computes the setpoint and the PI command once per record and drives the TEC through the
H-bridge; six thermistors are read every second and returned as DATA records that the GUI saves.

- **Actuator.** The Arduino writes a signed PWM command $u$ (−255 to 255) to the H-bridge (pins 9
  and 10): the sign selects heating or cooling, $|u|$ sets the duty cycle. The TEC is clamped to
  the rod base. Cooling commands are multiplied by the measured heating-to-cooling ratio $r$
  because the TEC heats about 2.8 times more strongly than it cools.
- **Sensors.** Six NTC thermistors (100 kΩ at 25 °C, $\beta$ = 4540 K) in 100 kΩ dividers feed the
  10-bit ADC inputs A0–A5. Each record averages 500 readings per channel (one record per second)
  and converts resistance to temperature with the $\beta$ equation. One thermistor sits in the
  TEC base (the feedback sensor); T1–T5 sit in holes at $x$ = 0, 2.4, 5.0, 7.6, 10.2 cm, measured
  from the first hole (±1.3 mm, half the hole diameter, because the bead's position inside the
  hole is unknown).
- **Control.** The Arduino generates $T_\mathrm{set}=T_a+T_b\sin\omega t$ itself (same clock as the
  data) and applies PI control, $u=K_pe+K_i\int e\,dt$ with $e=T_\mathrm{set}-T_\mathrm{TEC}$,
  conditional-integration anti-windup, and a clamp at ±255. Safety limits stop the run if the TEC
  exceeds 60 °C or T1 exceeds 56 °C, or if the GUI's heartbeat is missing for 3 s.
- **Why PI with high gain.** Raw sinusoidal PWM gives a periodic temperature with no temperature
  target, distorted because heating is stronger than cooling. Static feedforward gave the wrong
  mean, an amplitude ratio of 0.20, and a 77° lag; P alone left a −5 °C offset. Integral action
  removes the mean error; only raising the loop gain ($K_p$ = 30 PWM/°C, $K_i$ = 0.3 PWM/(°C s))
  fixes amplitude and phase: amplitude ratio 0.94–0.96 and lag 7–15° at 100–300 s, mean error
  ≤ 0.08 °C, with the same gains at every period (A5, Q1).
- **The boundary condition used in the analysis.** The rod equation needs the rod temperature at
  $x=0$, so the analysis uses the **measured T1**, not the setpoint or the TEC temperature. T1 has
  0.47 of the TEC amplitude and lags it by 0.54 rad at 300 s (thermal contact). Because the
  analysis uses only rod temperatures, any imperfection of the control drops out, provided the
  base temperature is periodic and settled.

![Figure 2](../figures/module_08/final/final_production_record.png)

**Figure 2 — Production record** (`angstrom_20261117-161210`). Setpoint, TEC, and T1–T5 for the
300, 400, and 500 s steps; grey: settled fit intervals (2108–3907, 5115–7515, 9525–12525 s).
The 100 and 200 s records are the S18.9–S18.10 pilots (`angstrom_20261117-132324`, steps 22–23,
same layout and gains). All intervals: `data/module_08/intervals_production.csv`.

## 2. Model: conservation of energy and Fourier's law

Take a slice of rod of length $dx$, cross-section $A=\pi d^2/4$, and perimeter $P=\pi d$. Energy
conservation says the rate of change of its internal energy equals the heat conducted in minus
the heat conducted out minus the heat lost through its side surface:

$$\rho cA\,dx\,\frac{\partial T}{\partial t}=\left[-kA\frac{\partial T}{\partial x}\right]_x-\left[-kA\frac{\partial T}{\partial x}\right]_{x+dx}-hP\,dx\,(T-T_\infty).$$

Fourier's law gives the conducted flux $-kA\,\partial T/\partial x$, and Newton's law of cooling
the side loss $hP(T-T_\infty)$. Dividing by $\rho cA\,dx$ and writing $\theta=T-T_\infty$:

$$\frac{\partial\theta}{\partial t}=\kappa\frac{\partial^2\theta}{\partial x^2}-\nu\theta,\qquad
\kappa=\frac{k}{\rho c},\qquad \nu=\frac{hP}{\rho cA}=\frac{4h}{\rho c\,d}.$$

Units: $k$ [W m⁻¹ K⁻¹] / ($\rho$ [kg m⁻³] $c$ [J kg⁻¹ K⁻¹]) = m² s⁻¹ for $\kappa$;
$h$ [W m⁻² K⁻¹] $P$ [m] / ($\rho c$ [J m⁻³ K⁻¹] $A$ [m²]) = s⁻¹ for $\nu$.

**Settled periodic solution.** With the measured boundary $\theta(0,t)=\theta_0+B_0\cos(\omega t+\phi_0)$
(from T1) and an insulated tip $\partial_x\theta(L,t)=0$ at $L$ = 26.90 cm, the response is a
steady mean plus an oscillation, $\theta=\bar\theta(x)+\mathrm{Re}[F(x)e^{i\omega t}]$:

$$\bar\theta(x)=\theta_0\frac{\cosh[m(L-x)]}{\cosh mL},\quad m^2=\frac{\nu}{\kappa};\qquad
F(x)=B_0e^{i\phi_0}\frac{\cosh[s(L-x)]}{\cosh sL},\quad s^2=\frac{\nu+i\omega}{\kappa}.$$

Writing $s=q+iq'$ and comparing real and imaginary parts of $s^2$:

$$q^2-q'^2=\frac{\nu}{\kappa},\qquad 2qq'=\frac{\omega}{\kappa}
\quad\Longrightarrow\quad
\kappa=\frac{\omega}{2qq'},\qquad \nu=\kappa\left(q^2-q'^2\right).$$

Far from the tip, $F\approx B_0e^{i\phi_0}e^{-qx}e^{-iq'x}$: the amplitude falls as $e^{-qx}$ and the
phase lags by $q'x$. **Both are needed:** the product $qq'$ is fixed by diffusion alone
($\omega/2\kappa$), while the difference $q^2-q'^2$ exists only because of the side loss. Without
loss, $q=q'$. The full derivation and the four analytic checks (boundary value, zero tip slope,
long-rod limit, loss-free limit) are in the team notes, §7.

## 3. From temperatures to q and q'

![Figure 3](../figures/module_08/angstrom_p300_fits.png)

**Figure 3 — From the 300 s record to q and q'** (interval 2108–3907 s, 6 cycles). Top: last three
cycles, data (markers) and common-time sine fits (lines). Middle: fit residuals over the whole
interval. Bottom: $\ln B$ and the unwrapped phase against position; the slopes give $q$ and $q'$.

1. **Settled interval.** Each period is analysed only after consecutive one-cycle fits agree in
   mean, amplitude, and phase within max(3σ, floor); 5–13 complete cycles per period.
2. **Common-time fit.** Each channel is fitted over the same whole cycles to
   $T_i(t)=a_i+B_i\cos(\omega t+\phi_i)$ (plus small harmonics), giving the mean $a_i$, amplitude
   $B_i$, and phase $\phi_i$ with uncertainties from the residual scatter.
3. **Phase convention and unwrapping.** A later peak means a smaller $\phi_i$, so the lag is
   $\phi_\mathrm{T1}-\phi_i$. Phases are unwrapped along $x$ before fitting: the fitted slope must
   count every full cycle of lag. Adjacent sensors are at most 0.6 rad apart and the total lag over
   the span is at most 2.0 rad, so the unwrapping is unambiguous.
4. **Spatial fit.** $\ln B_i$ and $\phi_i$ against $x_i$ give $-q$ and $-q'$. At 100 s the
   semi-infinite straight lines are used; from 200 s on the wave reaches the tip, and the same data
   are fitted to the finite insulated-tip form $|F|$ and $\arg F$ above (the tip correction exceeds
   the measurement uncertainty from 200 s on).

| Period (s) | Cycles | $q$ (m⁻¹) | $q'$ (m⁻¹) | $\kappa$ (10⁻⁵ m²/s) | $\nu$ (10⁻³ s⁻¹) | Model |
| ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 100 | 13 | 20.93 ± 0.38 | 19.88 ± 0.36 | 7.55 ± 0.19 | 3.2 ± 1.6 | semi-infinite |
| 200 | 5 | 14.86 ± 0.25 | 13.94 ± 0.23 | 7.58 ± 0.18 | 2.0 ± 0.7 | finite |
| 300 | 6 | 12.29 ± 0.21 | 11.32 ± 0.19 | 7.53 ± 0.18 | 1.73 ± 0.51 | finite |
| 400 | 6 | 10.80 ± 0.20 | 9.61 ± 0.17 | 7.57 ± 0.20 | 1.83 ± 0.41 | finite |
| 500 | 6 | 9.82 ± 0.19 | 8.40 ± 0.16 | 7.61 ± 0.21 | 1.97 ± 0.34 | finite |

**Table 1 — Per-period results** (`data/module_08/analysis/angstrom_production.csv`). These
uncertainties include the ±1.3 mm positions period by period; Section 4 propagates them properly
as an error common to all periods.

![Figure 4](../figures/module_08/a5/a5_fig3_spatial_fits.png)

**Figure 4 — Spatial fits at all five periods.** (a) $\ln B$, unwrapped phase, and mean against
position with the model used and the residuals; horizontal bars ±1.3 mm. (b) $\kappa$ and $\nu$
against period with their weighted means. Runs: `angstrom_20261117-132324` steps 22–23,
`angstrom_20261117-161210` steps 23–25.

## 4. From q and q' to k and h, with uncertainty

$$k=\kappa\rho c,\qquad h=\frac{\nu\rho cA}{P}=\frac{\nu\rho c\,d}{4}.$$

Units: (m² s⁻¹)(kg m⁻³)(J kg⁻¹ K⁻¹) = J s⁻¹ m⁻¹ K⁻¹ = W m⁻¹ K⁻¹;
(s⁻¹)(kg m⁻³)(J kg⁻¹ K⁻¹)(m) = W m⁻² K⁻¹. $k$ needs only $q$, $q'$, and $\omega$ (no knowledge of
$h$); $h$ needs the small difference $q^2-q'^2$, which is only 10–27 % of $q^2$.

**Uncertainty method: Monte Carlo, 4000 draws** (`python/analysis/module_08_final_analysis.py`).
Each draw (i) moves each of the five sensors by its own Gaussian offset (σ = 1.3 mm), the **same**
offset at all five periods because the same probes stayed in the same holes; (ii) draws $L$, $d$,
$\rho$, $c$; (iii) redraws every $\ln B_i$ and $\phi_i$ from its fit uncertainty; (iv) refits $q$, $q'$
at every period with the model of Section 3; (v) combines the five periods with their statistical
weights. Because $\nu$ scatters between periods more than its fit uncertainties allow at fixed
positions ($\chi^2$ = 18 for 4 dof, mostly the 100 and 200 s values), the excess scatter (Birge
ratio 2.1) is added to the statistical part. The positions are not averaged down, because they are
common to all periods.

| Quantity | Value | Uncertainty | Unit | Source |
| --- | --- | --- | --- | --- |
| Forcing periods $\tau$ | 100, 200, 300, 400, 500 | exact (Arduino clock) | s | `intervals_production.csv` |
| Angular frequency $\omega=2\pi/\tau$ | 0.0628, 0.0314, 0.0209, 0.0157, 0.0126 | exact | rad/s | from $\tau$ |
| Sensor positions T1–T5 | 0, 2.4, 5.0, 7.6, 10.2 | 0.13 each | cm | Module 7 hole map |
| Analysis length $L$ (first hole to tip) | 26.90 | 0.05 | cm | Module 7 |
| Rod diameter $d$ | 12.70 | 0.02 | mm | caliper, Module 7 |
| Cross-section $A=\pi d^2/4$ | 126.7 | 0.4 | mm² | from $d$ |
| Perimeter $P=\pi d$ | 39.90 | 0.06 | mm | from $d$ |
| $q$, $q'$ | Table 1 | Table 1 | m⁻¹ | spatial fits |
| Diffusivity $\kappa=\omega/(2qq')$ | 7.50 | 0.31 | 10⁻⁵ m²/s | Monte Carlo, 5 periods |
| Side-loss rate $\nu=\kappa(q^2-q'^2)$ | 1.99 | 0.07 | 10⁻³ s⁻¹ | Monte Carlo, 5 periods |
| Density $\rho$ | 2700 | 10 | kg/m³ | 6061, ASM Handbook Vol. 2 [3] |
| Specific heat $c$ | 896 | 10 | J kg⁻¹ K⁻¹ | 6061 at 25 °C [3]; ±10 covers 25–40 °C |
| **Conductivity $k=\kappa\rho c$** | **182** | **8** | W m⁻¹ K⁻¹ | Monte Carlo |
| **Heat-transfer coefficient $h=\nu\rho cA/P$** | **15.3** | **0.6** | W m⁻² K⁻¹ | Monte Carlo |

**Table 2 — Parameter table** (`data/module_08/analysis/final_parameters.csv`).

| Source (one at a time) | $\kappa$ | $\nu$ | $k$ | $h$ |
| --- | ---: | ---: | ---: | ---: |
| Amplitude and phase fits (incl. period scatter) | 0.2 % | 3.4 % | 0.2 % | 3.4 % |
| Sensor positions, ±1.3 mm, common | 4.2 % | 0.7 % | 4.2 % | 0.7 % |
| Analysis length $L$ | 0.03 % | 0.04 % | 0.03 % | 0.04 % |
| $\rho$, $c$, $d$ | — | — | 1.2 % | 1.2 % |
| **All (full Monte Carlo)** | **4.2 %** | **3.5 %** | **4.4 %** | **3.7 %** |

**Table 3 — Error budget** (`data/module_08/analysis/final_mc_budget.csv`). The positions dominate
$k$: both slopes scale with the sensor coordinates, and $\kappa\propto1/(qq')$ doubles the relative
error. They barely affect $\nu$, because a common stretch of the coordinates changes $q^2$ and
$q'^2$ together and cancels in $\kappa(q^2-q'^2)$.

![Figure 5](../figures/module_08/final_k_h_mc.png)

**Figure 5 — Monte Carlo distributions of k and h.** Left: $k$ with the handbook values for three
tempers of 6061. Right: $h$ with the range expected for natural convection plus radiation from a
horizontal 12.7 mm cylinder in still air (Section 5), and $h$ from the stationary profile.

**Change from the Part I (A5) values.** A5 quoted $\kappa=(7.57\pm0.17)\times10^{-5}$ m²/s and
$\nu=(1.91\pm0.22)\times10^{-3}$ s⁻¹, combining periods with uncertainties that already contained
the position term, and estimating the common position error by hand (2 %). The Monte Carlo
combines with the statistical weights and propagates the positions through the actual fits; it
gives a 4.2 % position error and slightly different central values. Both sets agree within their
uncertainties; the Monte Carlo values are the final ones.

## 5. Physical and model checks

**Accepted conductivity.** Handbook values for 6061 at 25 °C are 167 W m⁻¹ K⁻¹ (T6), 154 (T4), and
180 (O, annealed) [3]. Our $k$ = 182 ± 8 is 9 % (1.8σ) above T6 and agrees with O (0.2σ). We did
not adjust any parameter toward the handbook value. We do not know the temper of our bar;
Sections 7 and 8 discuss the two explanations.

**Expected heat-transfer coefficient.** For a horizontal cylinder of $d$ = 12.7 mm, 11 K above
22.8 °C room air, the Churchill–Chu correlation gives $\mathrm{Ra}\approx2\times10^3$ and
$h_\mathrm{conv}\approx6.3$ W m⁻² K⁻¹; linearized radiation adds $4\varepsilon\sigma T^3$ = 0.6
($\varepsilon$ = 0.1, bare aluminum) to 5.6 ($\varepsilon$ = 0.9, oxidized or painted). Still air
therefore predicts 7–12 W m⁻² K⁻¹. Our 15.3 ± 0.6 is 1.3–2 times larger, the size expected from
weak room drafts (forced convection grows quickly with air speed) and from heat lost through the
five thermistor holes and leads. The value is physically reasonable but not predicted precisely by
a still-air correlation.

**Stationary against periodic.** The time-averaged temperatures follow the mean profile
$\bar\theta(x)$ alone. Fitting them independently (finite insulated tip, $L$ uncertainty
propagated) at each period gives $m$ = 4.83–5.03 m⁻¹, weighted **$m$ = 4.950 ± 0.031 m⁻¹**,
against **$\sqrt{\nu/\kappa}$ = 5.15 ± 0.15 m⁻¹** from the oscillation (1.3σ) and Module 7's
stationary fin, 4.90 ± 0.04 m⁻¹. Converted to a heat-transfer coefficient with our $k$,
$h_\mathrm{stat}=m^2kd/4$ = **14.1 ± 0.6 W m⁻² K⁻¹**, against 15.3 ± 0.6 from the oscillation
(1.4σ). Two different parts of the signal give the same side loss.

**Frequency consistency.** $\kappa$ is independent of period, as it must be:
at fixed positions the five values are 7.47–7.54 × 10⁻⁵ m²/s, $\chi^2$ = 2.5 for 4 dof. $\nu$ is
not: 3.2 ± 0.4 (100 s) and 2.25 ± 0.13 (200 s) against 1.87–2.04 at 300–500 s. At 100 s, $q$
and $q'$ differ by only 5 %, so $\nu$ is most sensitive to small biases there; the excess is
counted in the uncertainty and discussed in Section 7 (nonuniform side loss).

**Reconstruction and residuals.**

![Figure 6](../figures/module_08/a5/a5_fig4_integrated_comparison.png)

**Figure 6 — Model against measurement at 300 s** (`angstrom_20261117-161210`, step 23,
2108–3907 s). (a) Analytical $T(x,t)$ from the Part I five-period $\kappa$ = 7.57 × 10⁻⁵ m²/s,
$\nu$ = 1.91 × 10⁻³ s⁻¹, and $m$ = 4.95 m⁻¹ with the measured T1 as the boundary (the final
Monte Carlo values differ by less than their uncertainty): theory alone, overlaid on the measured T1–T5, and residuals. (b) Numerical
TEC–rod model run from the setpoint with $\kappa$, $\nu$ fitted to the other four periods only
(an independent test of this period). (c) The course six-sensor simulator with handbook
properties.

- **Analytical reconstruction (a).** T3–T5 agree within 1 % in amplitude, 0.007 rad (0.4°) in
  lag, and 0.04 °C in mean. Residuals are ≤ 0.06 °C RMS and are dominated by slow room-air
  wander common to all sensors; they show no periodic structure at $\omega$, which would be the
  signature of a wrong $\kappa$ or $\nu$. **T2** is the one systematic outlier: it reads 1.2–2 %
  low in both mean and amplitude at every period, with a normal phase. The same probe read −2.1 %
  in a different hole in Module 7, so it is a thermistor gain error, not heat transport.
  Removing T2 changes $\kappa$ by −0.5 % and $\nu$ by +5 %.
- **Independent numerical model (b).** Using only the other four periods, it matches the measured
  TEC and T1 within 0.3 % and 0.6°, then T3–T5 within 1.3 % and 0.2°: within the ±1.3 mm position
  uncertainty (1.6 % in amplitude, 0.8° in lag at 300 s).
- **Course simulator (c).** Its T1 swings 60 % more because its controller closes the loop on the
  rod end, not inside the TEC base behind a contact; normalized to T1 it agrees within 0.011 in
  $B/B_1$. This is a boundary-control difference, not a failure of the rod equation (A5, Q4).

**Finite length, recalculated with the final parameters.** $mL$ = 4.950 × 0.269 = **1.33**: the mean
profile is strongly affected by the tip and the $\cosh$ form is required at every period. For the
oscillation, the relative correction $|F_\mathrm{finite}/F_\mathrm{semi}-1|$ grows with distance
from the base and with period, because the wave reflected from the tip is weaker the farther it
travels; it is negligible at 100 s and reaches **3.8 % at T5 (10.2 cm) at 500 s**, larger than the
amplitude uncertainty, so the finite fit is used from 200 s on. A semi-infinite fit at 500 s would
bias $\kappa$ by −5 % and $\nu$ by +10 %.

**Transverse Biot number, recalculated.** For a circular rod the cross-section is uniform if
conduction across the radius is fast compared with loss from the surface:
$\mathrm{Bi}_\perp=h(d/4)/k=\nu d^2/(16\kappa)$ = 15.3 × 0.003175 / 182 = **2.7 × 10⁻⁴**. The
oscillation adds a second condition, $q'R\le0.13$ (the wave does not vary across the radius).
Both are small, so the temperature is uniform over each cross-section and the one-dimensional rod
equation is justified at all five periods.

## 6. Global fit (optional check, not performed)

The primary analysis is the two-stage fit (per-sensor sine fits, then spatial fits). A global
fit of all $T_i(t)$ with shared $\kappa$, $\nu$ was not performed; the per-period residuals
(Figures 3, 4, 6) show no structure that a global fit would be needed to resolve.

## 7. Systematic errors

| Source | Effect on $k$ | Effect on $h$ | Evidence and treatment |
| --- | --- | --- | --- |
| Sensor positions (±1.3 mm, bead position in the hole) | ±4.2 %, sign unknown; a common scale error $\lambda$ gives $k\propto\lambda^2$ | ±0.7 % | Largest term; propagated in the Monte Carlo as an error common to all periods |
| Thermistor gain and thermal contact | A common probe lag or gain cancels in the slopes; T2's −2 % gain: −0.5 % if removed | +5 % if T2 removed | T2 kept, error documented; phases of T1–T5 consistent |
| Room-temperature drift (0.1 °C/h) | none (oscillation only) | stationary $h$ up to −6 % at 500 s | Drift ≤ 0.16 °C per fit window; baselines before and after the run |
| Finite rod length and tip condition | −5 % at 500 s if ignored | +10 % at 500 s if ignored | Finite insulated-tip fit from 200 s; tip-face loss ≈ $d/4$ = 3 mm extra length, < 0.1 % |
| Nonuniform side convection | small | likely raises $\nu$ at short periods | $h\propto\Delta T^{1/4}$ is larger near the hot base, where the 100–200 s waves live; explains $\nu$(100 s) > $\nu$(500 s) in direction |
| Material properties ($\rho$, $c$, temper) | $c$ rises about 0.5 % from 25 to 35 °C; temper changes $k$ by −8 % (T4) to +8 % (O) | same $\rho c$ factor | ±1.2 % from $\rho$, $c$, $d$ in the Monte Carlo; temper is the open question |
| Non-sinusoidal or poorly tracked base | none: the measured T1 is the boundary | none | T1 harmonics fitted; residuals ≤ 0.06 °C |
| Phase unwrapping | none | none | ≤ 0.6 rad between neighbours; ≤ 2.0 rad over the span |

**Table 4 — Systematic errors and the direction of their bias.**

## 8. Conclusion: credibility, limits, next step

**What we learned.** The rod temperature field is described by one-dimensional diffusion with a
linear side loss. Amplitude decay and phase lag separate the two processes: their product gives
the diffusivity, their difference the side loss. One diffusivity describes all five periods.

**Credibility.** (i) $\kappa$ is the same at five periods spanning a factor of five in frequency;
(ii) the steady mean profile, fitted independently, gives the same side loss as the oscillation;
(iii) the heat equation driven by the measured base temperature reproduces T1–T5 to within
0.06 °C RMS, and a numerical model built without the 300 s data reproduces that period within the
position uncertainty; (iv) the Biot number is $3\times10^{-4}$ and the finite-length correction is
handled explicitly. $k$ = 182 ± 8 W m⁻¹ K⁻¹ lies within the range of 6061 tempers (154–180) at its
upper end, and $h$ = 15.3 ± 0.6 W m⁻² K⁻¹ has the magnitude of natural convection plus radiation in
a room with weak drafts.

**Limits.** The conductivity is limited by the sensor positions (4.2 %), not by the temperature
measurement (0.2 %). $\nu$ varies more with period than its fit uncertainty allows, which points to
a side loss that is not perfectly uniform along the rod; $h$ is therefore an effective average
over the first 10 cm. The 9 % excess over the 6061-T6 handbook value is 1.8σ: it could be the
rod's temper (O) or a method bias in the positions.

**Next step.** The single most useful measurement is an **independent determination of this rod's
temper**, for example its electrical conductivity with an eddy-current meter (about 43 % IACS for
6061-T6, 47 % for 6061-O), which fixes $k$ through the Wiedemann–Franz law without any thermal
measurement. If it indicates T6, the excess is a method bias, and the next improvement is the
sensor positions: drill fresh, tight-fitting holes and measure the bead positions directly. If it
indicates O, the measurement is confirmed.

## 9. Reproducibility

The frozen commit `0e85096` reproduces every number above from the raw files in
`data/module_08/` (no hand-edited values). From a fresh clone:

```bash
pip install -r requirements.txt
python python/analysis/module_08_analysis_selftest.py
python python/analysis/module_08_angstrom_fit.py \
    --intervals data/module_08/intervals_production.csv --name production
python python/analysis/module_08_final_analysis.py
python python/analysis/module_08_simulation.py rod p300 --independent
python tools/make_final_figures.py
python tools/make_f1_slide_figures.py
python tools/make_a5_figures.py
python tools/make_final_pdf.py
```

The second command writes `angstrom_production.csv` (Table 1, Figures 3–4); the third writes
`final_parameters.csv`, `final_mc_budget.csv`, and Figure 5 (fixed random seed 39); the last
builds this document as a PDF. A fresh clone of the frozen commit was run with these commands and
reproduced Tables 1–3 exactly.

**Raw data and provenance.** Raw records with metadata: `data/module_08/angstrom_*.csv` and
`*_meta.txt`; S18 evidence table and run log: `docs/module_notes/module_08_angstrom.md` §§4, 6;
derivation and checks: §7, §9; five-period results: §10.

## References

1. Phys 39 (Brandeis, Fall 2026), Module 8, Parts I and II,
   <https://sethfraden.github.io/Phys39F26-course/labs/lab-09/>,
   <https://sethfraden.github.io/Phys39F26-course/labs/lab-10/>.
2. J. H. Lienhard IV and J. H. Lienhard V, *A Heat Transfer Textbook*, 6th ed. (Phlogiston Press,
   2024): fin equation (Sec. 4.5); Churchill–Chu correlation for horizontal cylinders (Ch. 8).
3. ASM International, *ASM Handbook, Vol. 2: Properties and Selection: Nonferrous Alloys and
   Special-Purpose Materials* (1990): 6061 density 2.70 g/cm³, specific heat 896 J kg⁻¹ K⁻¹,
   thermal conductivity 180 (O), 154 (T4), 167 (T6) W m⁻¹ K⁻¹ at 25 °C.

## AI use

Claude Code (an AI coding assistant) wrote the Arduino sketch extensions, the GUI, the analysis,
Monte Carlo, and simulation code, and the figures, and drafted this write-up from my notes and
results. I ran the experiments, chose the analysis decisions recorded in the notes, and
checked the results against the analysis outputs.
