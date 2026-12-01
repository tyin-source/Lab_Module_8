# F1 rehearsal notes (Tianren Yin, Team TEC 10)

Rehearsal aid for the F1 appointment: 10 minutes of uninterrupted talk, then 10 minutes of
instructor questions. The presentation must stop at 10:00. These notes are a drafting aid
(see the AI-use note in the write-up). Say the ideas in your own words. The oral defense
checks whether you can reason, not whether you can recite.

Slides: `F1_slides.pdf` (11 main slides + 4 backup). Cited commit: see the slide footer and
the write-up's first page.

---

## 1. Timing plan (target 9:00, hard stop 10:00)

| # | Slide | Time | Clock at end | Must say |
| ---: | --- | ---: | ---: | --- |
| 1 | Title → The question and the answer | 0:40 | 0:40 | k = 182 ± 8, h = 15.3 ± 0.6 |
| 2 | 1. Instrument chain | 0:55 | 1:35 | one Arduino clock; measured boundary |
| 3 | 1. Control | 0:50 | 2:25 | why high-gain PI; **boundary = measured T1** |
| 4 | The data | 0:25 | 2:50 | settled intervals only |
| 5 | 2. Energy + Fourier → rod model | 1:20 | 4:10 | κ = ω/2qq′, ν = κ(q² − q′²); no loss ⇒ q = q′ |
| 6 | 3. q and q′ at 300 s | 0:55 | 5:05 | common-time fit, unwrap, slopes |
| 7 | 3. All five periods | 0:35 | 5:40 | one κ at five periods (χ² = 2.5/4) |
| 8 | 4. k and h | 1:05 | 6:45 | units; Monte Carlo; positions dominate k |
| 9 | 5. Model vs measurement | 0:45 | 7:30 | residuals ≤ 0.06 °C; independent 4-period test |
| 10 | 5. Checks and systematics | 0:40 | 8:10 | m vs √(ν/κ); tip 3.8 %; Bi⊥ = 3 × 10⁻⁴ |
| 11 | Conclusion | 0:40 | 8:50 | credible; limited by positions; next step |

**Checkpoints.** Start slide 5 by about 3:00 and slide 8 by about 6:00. If you are behind at
slide 8, say one sentence for slide 10 ("four validity checks pass; details in backup") and
go straight to the conclusion. Never skip slide 11.

---

## 2. Speaking script (~1200 words ≈ 9:15 at 130 words/min)

If a timed rehearsal runs past 9:30, cut these first: the safety sentence on slide 2, the raw-data sentence on slide 4, panel c on slide 9, and the right-hand column on slide 10.

**[1] The question and the answer (0:40)**
I'm Tianren Yin, Team TEC 10. I drove the base of a 6061 aluminum rod with a temperature
wave and watched it travel. Along the rod the wave does two things: it **shrinks**, and it
**arrives later**. The decay rate q and the lag rate q′ together separate heat conduction
from heat lost to the air. From five periods, 100 to 500 seconds, I get a conductivity
**k = 182 ± 8 W/(m·K)** and a heat-transfer coefficient **h = 15.3 ± 0.6 W/(m²·K)**. The rest of
the talk shows where these numbers come from and whether to trust them.

**[2] Instrument (0:55)**
The Python GUI sends settings and a heartbeat over USB. The Arduino does all the timing.
Once per second it averages 500 readings of each of six thermistors. It converts each
divider voltage to resistance and then to temperature with the β equation. It computes the
sinusoidal setpoint, runs the PI controller, and sends a signed PWM command to the H-bridge:
the sign picks heating or cooling, the magnitude is the duty cycle. The TEC is clamped to
the rod base. One thermistor is in the TEC; T1 to T5 are in holes at 0, 2.4, 5.0, 7.6 and
10.2 cm. The setpoint, PWM and all six temperatures share one Arduino clock, so every phase
I measure is on one time base. The run stops if the TEC passes 60 °C, T1 passes 56 °C, or
the heartbeat is missing for 3 seconds.

**[3] Control (0:50)**
Left: the same 100-second request, ±16 °C, with four controllers. Feedforward is open loop.
It reached only 20 % of the amplitude, with a 77° lag. P control leaves a 5-degree droop in
the mean. Integral action removes the droop, but at low gain the amplitude is still half.
Raising the gains to Kp = 30 and Ki = 0.3 gives amplitude ratios of 0.94–0.96 and lags of
7–15°, with the same gains at every period (right). The key point is the last line: the rod
equation needs the temperature at x = 0, so **my boundary condition is the measured T1**,
not the setpoint. Control imperfections drop out, as long as T1 is periodic and settled.

