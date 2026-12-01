# Thermal Conductivity and Side Loss of a 6061-T6 Aluminum Rod from the Angstrom Method (Phys 39 Module 8, Part II)

*Author:* Tianren Yin, Team TEC 10 (single-person team) · *Date:* 2 Dec 2026

Repository: [https://github.com/tyin-source/Lab_Module_8](https://github.com/tyin-source/Lab_Module_8). Every number, table, and figure below comes from the frozen commit
[`0428ed3`](https://github.com/tyin-source/Lab_Module_8/tree/0428ed390919b3356cb17dfc4ab78b52f5c77842) (full hash `0428ed390919b3356cb17dfc4ab78b52f5c77842`). Section 9 lists the
commands that reproduce them.

---

## Summary

A thermoelectric (TEC) element under PI control drove the base of a vertical 6061-T6 aluminum rod
with a sinusoidal temperature $40+16\sin(2\pi t/\tau)\,^\circ\mathrm{C}$ at five periods,
$\tau$ = 100–500 s. Five thermistors along the rod recorded how the temperature wave shrinks and
lags with distance. From the amplitude decay $q$ and the phase slope $q'$:

| Result | Value | Comparison |
| --- | --- | --- |
| Thermal diffusivity κ | (7.50 ± 0.31) × 10⁻⁵ m²/s | — |
| Side-loss rate ν | (1.99 ± 0.07) × 10⁻³ s⁻¹ | — |
| **Thermal conductivity k** | **182 ± 8 W m⁻¹ K⁻¹** | 6061-T6 typical: 167 W m⁻¹ K⁻¹ |
| **Heat-transfer coefficient h** | **15.3 ± 0.6 W m⁻² K⁻¹** | 14.1 ± 0.6 from the stationary profile; still air: 4–9 |

The uncertainties are one standard deviation from a Monte Carlo propagation of the fit
uncertainties, the ±1.3 mm sensor positions (common to all periods), the rod length, and $\rho$,
$c$, $d$. The sensor positions dominate $k$ (4.2 %). The heat equation with these parameters,
driven by the measured base temperature, reproduces the measured temperature histories within
1 % in amplitude and 0.4° in phase. The conductivity is 1.8σ above the 6061-T6 value; the side-loss
coefficient agrees with an independent stationary measurement but is larger than still air
predicts, which points to air motion near the rod (Section 5).

---

## 1. The instrument: how Modules 1–8 create and measure the boundary condition

### 1.1 Hardware and signal chain

![Figure 1](../figures/module_08/final/final_apparatus_chain.png)

**Figure 1 — Instrument and control chain.** The Python GUI sends settings and a heartbeat; the
Arduino computes the setpoint and the PI command once per record and drives the TEC through the
H-bridge; six thermistors are read every second and returned as DATA records that the GUI saves.
The rod stands vertically on the TEC.

![Figure 2](../figures/module_08/final/final_apparatus_photo.png)

**Figure 2 — The apparatus** (photograph from Module 7). In Module 7 the rod thermistors sat in
holes 1, 5, 7, 8, 9; for Module 8 T2–T5 moved to holes 3, 5, 6, 7 (x = 2.4–10.2 cm), with the same
probes, dividers, and inputs.

- **Measurement (Modules 1, 2, 7).** Six NTC thermistors (TDK B57861S0104F040: 100 kΩ ± 1 % at
  25 °C, $B_{25/100}$ = 4540 K, 2.41 mm bead) sit in 100 kΩ voltage dividers on the 10-bit ADC
  inputs A0–A5 (4.88 mV per count with a 5.00 V reference). The Arduino averages 500 readings per
  channel for each one-second record and converts resistance to temperature with the β equation,
  $1/T=1/T_0+\beta^{-1}\ln(R/R_0)$. Averaging reduces random noise as $1/\sqrt{N}$ (Module 1):
  the record-to-record noise is ±0.01–0.02 °C (Module 7). In still air the six channels agreed
  within 0.94 °C without corrections (Module 7); a constant offset does not affect amplitudes or
  phases. One thermistor sits in the TEC base (the feedback sensor); T1–T5 sit in holes at
  $x$ = 0, 2.4, 5.0, 7.6, 10.2 cm from the first hole, held by painter's tape, ±1.3 mm (half the
  hole diameter, because the bead's position inside the hole is unknown).
- **Actuation (Modules 1–4).** Arduino pins 9 and 10 produce 490 Hz PWM (measured 484 Hz on the
  oscilloscope in Module 1). They are logic signals only: a BTS7960 H-bridge switches the 12 V
  supply (10 A current limit) through the Laird CP14-127-045 TEC. The sign of the command $u$
  (−255 to 255) selects heating or cooling, $|u|$ the duty cycle. A normally closed thermal switch
  (about 70 °C) in series with the TEC cuts the current independently of the software; a heat
  exchanger (pump and fans) cools the TEC's other face.
- **Calibration (Module 4).** The open-loop steady state gives the heating and cooling
  susceptibilities $\chi_H$ = 0.485 °C/PWM and $\chi_C$ = 0.172 °C/PWM. The TEC heats 2.8 times more
  strongly than it cools because Joule heating ($\propto I^2$) adds to the Peltier heat when
  heating and opposes it when cooling. The controller therefore multiplies every cooling command by
  $r=\chi_H/\chi_C$ = 2.82.
- **Software and safety (Modules 3–8).** The Arduino generates the setpoint on its own clock, so
  setpoint, PWM, and the six temperatures share one time base. It stops the TEC if the TEC
  thermistor exceeds 60 °C or T1 exceeds 56 °C, if a reading is missing, or if the GUI's heartbeat
  is missing for 3 s. The PySide6 GUI sends settings, plots all channels live, and writes a raw CSV
  and a metadata file for every run.

### 1.2 What each module established

| Module | Built or measured | Result carried into this analysis |
| --- | --- | --- |
| 1 | Arduino ADC, averaging, PWM | 4.88 mV per count; averaging reduces noise as $1/\sqrt{N}$; 490 Hz PWM |
| 2 | Thermistor divider; H-bridge | β-equation conversion ($B$ = 4540 K); logic PWM switches the TEC current |
| 3 | TEC wiring; manual heat/cool; first Python GUI | thermal switch in series; direction test; serial command protocol |
| 4 | Open-loop calibration; software safety | $\chi_H$ = 0.485, $\chi_C$ = 0.172 °C/PWM, $r$ = 2.82; 60 °C software and 70 °C hardware limits |
| 5 | P-only control | droop $(T_\mathrm{set}-T_\mathrm{amb})/(1+\chi_HK_p)$: 6.5 °C at $K_p$ = 0.5, 0.54 °C at $K_p$ = 32 |
| 6 | PI control; lumped TEC model | $\tau$ = 70 ± 3 s; PI removes the droop; $K_i$ trades speed for overshoot; ringing at high gain shows a second thermal state |
| 7 | Rod instrument; stationary fin | hole map ±1.3 mm; channel spread 0.94 °C; $m$ = 4.90 ± 0.04 m⁻¹, $mL$ = 1.32 |
| 8 | Angstrom method | this report |

![Figure 3](../figures/module_08/final/final_instrument_history.png)

**Figure 3 — From the TEC to the rod (Modules 4–7), redrawn from the original data**
(`data/history/`, copied from the module repositories). (a) Open-loop steady temperature against
signed PWM. (b) P-only droop against gain, with the one-lump prediction. (c) Response to a
30 → 35 °C setpoint step: P leaves a droop or rings, PI reaches the setpoint. (d) Stationary
temperature profile of the rod: the finite insulated-tip model fits, the semi-infinite exponential
does not. A stationary profile gives only $m^2=hP/(kA)$, the ratio of side loss to conduction; it
cannot separate $k$ from $h$. This is why Module 8 uses a temperature wave.

### 1.3 Boundary control in Module 8

![Figure 4](../figures/module_08/control_s18_3_7_comparison_groups.png)

**Figure 4 — Boundary control** (Module 8, S18.3–S18.7; `data/module_08/intervals_control.csv`).
Settled TEC response over three cycles, minus its mean, aligned on the reference phase.
(i) Raw PWM, zero-centered and positive-only. (ii) Feedforward, P, and PI at the same 100 s
setpoint. (iii) Initial PI ($K_p$ 6, $K_i$ 0.04) at 100, 200, 300 s. (iv) Tuning and the selected PI
($K_p$ 30, $K_i$ 0.3). Dashed: the requested amplitude, 16 °C.

Raw sinusoidal PWM gives a periodic temperature but no temperature target, and the wave is
distorted because heating is stronger than cooling. Static feedforward gave the wrong mean, an
amplitude ratio of 0.20, and a 77° lag; P alone left a −4.95 °C offset. Integral action removes the
mean error; only a high loop gain ($K_p$ = 30 PWM/°C, $K_i$ = 0.3 PWM/(°C s)) also fixes amplitude
and phase: amplitude ratio 0.94–0.96, lag 7–15°, mean error ≤ 0.08 °C at 100, 200, and 300 s, with
the same gains at every period.

**The boundary condition used in the analysis.** The rod equation needs the rod temperature at
$x=0$, so the analysis uses the **measured T1**, not the setpoint or the TEC temperature. At 300 s,
T1 has 0.47 of the TEC amplitude and lags it by 0.54 rad (thermal contact between the TEC and the
rod). Because the analysis uses only rod temperatures, imperfect control does not bias it, provided
the base temperature is periodic and settled.

### 1.4 The production record

![Figure 5](../figures/module_08/final/final_production_record.png)

**Figure 5 — Production record** (`angstrom_20261117-161210`). Setpoint, TEC, and T1–T5 for the
300, 400, and 500 s steps; grey: the settled fit intervals (2108–3907, 5115–7515, 9525–12525 s).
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
$h$ [W m⁻² K⁻¹] $P$ [m] / ($\rho c$ [J m⁻³ K⁻¹] $A$ [m²]) = s⁻¹ for $\nu$. The rod's orientation
does not enter the conduction term; it enters only through $h$ (Section 5).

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
loss, $q=q'$. The stationary profile alone gives only $m^2=\nu/\kappa$ (Figure 3d). The full
derivation and the four analytic checks (boundary value, zero tip slope, long-rod limit,
loss-free limit) are in the notes, `docs/module_notes/module_08_angstrom.md` §7.

## 3. From temperatures to q and q'

![Figure 6](../figures/module_08/angstrom_p300_fits.png)

**Figure 6 — From the 300 s record to q and q'** (interval 2108–3907 s, 6 cycles). Top: last three
cycles, data (markers) and common-time sine fits (lines). Middle: fit residuals over the whole
interval. Bottom: $\ln B$ and the unwrapped phase against position; the slopes give $q$ and $q'$.

1. **Settled interval.** Each period is analysed only after consecutive one-cycle fits agree in
   mean, amplitude, and phase within max(3σ, floor); 5–13 complete cycles per period.
2. **Common-time fit.** Each channel is fitted over the same whole cycles to
   $T_i(t)=a_i+B_i\cos(\omega t+\phi_i)$ (plus small harmonics), giving the mean $a_i$, amplitude
   $B_i$, and phase $\phi_i$ with uncertainties from the residual scatter (fit residuals
   ≤ 0.07 °C RMS).
3. **Phase convention and unwrapping.** A later peak means a smaller $\phi_i$, so the lag is
   $\phi_\mathrm{T1}-\phi_i$. Phases are unwrapped along $x$ before fitting, so that the fitted slope
   counts every full cycle of lag. Neighbouring sensors are at most 0.52 rad apart and the total
   lag over the span is at most 2.02 rad (100 s), so the unwrapping is unambiguous.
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

![Figure 7](../figures/module_08/a5/a5_fig3_spatial_fits.png)

**Figure 7 — Spatial fits at all five periods.** (a) $\ln B$, unwrapped phase, and mean against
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
positions ($\chi^2$ = 18 for 4 dof, mostly the 100 and 200 s values; Section 7), the excess
scatter (Birge ratio 2.1) is added to the statistical part. The positions are not averaged down,
because they are common to all periods.

| Quantity | Value | Uncertainty | Unit | Source |
| --- | --- | --- | --- | --- |
| Forcing periods $\tau$ | 100, 200, 300, 400, 500 | exact (Arduino clock) | s | `intervals_production.csv` |
| Angular frequency $\omega=2\pi/\tau$ | 0.0628, 0.0314, 0.0209, 0.0157, 0.0126 | exact | rad/s | from $\tau$ |
| Sensor positions T1–T5 | 0, 2.4, 5.0, 7.6, 10.2 | 0.13 each | cm | Module 7 hole map (ruler) |
| Analysis length $L$ (first hole to tip) | 26.90 | 0.05 | cm | Module 7 |
| Rod diameter $d$ | 12.70 | 0.02 | mm | calipers, Module 7 |
| Cross-section $A=\pi d^2/4$ | 126.7 | 0.4 | mm² | from $d$ |
| Perimeter $P=\pi d$ | 39.90 | 0.06 | mm | from $d$ |
| $q$, $q'$ | Table 1 | Table 1 | m⁻¹ | spatial fits |
| Diffusivity $\kappa=\omega/(2qq')$ | 7.50 | 0.31 | 10⁻⁵ m²/s | Monte Carlo, 5 periods |
| Side-loss rate $\nu=\kappa(q^2-q'^2)$ | 1.99 | 0.07 | 10⁻³ s⁻¹ | Monte Carlo, 5 periods |
| Density $\rho$ | 2700 | 10 | kg/m³ | 6061-T6, 2.70 g/cm³ [3] |
| Specific heat $c$ | 896 | 10 | J kg⁻¹ K⁻¹ | 6061-T6, 0.896 J g⁻¹ °C⁻¹ [3]; ±10 covers 25–40 °C |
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

![Figure 8](../figures/module_08/final_k_h_mc.png)

**Figure 8 — Monte Carlo distributions of k and h.** Left: $k$ with typical values for 6061 in
three tempers [3]; the course rod is 6061-T6. Right: $h$ with the range expected in still air for
the vertical rod (Section 5) and $h$ from the stationary profile.

**Change from the Part I (A5) values.** A5 quoted $\kappa=(7.57\pm0.17)\times10^{-5}$ m²/s and
$\nu=(1.91\pm0.22)\times10^{-3}$ s⁻¹, combining periods with uncertainties that already contained
the position term, and estimating the common position error by hand (2 %). The Monte Carlo
combines with the statistical weights and propagates the positions through the actual fits; it
gives a 4.2 % position error and slightly different central values. Both sets agree within their
uncertainties; the Monte Carlo values are the final ones.

## 5. Physical and model checks

**Accepted conductivity.** The course rod is 6061-T6. The typical conductivity of 6061-T6 at 25 °C
is 167 W m⁻¹ K⁻¹ (Aluminum Association data, also the course planning value) [3]; published values
for 6061-T6 vary by several percent between sources [4]. Other tempers of the same alloy: 154
(T451) and 180 W m⁻¹ K⁻¹ (O, annealed) [3]. Our $k$ = 182 ± 8 W m⁻¹ K⁻¹ is 9 % (1.8σ) above the
6061-T6 value. It would agree with annealed 6061-O (0.2σ), but nothing indicates that the rod is not
T6. We did not adjust any parameter toward the handbook value.

**Expected heat-transfer coefficient.** The rod stands vertically (Figure 2). In still air at
22.8 °C, with a rod-averaged excess temperature of about 9 K, natural convection from a vertical
cylinder 28.7 cm tall lies between 3.5 W m⁻² K⁻¹ (vertical flat plate of the same height,
Churchill–Chu, $\mathrm{Ra}_H=1.9\times10^7$; a lower bound, because the curvature of a slender rod
thins the boundary layer and raises $h$) and 6.0 W m⁻² K⁻¹ (cylinder correlation on the diameter,
$\mathrm{Ra}_d=1.7\times10^3$) [5]. Linearized radiation, $4\varepsilon\sigma\bar T^3$, adds
0.3 W m⁻² K⁻¹ for bare aluminum ($\varepsilon\approx0.05$) but 5.5 W m⁻² K⁻¹ where the blue
painter's tape ($\varepsilon\approx0.9$) covers the rod around each probe. Still air therefore
predicts **4–9 W m⁻² K⁻¹**, bracketing the course planning value of 10. Our $h$ = 15.3 ± 0.6, and
the independent stationary value 14.1 ± 0.6, are 1.7–4 times larger. A cross flow of only
0.16–0.25 m/s past the rod (Churchill–Bernstein [5]) supplies the difference; air speeds of this
size are typical near the heat exchanger's fans directly below the rod and in a ventilated room.
$h$ is therefore an effective coefficient for our laboratory conditions, not a still-air property.

**Stationary against periodic.** The time-averaged temperatures follow the mean profile
$\bar\theta(x)$ alone. Fitting them independently (finite insulated tip, $L$ uncertainty
propagated) at each period gives $m$ = 4.83–5.03 m⁻¹, weighted **$m$ = 4.950 ± 0.031 m⁻¹**,
against **$\sqrt{\nu/\kappa}$ = 5.15 ± 0.15 m⁻¹** from the oscillation (1.3σ) and Module 7's
stationary fin, 4.90 ± 0.04 m⁻¹. Converted to a heat-transfer coefficient with our $k$,
$h_\mathrm{stat}=m^2kd/4$ = **14.1 ± 0.6 W m⁻² K⁻¹**, against 15.3 ± 0.6 from the oscillation
(1.4σ). Two different parts of the signal give the same side loss.

**Frequency consistency.** $\kappa$ is independent of period, as it must be: at fixed positions
the five values are 7.47–7.54 × 10⁻⁵ m²/s, $\chi^2$ = 2.5 for 4 dof. $\nu$ is not: 3.2 ± 0.4
(100 s) and 2.25 ± 0.13 (200 s) against 1.87–2.04 at 300–500 s. At 100 s $q$ and $q'$ differ by
only 5 %, so $\nu$ is a small difference of two large numbers: a 1 s difference between the time
constants of two probes shifts one phase by $\omega\cdot1\ \mathrm{s}$ = 0.063 rad, which changes
$q'$ by 2.5 % and $\nu$ by about 50 % but $\kappa$ by only 2 %. The excess is counted in the
uncertainty (Section 4) and discussed in Section 7.

**Reconstruction and residuals.**

![Figure 9](../figures/module_08/a5/a5_fig4_integrated_comparison.png)

**Figure 9 — Model against measurement at 300 s** (`angstrom_20261117-161210`, step 23,
2108–3907 s). (a) Analytical $T(x,t)$ from the Part I five-period $\kappa$ = 7.57 × 10⁻⁵ m²/s,
$\nu$ = 1.91 × 10⁻³ s⁻¹, and $m$ = 4.95 m⁻¹ with the measured T1 as the boundary (the final Monte
Carlo values differ by less than their uncertainty): theory alone, overlaid on the measured T1–T5,
and residuals. (b) Numerical TEC–rod model run from the setpoint with $\kappa$, $\nu$ fitted to the
other four periods only (an independent test of this period). (c) The course six-sensor simulator
with handbook properties.

- **Analytical reconstruction (a).** T3–T5 agree within 1 % in amplitude, 0.007 rad (0.4°) in
  lag, and 0.04 °C in mean; their residuals are 0.05–0.06 °C RMS, dominated by slow room-air
  wander common to all sensors, with no periodic structure at $\omega$ (which would signal a wrong
  $\kappa$ or $\nu$). **T2** is the one systematic outlier (0.19 °C RMS): it reads 1.2–2 % low in
  both mean and amplitude at every period, with a normal phase. The same probe read −2.1 % in a
  different hole in Module 7, so it is a thermistor gain error, not heat transport. Removing T2
  changes $\kappa$ by −0.5 % and $\nu$ by +5 %.
- **Independent numerical model (b).** Using only the other four periods, it matches the measured
  TEC within 0.2 % and 0.2° and T1 within 0.35 % and 0.6°, then T3–T5 within 1.3 % and 0.2°: within
  the ±1.3 mm position uncertainty (1.6 % in amplitude, 0.8° in lag at 300 s).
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
(Figures 6, 7, 9) show no structure that a global fit would be needed to resolve.

## 7. Systematic errors

| Source | Effect on $k$ | Effect on $h$ | Evidence and treatment |
| --- | --- | --- | --- |
| Sensor positions (±1.3 mm, bead position in the hole) | ±4.2 %, sign unknown; a common scale error $\lambda$ gives $k\propto\lambda^2$ | ±0.7 % | Largest term; propagated in the Monte Carlo as an error common to all periods |
| Thermistor time constant (≈15 s in still air [1]) | a common lag cancels in the slopes; a difference $\Delta\tau$ between probes shifts phases by $\omega\Delta\tau$: ±2 % per second at 100 s, 5 times less at 500 s | ν at 100–200 s, ±50 % per second at 100 s | Explains in size why $\nu$ scatters only at short periods while $\kappa$ agrees; the excess scatter is in the uncertainty |
| Thermistor gain (T2, −2 %) | −0.5 % if T2 is removed | +5 % if removed | T2 kept, error documented (the error follows the probe, Module 7) |
| Room-temperature drift (0.1 °C/h) | none (oscillation only) | stationary $h$ up to −6 % at 500 s | Drift ≤ 0.16 °C per fit window; baselines before and after the run |
| Finite rod length and tip condition | −5 % at 500 s if ignored | +10 % at 500 s if ignored | Finite insulated-tip fit from 200 s; tip-face loss ≈ $d/4$ = 3 mm extra length, < 0.1 % |
| Nonuniform side loss (tape bands, hotter base, airflow) | small | $h$ is an average over the first 10 cm; tape and hotter base raise local $h$ where the short-period waves live | Tape $\varepsilon\approx0.9$ vs 0.05 bare; $h\propto\Delta T^{1/4}$; same direction as $\nu$(100 s) > $\nu$(500 s) |
| Material properties ($\rho$, $c$, temper) | $c$ rises about 0.5 % from 25 to 35 °C; tempers span −8 % (T451) to +8 % (O) around T6 | same $\rho c$ factor | ±1.2 % from $\rho$, $c$, $d$ in the Monte Carlo |
| Non-sinusoidal or poorly tracked base | none: the measured T1 is the boundary | none | T1 harmonics fitted; residuals ≤ 0.07 °C |
| Phase unwrapping | none | none | ≤ 0.52 rad between neighbours; ≤ 2.02 rad over the span |

**Table 4 — Systematic errors and the direction of their bias.**

## 8. Conclusion: credibility, limits, next step

**What I learned.** The rod's temperature field is described by one-dimensional diffusion with a
linear side loss. Amplitude decay and phase lag separate the two processes: their product gives
the diffusivity, their difference the side loss. One diffusivity describes all five periods.

**Credibility.** (i) $\kappa$ is the same at five periods spanning a factor of five in frequency;
(ii) the steady mean profile, fitted independently, gives the same side loss as the oscillation,
and Module 7's stationary fin agrees; (iii) the heat equation driven by the measured base
temperature reproduces T1–T5 to 0.06 °C RMS (T2 excepted), and a numerical model built without the
300 s data reproduces that period within the position uncertainty; (iv) the Biot number is
$3\times10^{-4}$ and the finite-length correction is handled explicitly.

**Limits.** $k$ = 182 ± 8 W m⁻¹ K⁻¹ is limited by the sensor positions (4.2 %), not by the
temperature measurement (0.2 %); it is 9 % (1.8σ) above the 6061-T6 value. $h$ = 15.3 ± 0.6
W m⁻² K⁻¹ is an effective coefficient that includes air motion near the rod and the tape bands; it
is an average over the first 10 cm, and $\nu$ varies with period at 100–200 s, where it is most
sensitive to small probe differences.

**Next step.** The single most useful next measurement is the **actual position of each bead**
(for example, probes potted at a measured depth in tight-fitting holes, or the bead positions
measured after removal). It removes the dominant 4 % term in $k$ and decides whether the 9 % excess
is a method bias. If the excess survives with positions known to ±0.3 mm, the follow-up is an
eddy-current conductivity check of the rod (6061-T6 about 43 %, 6061-O about 47 % IACS [3]),
which tests the temper without any thermal measurement.

## 9. Reproducibility

The frozen commit `0428ed3` reproduces every number above from the raw files in
`data/module_08/` and `data/history/` (no hand-edited values). From a fresh clone:

```bash
pip install -r requirements.txt
python python/analysis/module_08_analysis_selftest.py
python python/analysis/module_08_angstrom_fit.py \
    --intervals data/module_08/intervals_production.csv --name production
python python/analysis/module_08_final_analysis.py
python python/analysis/module_08_simulation.py rod p300 --independent
python tools/make_history_figure.py
python tools/make_final_figures.py
python tools/make_a5_figures.py
python tools/make_final_pdf.py
```

The second command writes `angstrom_production.csv` (Table 1, Figures 6–7); the third writes
`final_parameters.csv`, `final_mc_budget.csv`, and Figure 8 (fixed random seed 39); the history
script redraws Figure 3 from `data/history/`; the last builds this document as a PDF.

**Raw data and provenance.** Raw records with metadata: `data/module_08/angstrom_*.csv` and
`*_meta.txt`; S18 evidence table and run log: `docs/module_notes/module_08_angstrom.md` §§4, 6;
derivation and checks: §7, §9; five-period results: §10; Modules 4–7 source files and the commits
they came from: `data/history/README.md`.

## References

1. TDK Electronics, B57861S0104F040 NTC thermistor (100 kΩ ± 1 %, $B_{25/100}$ = 4540 K ± 1 %,
   2.41 mm bead, thermal time constant 15 s), distributor data sheet,
   <https://www.digikey.com/en/products/detail/epcos-tdk-electronics/B57861S0104F040V24/739890>.
2. Infineon Technologies, BTS7960 high-current PN half bridge, data sheet Rev. 1.1 (2004).
3. Aluminum Association typical properties of 6061 (ASM data sheets), as reproduced by Aerospace
   Metals (6061-T6 and 6061-O) and Protolabs (6061-T6, T451, O): density 2.70 g/cm³, specific heat
   0.896 J g⁻¹ °C⁻¹, thermal conductivity 167 (T6), 154 (T451), 180 (O) W m⁻¹ K⁻¹, electrical
   conductivity 43 % (T6) and 47 % (O) IACS,
   <https://www.aerospacemetals.com/wp-content/uploads/2023/06/Aluminum-6061-T6-6061-T651.pdf>,
   <https://www.aerospacemetals.com/wp-content/uploads/2023/06/Aluminum-6061-O.pdf>,
   <https://Protolabs.com/media/1021492/6061-t651-cnc.pdf>.
4. "6061 aluminium alloy," Wikipedia (thermal conductivity of 6061-T6 quoted as about
   152 W m⁻¹ K⁻¹), <https://en.wikipedia.org/wiki/6061_aluminium_alloy>.
5. T. L. Bergman, A. S. Lavine, F. P. Incropera, and D. P. DeWitt, *Fundamentals of Heat and Mass
   Transfer* (Wiley): air properties (Table A.4), Churchill–Chu correlations for a vertical plate
   and a horizontal cylinder, Churchill–Bernstein correlation for a cylinder in cross flow.
6. J. H. Lienhard IV and J. H. Lienhard V, *A Heat Transfer Textbook*, 6th ed. (Phlogiston Press,
   2024): fin equation (Sec. 4.5).
7. Phys 39 (Brandeis, Fall 2026), Modules 1–8,
   <https://sethfraden.github.io/Phys39F26-course/labs/lab-09/>,
   <https://sethfraden.github.io/Phys39F26-course/labs/lab-10/>.

## Acknowledgments and AI use

Modules 1–3 were done in Team TEC 8 with Joshua Aferiat; Modules 4–8 by me as Team TEC 10. I built
and wired the instrument, ran every measurement, chose the sensor layout and the analysis
decisions recorded in the notes, and checked the results against the analysis outputs. Claude Code
(an AI coding assistant) wrote the Arduino sketch extensions, the GUI, the analysis, Monte Carlo,
and simulation code, and the figures, and drafted this write-up from my notes and results.