**[4] Data (0:25)**
This is the production record: setpoint, TEC, and T1 to T5 at 300, 400 and 500 s. The 100
and 200 s steps come from the pilot run with the same gains. I fit only the grey intervals,
where consecutive one-cycle fits agree within 3σ: 5 to 13 complete cycles per period.

**[5] Model (1:20)**
Take a slice of rod, length dx. **Energy conservation:** its internal energy changes at the
rate heat is conducted in, minus heat conducted out, minus heat lost through the side.
**Fourier's law** gives the conducted heat, −kA ∂T/∂x; **Newton's law of cooling** gives the side
loss, hP dx (T − T∞). Dividing by ρcA dx gives the boxed equation: θ̇ = κθ″ − νθ, where
κ = k/ρc is the diffusivity and ν = hP/ρcA is the side-loss rate. For a periodic drive the
oscillating part is Re[F(x)e^{iωt}], and substituting gives F″ = s²F with
s² = (ν + iω)/κ. Write s = q + iq′. Far from the tip the amplitude falls as e^{−qx} and the
phase lags by q′x. The imaginary part gives 2qq′ = ω/κ; the real part gives
q² − q′² = ν/κ. So **κ = ω/2qq′** and **ν = κ(q² − q′²)**. The product of the slopes depends
only on diffusion; their difference exists only because of side loss. With no loss,
q = q′.

**[6] q and q′ at 300 s (0:55)**
Here is how the data give q and q′. Top: every sensor is fitted over the same whole cycles
to a + B cos(ωt + φ). The residuals in the middle are a few hundredths of a degree with no
periodic structure. Bottom: ln B against x has slope −q; the phase against x has slope −q′.
Before fitting I unwrap the phases along x, so every full cycle of lag is counted.
Neighbours are at most 0.6 rad apart, so that is unambiguous. From 200 s on, the wave
reflected from the tip is larger than the error, so I fit the finite-rod form. At 300 s:
q = 12.29, q′ = 11.32 per meter.

**[7] Five periods (0:35)**
At all five periods the amplitude and phase fall on clean lines, steeper for faster waves.
On the right, ω/2qq′ gives the **same κ at every period**, χ² = 2.5 for 4 degrees of freedom,
across a factor of five in frequency. That is the first strong evidence that the diffusion
model is right. q − q′ grows with period: slow waves feel the side loss more.

**[8] k and h (1:05)**
k = κρc, and h = νρcA/P, which for a round rod is νρc·d/4. Units: m²/s times kg/m³ times
J/(kg·K) is W/(m·K); per second times J/(m³·K) times meters is W/(m²·K). Note that k needs
only q, q′ and ω: **no knowledge of h**. For the uncertainty I ran a Monte Carlo with 4000
draws. Each draw moves every sensor by its ±1.3 mm, **the same offset at all periods**
because the probes never moved. It also draws L, d, ρ and c, redraws every amplitude and
phase from its fit error, and refits q and q′. The budget shows k is limited by the sensor
positions, 4.2 %, not by the temperatures, 0.2 %: κ ∝ 1/qq′, so a position error enters
twice. For h the position error almost cancels; the scatter between periods dominates.

**[9] Model vs measurement (0:45)**
Panel a: the heat equation with my κ and ν, driven by the measured T1, against T1–T5 at
300 s. T3–T5 agree within 1 % in amplitude and 0.4° in phase. The residuals are under
0.06 °C RMS, with no structure at the drive frequency. A wrong κ or ν would leave a periodic
residual that grows with distance. Panel b is the stronger test: a numerical model using κ
and ν from the **other four periods only** predicts this period within 1.3 %, inside the
position uncertainty. Panel c: the course simulator agrees once normalized to T1.

**[10] Checks and systematics (0:40)**
Four checks with the final parameters. The mean temperature profile, fitted on its own,
gives m = 4.95 per meter; the oscillation gives √(ν/κ) = 5.15. They agree at 1.3σ, so two
different parts of the signal give the same side loss. mL = 1.33, so the mean profile needs
the finite cosh form. The tip reflection reaches 3.8 % at T5 at 500 s, so I use the finite
fit from 200 s. The transverse Biot number, hd/4k, is 3 × 10⁻⁴: each cross-section is at
one temperature, so the 1-D model holds. On the right: the systematic errors and the
direction of their bias.

**[11] Conclusion (0:40)**
So the result is credible. One κ fits five periods, the stationary and periodic side loss
agree, and the model reproduces the rod to 0.06 °C. k = 182 ± 8 lies in the 6061 range:
1.8σ above the T6 handbook value of 167 and equal to annealed 6061-O. h = 15.3 is above the
still-air estimate of 7–12, consistent with weak drafts and loss through the sensor holes.
The main limit is the sensor positions. Next step: measure the rod's temper independently,
for example its electrical conductivity with an eddy-current meter. If it is T6, the excess
is a position bias, and I would re-drill and measure the bead positions. Thank you.

---

## 3. The announced C6/F1 oral questions: answer outlines

A complete answer names the principle, points to a figure, table or code, and uses correct
signs and units.

**Q1. How are q and q′ obtained from the measured amplitudes and phases?**
Each channel is fitted over the same whole settled cycles to Tᵢ(t) = aᵢ + Bᵢcos(ωt + φᵢ)
(plus small harmonics); ω is exact from the Arduino clock. The fit gives Bᵢ and φᵢ with
uncertainties from the residual scatter. Then fit ln Bᵢ against xᵢ: slope −q. Fit the
unwrapped φᵢ against xᵢ: slope −q′ (the lag φ_T1 − φᵢ grows as +q′x). From 200 s on, fit the
finite insulated-tip form |F|, arg F with F ∝ cosh s(L − x)/cosh sL instead of straight lines.
*Point to:* slide 6 / write-up Fig. 3 (bottom panels), Table 1. At 300 s,
q = 12.29 ± 0.21 m⁻¹, q′ = 11.32 ± 0.19 m⁻¹. Code: `python/analysis/module_08_angstrom_fit.py`.

**Q2. Why are both amplitude decay and phase lag needed?**
There are two unknowns, κ and ν, and each slope depends on both. From s² = (ν + iω)/κ:
2qq′ = ω/κ (diffusion only) and q² − q′² = ν/κ (exists only because of side loss). Amplitude
alone gives one equation for two unknowns. Physically, diffusion both shrinks and delays
the wave. Side loss mainly shrinks it: extra decay with little extra delay, which makes
q > q′. Without loss, q = q′ exactly. Our q/q′ is 1.05 at 100 s and 1.17 at 500 s.

**Q3. Derive κ = ω/2qq′ and ν = κ(q² − q′²), including units.**
Start from θ_t = κθ_xx − νθ. Insert θ = Re[F(x)e^{iωt}]: iωF = κF″ − νF, so F″ = s²F with
s² = (ν + iω)/κ. The decaying solution is F = B₀e^{−sx}; write s = q + iq′. Then
s² = (q² − q′²) + 2iqq′. Real part: q² − q′² = ν/κ. Imaginary part: 2qq′ = ω/κ. Hence
κ = ω/(2qq′) and ν = κ(q² − q′²).
Units: ω [s⁻¹] / (q q′ [m⁻²]) = m² s⁻¹; κ [m² s⁻¹] × q² [m⁻²] = s⁻¹.
Check at 300 s: ω = 2π/300 = 0.02094 s⁻¹; 2qq′ = 278.2 m⁻² → κ = 7.53 × 10⁻⁵ m²/s;
q² − q′² = 22.9 m⁻² → ν = 1.73 × 10⁻³ s⁻¹.

**Q4. How are κ and ν converted into k and h?**
κ = k/ρc ⇒ **k = κρc**. ν = hP/(ρcA) ⇒ **h = νρcA/P = νρc·d/4** (A/P = d/4 for a circle).
Numbers: ρ = 2700 ± 10 kg/m³, c = 896 ± 10 J/(kg·K) (ASM Handbook), d = 12.70 mm.
k = 7.50 × 10⁻⁵ × 2700 × 896 ≈ 182 W/(m·K). h = 1.99 × 10⁻³ × 2700 × 896 × 3.175 × 10⁻³ ≈ 15.3 W/(m²·K).
Units: (m² s⁻¹)(kg m⁻³)(J kg⁻¹ K⁻¹) = W m⁻¹ K⁻¹; (s⁻¹)(J m⁻³ K⁻¹)(m) = W m⁻² K⁻¹.
k needs only q, q′ and ω, not h. That is the strength of the Angstrom method: convection is
sensitive to drafts, but the k measurement does not depend on it.

**Q5. Point to one residual plot or frequency-consistency check. What failure would it reveal?**
(a) Write-up Fig. 6(a) / slide 9: residuals of measured minus modeled T(x,t) at 300 s are
≤ 0.06 °C RMS, with only slow room drift common to all sensors. A wrong κ or ν (or a
non-diffusive process) would leave a **periodic residual at ω whose size grows with
distance**, because the model's amplitude and phase would drift apart from the data along
the rod.
(b) Frequency consistency, slide 7: κ is the same at five periods (χ² = 2.5 for 4 dof). If
the 1-D diffusion model failed (contact resistance between sensors, 2-D effects, wrong
positions that do not scale away), κ would drift with frequency. ν *does* scatter
(χ² = 18, mostly 100 and 200 s). That reveals a side loss that is not perfectly uniform,
and a ν that is least constrained at 100 s, where q and q′ differ by only 5 %. The excess
scatter is added to the uncertainty (Birge ratio 2.1).

**Q6. Which systematic uncertainty most limits k or h, and why?**
For **k**: the sensor positions, ±1.3 mm each (half the hole diameter; the bead's place in the
hole is unknown). Both slopes scale inversely with the coordinates. If all coordinates are
off by a factor λ, q and q′ scale as 1/λ, and κ ∝ 1/(qq′) ∝ λ². The error enters twice, and
it is common to all periods, so averaging periods does not reduce it: 4.2 % of k, against
0.2 % from the temperature fits. For **h**: the scatter between periods (3.4 %). A common
stretch cancels in ν = κ(q² − q′²) because κ ∝ λ² and q² − q′² ∝ 1/λ², so positions add only
0.7 %.
*Follow-up ready:* to bring k down to the T6 value of 167 W/(m·K), the sensor span would have
to be about 4 mm shorter than measured. That is about three times the per-hole uncertainty.
So the temper explanation (6061-O = 180) is at least as plausible as a position bias.

**Q7. How did you quantify the semi-infinite error? Why does it depend on position?**
I compared the finite insulated-tip solution, F ∝ cosh s(L − x)/cosh sL, with the semi-infinite
e^{−sx}. The relative correction |F_finite/F_semi − 1| ≈ e^{−2q(L−x)}: the tip reflects the
wave, and the reflected wave has travelled an extra 2(L − x). Sensors nearer the tip
(small L − x) see a stronger reflection, and so do long periods (small q). With
L = 26.9 cm: about 0.09 % at T5 at 100 s, and **3.8 % at T5 (10.2 cm) at 500 s**, which is
larger than the amplitude uncertainty. So the finite fit is used from 200 s on. Ignoring it
at 500 s would bias κ by −5 % and ν by +10 %. For the mean profile, mL = 1.33, so the cosh
form is needed at every period.

**Q8. Define the transverse Biot number for the circular rod. What does a small value justify?**
Bi⊥ = h L_c / k with L_c = volume/side area = (πR²)/(2πR) = R/2 = d/4. So
Bi⊥ = hd/(4k) = 15.3 × 3.175 × 10⁻³ / 182 = **2.7 × 10⁻⁴** (equivalently νd²/16κ). It compares the
conduction resistance across the radius with the convection resistance at the surface.
A small value means heat crosses the radius far faster than it leaves the surface, so each
cross-section has one temperature and **T depends only on x and t**: the 1-D rod model is
justified. (With L_c = R instead it is 5 × 10⁻⁴; still tiny.) For the oscillation there is a
second condition: q′R ≤ 0.13, so the wave does not vary across the radius at any period.

**Q9. What phase convention did you use? Why unwrap before fitting q′?**
Tᵢ = aᵢ + Bᵢcos(ωt + φᵢ). A later peak means a smaller φᵢ, so the lag behind the base is
φ_T1 − φᵢ, which grows as q′x. The fit returns each φᵢ only modulo 2π (arctan gives
(−π, π]). If a sensor's phase crossed −π it would jump by +2π, and the straight-line slope
q′ would be ruined. Unwrapping along x adds the 2π back whenever neighbours differ by more
than π, so every full cycle of lag is counted. In our data neighbours differ by at most
0.6 rad and the total lag over 10.2 cm is at most 2.0 rad (100 s), so the unwrapping is
unambiguous. If neighbours were near π apart, I would choose the branch from the predicted
q′ ≈ √(ω/2κ).

---

## 4. Likely follow-ups: hardware, software, control, thermal physics

| Question | Short answer |
| --- | --- |
| Thermistor chain? | 100 kΩ series resistor from 5 V to the ADC pin, NTC (100 kΩ at 25 °C, β = 4540 K) from pin to ground. R = R_s·N/(1023 − N). Then 1/T = 1/T₀ + ln(R/R₀)/β. Each channel is read twice and the first reading discarded (ADC multiplexer settling); 500 readings averaged per 1 s record. |
| H-bridge / PWM? | Signed command u ∈ [−255, 255]. Pin 9 PWM = heating, pin 10 PWM = cooling, only one active; \|u\| is the duty cycle. 12 V supply; hardware thermal switch (~70 °C) in series with the TEC as the last protection. |
| Why does heating beat cooling (r = 2.82)? | Peltier heat ∝ I; Joule heat I²R adds to heating but opposes cooling; passive conduction back from the hot side also fights cooling. The controller multiplies negative commands by r. |
| Why PI, not P? | P has a steady-state error (droop): it needs a nonzero error to produce the command that holds the temperature. P left −5 °C. The integral term builds up the needed command and drives the mean error to ≈ 0 (≤ 0.08 °C). |
| Anti-windup? | Conditional integration: if the next command would be beyond the ±255 limit *and* the error pushes it further, the integral is not updated. Otherwise the integral winds up during saturation and causes overshoot. |
| Why high gain helps the amplitude | The TEC + rod is roughly one lump (τ ≈ 60 s, χ ≈ 0.41 °C/PWM with the rod). Open loop attenuates by 1/√(1 + ω²τ²) and lags by arctan ωτ. Higher loop gain pushes the closed-loop bandwidth above ω. The one-lump model predicted every measured ratio and lag within a few percent. |
| Heartbeat / safety | GUI sends HB after every record; with no HB for 3 s the Arduino stops (GUI frozen, USB pulled). Software limits: TEC 60 °C, T1 56 °C; period ≥ 100 s; setpoint 10–56 °C. |
| Why compute the setpoint on the Arduino? | Setpoint, PWM and temperatures share one clock, so phases are not corrupted by USB/GUI timing jitter. |
| Why use T1, not the TEC, as boundary? | The rod equation is for the rod. Thermal contact between TEC and rod cuts the amplitude to 0.47 and adds a 0.54 rad lag at 300 s. Using the measured T1 makes control imperfections irrelevant. |
| How did you decide the data were settled? | Consecutive one-cycle fits agree in mean, amplitude and phase within max(3σ, floor). The mean profile settles slowest (rod + room). |
| Why 100–500 s? | At 100 s the wave at T5 is about 12 % of the base amplitude: still measurable. Longer periods give stronger tip reflection and a smaller q − q′ contrast at short periods. 1/q ≈ 5–10 cm matches the 10.2 cm sensor span. |
| Why is h above the still-air estimate (7–12)? | Churchill–Chu natural convection ≈ 6.3 plus radiation 0.6–5.6 (emissivity 0.1–0.9). Weak drafts raise h fast; the holes and leads add loss. ν is larger at short periods, whose waves live near the hot base, where ΔT^{1/4} convection is strongest. |
| Stationary vs periodic | Mean profile: m = 4.950 ± 0.031 m⁻¹ (Module 7: 4.90 ± 0.04). Oscillation: √(ν/κ) = 5.15 ± 0.15 (1.3σ). h_stat = m²kd/4 = 14.1 ± 0.6 vs 15.3 ± 0.6. |
| T2 outlier? | T2 reads 1.2–2 % low in mean and amplitude at every period, with a normal phase. The same probe read −2.1 % in a different hole in Module 7, so it is a gain error in the thermistor. Dropping T2: κ −0.5 %, ν +5 %. |
| Why Monte Carlo? | Positions enter nonlinearly through the refits, and the same offsets apply at all periods (correlated). The MC propagates that correlation correctly; a period-by-period analytic error would average it down wrongly. |
| Reproduce it? | Fresh clone → `pip install -r requirements.txt` → the commands in README / write-up §9. Fixed seed 39. Tables 1–3 reproduce exactly. |
| Energy-balance units | ρcA dx ∂T/∂t: (kg/m³)(J/kg·K)(m²)(m)(K/s) = W; kA ∂T/∂x: (W/m·K)(m²)(K/m) = W; hP dx ΔT: (W/m²·K)(m)(m)(K) = W. |
| Fourier's law sign | q = −k ∂T/∂x: heat flows down the temperature gradient. |
| What was AI's role? | Claude Code wrote the code and drafted the text from my notes; I ran the experiments, made the analysis decisions, and checked the results (write-up, "AI use"). Be ready to explain any line you show. |

---

## 5. Submission checklist (before the assigned time)

- [ ] Upload **`F1_Yin_writeup.pdf`** and **`F1_Yin_slides.pdf`** (in `docs/assessments/`) to Moodle F1.
- [ ] Both cite the same frozen commit: compare the slide footer and the write-up's first page.
- [ ] That commit is on GitHub (branch `claude/exciting-volta-uoustn`; merge to `main` if the grader expects `main`).
- [ ] Rehearse once with a timer and stop at 10:00; note your clock time at slides 5 and 8.
- [ ] Bring the laptop with the PDF open in full-screen presentation mode; have backup slides 13–16 ready for questions.
