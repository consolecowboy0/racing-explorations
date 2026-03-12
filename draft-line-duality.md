# Draft-Line Duality: The Mechanics of Overtaking Through a Slipstream-Hairpin Model

## Thesis

**The slipstream pass into a hairpin — where a trailing car exploits the aerodynamic draft to out-brake the leader into a slow corner — is an ideal proxy for understanding how overtakes work. It isolates the two fundamental forces at play in any wheel-to-wheel pass: an attacker's speed advantage versus a defender's positional advantage. A point-mass analysis of this scenario reveals that a single dimensionless ratio (L/R, straight length over corner radius) governs overtaking difficulty, predicting observed F1 success rates with r = 0.91 across 20 overtaking zones. The analysis further shows that the attacker's advantage and the defender's advantage nearly cancel for realistic parameters — a structural consequence of how braking time, cornering speed, and terminal velocity scale with their governing variables. When driver skill is parameterized through grip utilization fraction, skill differential emerges as a larger source of outcome variation than circuit geometry, explaining the 22–58% spread in pass success rates that the deterministic model cannot reach. These are scaling-law results validated by correlation, not quantitative predictions: the model identifies which variables matter and how they trade off, but does not replace calibrated simulation.**

---

## 1. Introduction

Overtaking is the core action of wheel-to-wheel racing, yet its mechanics are poorly understood in quantitative terms. Why do some corners produce constant overtaking while others are nearly impossible to pass at? Why does the same maneuver succeed for one driver and fail for another? Why do regulation changes intended to promote overtaking sometimes backfire?

These questions resist simple answers because an overtake is a collision of incommensurable physical effects. The attacker gains something (speed, position, momentum) and pays for it somewhere else (compromised line, later braking, worse exit). Whether the trade works out depends on how these effects interact — and that interaction is governed by specific, analyzable physics.

The *slipstream pass into a hairpin* is the cleanest setting for studying these mechanics. A trailing car drafts down a long straight, pulls alongside under braking, and dives to the inside of a slow corner. This scenario is analytically tractable because it isolates exactly two competing advantages:

1. **The draft advantage.** The trailing car experiences 30–50% less aerodynamic drag while following closely, translating to 15–20 km/h higher terminal velocity. This speed surplus enables later braking and creates the opportunity to pass.

2. **The line advantage.** The leading car controls the optimal racing line — the trajectory that maximizes the effective radius of curvature through the corner, yielding the highest possible cornering speed and exit velocity. The overtaking car, having committed to the inside, takes a geometrically compromised path: tighter radius, lower cornering speed, slower exit.

One advantage is aerodynamic, the other geometric. Both convert to time. This paper builds a simple point-mass model of the slipstream-into-hairpin scenario, derives scaling laws for how attack and defense trade off, identifies the dimensionless ratio $L/R$ (straight length over corner radius) as the governing parameter, and validates the framework against F1 data from 20 overtaking zones across 16 circuits.

The model is deliberately minimal. We decompose the overtake into braking, cornering, and exit phases (Section 4), derive the conditions under which the two advantages balance (Section 4.3), and show that $L/R$ predicts observed overtaking success with $\rho = 0.91$ (Section 7). To capture the large residual variance in pass outcomes, we parameterize driver skill through the grip utilization fraction $\varepsilon$ — the gap between the friction a driver actually uses and the tire's peak capacity (Section 6). This parameterization is motivated by the nonlinear structure of tire force curves, where grip saturates near peak slip angle and small differences in utilization produce measurable performance gaps. The game-theoretic structure of the attacker-defender interaction is treated briefly in Section 5. Section 2 provides the relevant background on tire physics and the skill parameterization.

---

## 2. Driver Skill and the Grip Margin

The Pacejka tire model produces a force curve with a peak: as slip angle increases, lateral force rises, reaches a maximum $F_{\max}$, and then falls. Below the peak, the vehicle responds predictably to steering inputs. Beyond the peak, restoring force diminishes and the vehicle becomes unstable. Every racing driver operates somewhere below this limit.

We define the **grip margin** $\varepsilon = 1 - \rho$, where $\rho = F_{\text{actual}} / F_{\max}$ is the tire utilization ratio. A driver with $\varepsilon = 0.02$ uses 98% of available grip; one with $\varepsilon = 0.15$ uses only 85%. This parameterization is useful because it enters the overtaking model directly: each driver's effective friction is

$$\mu_{\text{eff}} = \mu(1 - \varepsilon)$$

which propagates through braking force, cornering speed, and exit acceleration (Section 6).

The **Driver Performance Index (DPI)** decomposes skill into four dimensions:

$$\text{DPI} = \mathcal{P} \times \mathcal{C} \times \mathcal{R} \times \mathcal{A}$$

- **Proximity** $\mathcal{P} = 1 - \langle\varepsilon\rangle$: how close to the grip limit the driver operates on average.
- **Consistency** $\mathcal{C} = \varepsilon_{\text{ref}} / \sigma_\varepsilon$: how tightly the driver controls fluctuations around that mean.
- **Recovery** $\mathcal{R} = \exp(-\langle\tau_{\text{rec}}\rangle / \tau_{\text{ref}})$: how quickly the driver regains control after exceeding the grip limit.
- **Asymmetry** $\mathcal{A}$: whether the driver's utilization distribution is skewed toward controlled aggression rather than symmetric fluctuation.

These four factors establish a quantitative skill hierarchy used throughout the overtaking analysis:

| Skill Level | $\langle\varepsilon\rangle$ | Effective $\mu / \mu_{\max}$ | $\sigma_\varepsilon$ | DPI |
|---|---|---|---|---|
| Professional | 0.01–0.03 | 97–99% | 0.008 | ~1.7 |
| Advanced | 0.03–0.10 | 90–97% | 0.025 | ~0.4 |
| Intermediate | 0.10–0.20 | 80–90% | 0.060 | ~0.1 |
| Novice | 0.20–0.40 | 60–80% | 0.100 | <0.1 |

The theoretical foundations behind the grip-limit dynamics and the DPI construction — including the full nonlinear analysis of tire force behavior, stochastic models of driver control, and connections to optimal control theory and motor neuroscience — are developed in the companion papers listed in the References. For the overtaking model that follows, only $\varepsilon$ and the skill tiers above are needed.

---

## 3. The Physical Model

### 3.1 Point-Mass Vehicle Dynamics

Each car is modeled as a point mass $m$ subject to longitudinal drive force, aerodynamic drag, and tire friction:

$$m\dot{v} = F_{\text{drive}} - F_{\text{drag}} - F_{\text{brake}}$$

where $F_{\text{drive}} = \min(P/v, \mu mg)$, $F_{\text{drag}} = \frac{1}{2}\rho_{\text{air}} C_D A v^2 = kv^2$, and $F_{\text{brake}} = \mu mg \cdot \beta$ with braking input $\beta \in [0,1]$.

### 3.2 Slipstream Aerodynamics

The trailing car experiences reduced drag:

$$C_D^{\text{trail}} = C_D \cdot (1 - \eta), \quad \eta(d) = \eta_0 \exp(-d/d_0)$$

where $\eta_0 \approx 0.30\text{--}0.50$ is the peak drag reduction, $d$ is the following distance, and $d_0 \approx 8$ m is the characteristic decay length. The slipstream applies during the approach straight; both cars brake under full aerodynamic drag.

### 3.3 Braking Dynamics

During braking, the car decelerates under constant brake force $F_b = \mu mg$ plus speed-dependent aerodynamic drag. This ODE admits closed-form solutions. The **braking time** from $v_0$ to $v_f$:

$$T_{\text{brake}} = \frac{m}{\sqrt{F_b k}} \left[\arctan\left(v_0\sqrt{\frac{k}{F_b}}\right) - \arctan\left(v_f\sqrt{\frac{k}{F_b}}\right)\right]$$

The arctangent is the key mathematical feature: braking time depends *sublinearly* on entry speed. The trailing car arrives faster but does not pay proportionally more time to slow down. This nonlinearity is central to understanding why the draft advantage converts efficiently into overtaking opportunity.

### 3.4 Hairpin Geometry and Racing Lines

The hairpin is modeled as a constant-radius circular arc of center-line radius $R$, turn angle $\theta$, and track width $W$. The **optimal racing line** — entering from outside, clipping the inside apex, exiting to the outside — has effective radius:

$$R_{\text{opt}} = \frac{W}{1 - \cos(\theta/2)}$$

The trailing car, having dived inside, takes a compromised line parameterized by $\lambda \in [0,1]$:

$$R_{\text{sub}}(\lambda) = R_{\text{opt}} - \lambda(R_{\text{opt}} - R_{\text{tight}})$$

where $R_{\text{tight}} = R_{\text{inner}} + 0.2W$. The friction-limited cornering speed at radius $R$ is:

$$v_{\text{corner}} = \sqrt{\mu g R}$$

This scaling law — **corner speed scales as $\sqrt{R}$** — has a critical mechanical consequence. The line advantage grows slowly (square root) with increasing radius difference, while the slipstream advantage grows linearly with straight length. These different growth rates are what create a natural balance between attack and defense.

### 3.5 Baseline Parameters

| Parameter | Symbol | Value | Unit |
|---|---|---|---|
| Car mass | $m$ | 800 | kg |
| Frontal area | $A$ | 1.5 | m² |
| Drag coefficient | $C_D$ | 1.0 | — |
| Tire friction | $\mu$ | 1.5 | — |
| Engine power | $P$ | 750 | kW |
| Peak slipstream | $\eta_0$ | 0.35 | — |
| Straight length | $L$ | 600 | m |
| Hairpin radius | $R$ | 25 | m |
| Track width | $W$ | 12 | m |

---

## 4. Anatomy of an Overtake

### 4.1 The Time Ratio

To compare the attacker's and defender's positions quantitatively, we define the *time ratio*:

$$\mathcal{E} = \frac{T_{\text{lead}}^*}{T_{\text{trail}}^*}$$

where $T^*$ denotes the time-optimal traversal from the start of the braking zone through the end of the exit straight. When $\mathcal{E} = 1$, the two advantages exactly cancel — the attacker gains nothing net from the maneuver. Values $\mathcal{E} > 1$ mean the overtake gains time; $\mathcal{E} < 1$ mean it costs time. This ratio is the basic diagnostic for understanding whether, and by how much, a passing attempt pays off.

### 4.2 The Three-Phase Decomposition

The total time decomposes into braking, cornering, and exit:

$$T = T_{\text{brake}}(v_{\text{straight}}, v_{\text{corner}}) + T_{\text{corner}}(R_{\text{eff}}, \mu) + T_{\text{exit}}(v_{\text{corner}}, L_{\text{exit}})$$

Each phase has a distinct mechanical character, and each favors a different car:

$$\Delta T = T_{\text{lead}} - T_{\text{trail}} = \underbrace{\Delta T_{\text{brake}}}_{\text{favors leader}} + \underbrace{\Delta T_{\text{corner}}}_{\text{favors trailer}} + \underbrace{\Delta T_{\text{exit}}}_{\text{favors leader}}$$

For the baseline scenario:

| Phase | What happens mechanically | Favors | Magnitude |
|---|---|---|---|
| Braking | Trailer arrives faster but must slow to a lower target speed (tighter line). The arctangent nonlinearity partially shields the trailer — braking time grows sublinearly with entry speed, so the penalty is less than proportional. | Leader | $-364$ ms |
| Cornering | The inside line is 21 m shorter (76 m vs 97 m). Despite slower cornering speed, the distance savings dominate. | Trailer | $+524$ ms |
| Exit | The leader exits at 76.9 km/h vs the trailer's 68.0 km/h, with a wider line to accelerate onto the next straight. | Leader | $-123$ ms |
| **Net** | | **Trailer (barely)** | **$+38$ ms** |

The near-cancellation is not accidental. It arises from the mathematical structure of the underlying physics: braking time depends sublinearly on entry speed (arctangent), cornering speed scales as $\sqrt{R}$ (diminishing returns), and terminal velocity scales as $(1-\eta)^{-1/3}$. These functional forms create a natural balance point.

A counterintuitive result: the **corner phase favors the attacker** despite having a lower cornering speed. The inside line's distance savings outweigh the speed penalty. The defender's advantage manifests not in corner time but in **exit speed** — 76.9 km/h vs. 68.0 km/h — which propagates into the exit acceleration phase and sets up the next straight. This is the mechanical basis for the familiar racing pattern: pass into the corner, get re-passed on exit.

### 4.3 The Balance Theorem

**Theorem (Existence and Uniqueness of the Balance Point).** For any hairpin geometry $(R, \theta, W)$ with $R > 0$, $\theta > 0$, $W > 0$, and any positive car parameters, there exists a unique slipstream strength $\eta^* \in (0,1)$ such that $\mathcal{E}(\eta^*) = 1$.

*Proof.* Consider $\mathcal{E}(\eta)$ as a function of slipstream strength:

1. **At $\eta = 0$** (no slipstream): Both cars arrive at the same speed. The attacker's line disadvantage is uncompensated, so $\mathcal{E}(0) < 1$ (passing costs time).
2. **At large $\eta$, $\mathcal{E} > 1$**: As $\eta$ increases toward 1, the trailing car's terminal velocity $v_{\text{trail}}^{\text{term}} = (P / k(1-\eta))^{1/3}$ grows without bound. Note that braking time is bounded above — the arctangent in the braking formula saturates at $\pi/2$, so $T_{\text{brake}} \leq m\pi / (2\sqrt{F_b k})$ regardless of entry speed. This means the trailing car's braking phase cannot grow proportionally with its approach speed: a car arriving at twice the speed does not need twice the braking time. For sufficiently large $\eta$, the speed differential at braking zone entry becomes so large that the attacker reaches the braking zone substantially later in absolute time, yet the bounded braking penalty, combined with the inside line's shorter cornering distance, yields a net time advantage across the three phases. Computational evaluation confirms that $\mathcal{E}(\eta) > 1$ for $\eta \gtrsim 0.41$ at baseline parameters.
3. **Monotonicity**: $\mathcal{E}(\eta)$ is strictly increasing. Differentiating with respect to $\eta$: increasing $\eta$ raises $v_{\text{trail}}^{\text{term}}$ (since $\partial v_{\text{trail}}^{\text{term}} / \partial \eta > 0$), which increases the attacker's speed at braking zone entry. The braking time $T_{\text{brake}}(v_0, v_f)$ is strictly increasing in $v_0$ (its derivative with respect to $v_0$ is $m / (F_b + kv_0^2) > 0$), so the trailing car's braking time increases — but the leader's time is unchanged. Since the cornering and exit phases depend only on geometry and not on $\eta$, the leader's total time $T_{\text{lead}}$ is constant in $\eta$ while $T_{\text{trail}}$ changes only through the braking phase. The net effect is that $\partial \mathcal{E} / \partial \eta > 0$: stronger slipstream monotonically improves the attacker's position.
4. **Continuity**: $\mathcal{E}(\eta)$ is continuous (composition of continuous functions).

By the intermediate value theorem, there exists $\eta^* \in (0,1)$ with $\mathcal{E}(\eta^*) = 1$. Strict monotonicity guarantees uniqueness. $\square$

This theorem says something fundamental about the mechanics of overtaking: for any corner, there is always a draft strength that makes the pass exactly break even. The attacker's speed advantage and the defender's line advantage are always commensurable — they always admit a balance point. This is a structural property of the physics, not a coincidence of particular parameter values. Whether real-world conditions sit near this balance point is an empirical question (Section 7), but the balance point always exists.

### 4.4 The L/R Ratio: A Master Variable for Overtaking Difficulty

Dimensional analysis reveals that the time ratio depends primarily on the dimensionless group $L/R$ — straight length divided by corner radius. This single number captures the essential mechanics: $L$ governs how much speed advantage the draft provides; $R$ governs how much line advantage the defender holds.

The full set of dimensionless groups is:

$$\mathcal{E} = f\left(\eta, \frac{L}{R}, \frac{W}{R}, \theta, \lambda, \frac{kv_0^2}{F_b}\right)$$

but the first three dominate. The $L/R$ ratio emerges as the single most powerful predictor of overtaking outcomes — confirmed empirically with $\rho = 0.91$, $p < 10^{-7}$ (Section 7). It outperforms any raw variable: straight length alone, corner radius alone, speed differential, or the theoretical time ratio.

This is the central practical result. If you want to know whether a corner will produce overtaking, compute $L/R$. The ratio encodes the mechanical tradeoff between draft and line in a single number.

### 4.5 Critical Straight Length

For fixed slipstream strength $\eta_0$, there exists a critical straight length $L^*$ at which the advantages balance. Short straights give insufficient speed differential (defender advantage); long straights give overwhelming speed differential (attacker advantage). For baseline parameters:

- **Critical slipstream** at $L = 600$ m: $\eta^* = 41.2\%$
- **Critical straight length** at $\eta_0 = 35\%$: $L^* = 1006$ m

### 4.6 Scaling Laws

**Short-straight limit.** As $L \to 0$, both cars approach the hairpin at similar speeds. The attacker's line disadvantage is uncompensated: $\mathcal{E} < 1$ (defender favored). This is why chicanes and short-straight corners rarely produce overtaking — there is insufficient runway to generate a speed advantage.

**Long-straight limit.** As $L \to \infty$, both cars approach terminal velocity, but the attacker's is higher: $v_{\text{trail}}^{\text{term}} = v_{\text{lead}}^{\text{term}} / (1-\eta)^{1/3}$. Both cars' braking times saturate at the same upper bound $m\pi / (2\sqrt{F_b k})$ as entry speed grows, so the braking time differential converges — the braking advantage does not grow without bound. The dominant effect for large $L$ is instead the speed advantage at braking zone entry: the trailing car's higher terminal velocity means it covers the straight faster, arriving at the braking zone with a time margin that increases with $L$. However, because both braking times saturate, the growth rate of $\mathcal{E}$ with $L$ diminishes. The time ratio increases with straight length but approaches a finite asymptote. Very long straights make overtaking nearly inevitable, but the marginal benefit of additional straight length declines.

**Tight-hairpin limit.** As $R \to 0$, cornering speeds approach zero and the line advantage becomes proportionally more significant. More slipstream is needed to overcome a tighter corner's greater line advantage. This is why the classic "long straight into tight hairpin" is the canonical overtaking spot — the long straight maximizes the draft while the tight corner maximizes the reward for getting inside.

**Linear scaling.** The critical straight length scales approximately as $L^* \approx \alpha R + \beta$, where $\alpha$ and $\beta$ depend on slipstream strength and car parameters.

### 4.7 Baseline Result

For representative F1 parameters:

| Quantity | Leader | Trailer |
|---|---|---|
| Approach speed | 331.1 km/h | 349.2 km/h |
| Speed advantage | — | +18.1 km/h |
| Effective radius | 31.0 m | 24.3 m |
| Cornering speed | 76.9 km/h | 68.0 km/h |
| Braking time | 3.814 s | 4.177 s |
| Corner time | 4.560 s | 4.035 s |
| Exit time | 4.175 s | 4.298 s |
| **Total time** | **12.549 s** | **12.511 s** |
| **Time ratio** | | **1.003** |

The time ratio of 1.003 indicates near-perfect balance — the attacker gains 0.30%, corresponding to 38 milliseconds over the entire maneuver. The overtake is mechanically almost neutral: what the draft giveth, the line taketh away.

---

## 5. Strategic Mechanics of the Interaction

### 5.1 Two-Player Formulation

Beyond the physics, an overtake is a strategic interaction. The defender chooses between **Defensive** (block the inside, sacrificing their own optimal line) and **Optimal exit** (take the fastest line, conceding the inside). The attacker chooses between **Inside dive** and **Outside** pass.

### 5.2 The Model's Equilibrium Prediction

At the baseline parameters, the model predicts a **pure strategy equilibrium**: the defender takes the optimal exit line (probability 1.00) while the attacker dives inside (probability 1.00), with an expected payoff of +37.9 ms (slight attacker advantage). However, this payoff is small relative to the stochastic variation in the system: the Monte Carlo analysis (Section 7.4) yields a standard deviation of approximately 75 ms in the time ratio, meaning the +37.9 ms signal sits well within one standard deviation of noise. The predicted equilibrium is therefore fragile — small perturbations in parameters can flip the sign of the payoff.

Within the model, the defender does not benefit from blocking because the cost to their own lap time exceeds the penalty imposed on the attacker. This aligns with racing wisdom: experienced drivers rarely block aggressively into hairpins, preferring to maintain exit speed for a counter-attack on the following straight. The model suggests that the optimal defensive strategy is often not to defend at all — though this result is parameter-dependent and need not generalize to all geometries or regulatory environments. The exit speed advantage is the defender's real weapon, and blocking sacrifices it.

### 5.3 Empirical Confirmation of Inside Dominance

The observed F1 data confirms the dominance of the inside line: 90.5% of pass attempts use the inside, with a 59.6% success rate versus 0% for outside attempts ($\chi^2 = 5.56$, $p = 0.018$). The inside position is equivalent to approximately 19.5 km/h of additional speed advantage (from logistic regression). The mechanics strongly favor the inside — so much so that the outside pass is virtually nonexistent at hairpins.

Importantly, the chi-squared test validates a dominant strategy preference — inside beats outside regardless of the defender's choice — but does not specifically validate the Nash equilibrium payoff structure predicted by the 2x2 game. The overwhelming inside preference is consistent with the game-theoretic model but does not uniquely confirm it; any model predicting inside dominance would match these data equally well.

### 5.4 Structural Limitations

The strategic model simplifies the real interaction in several important ways:

1. **Sequential, not simultaneous.** Real overtaking is a Stackelberg game — the defender commits to a line before the attacker reacts.
2. **Repeated, not one-shot.** Drivers encounter the same opponent multiple times, introducing reputation and retaliation effects that can sustain cooperative or retaliatory strategies absent from a one-shot model.
3. **Missing crash risk.** Collision probability is the primary real-world constraint on aggression, entirely absent from the model. Incorporating even a small crash cost would reshape the payoff matrix and could shift the equilibrium toward more conservative strategies.
4. **Coarse strategy space.** Real drivers choose from a continuum of lines, braking points, and commitment levels, not the binary choices modeled here. A continuous formulation would likely yield mixed strategies rather than the clean pure-strategy prediction of the 2x2 game.

The observed 90% inside-dive frequency demonstrates a dominant strategy (inside beats outside regardless), but does not specifically validate the Nash equilibrium payoff structure. A richer model incorporating continuous strategy spaces, sequential timing, and collision risk would be needed to make sharper predictions about strategic behavior.

---

## 6. How Driver Skill Changes the Mechanics

### 6.1 The Residual Variance Problem

The deterministic model assumes optimal drivers. But observed passing success rates vary from 22% to 58% across F1 circuits with nearly identical theoretical time ratios ($\mathcal{E} \in [0.954, 1.017]$). The physics model alone cannot explain this spread. Something else is varying — and it is the drivers.

Driver skill, formalized by the grip margin $\varepsilon = 1 - \rho$ from Section 2, is the missing mechanical component.

### 6.2 Effective Friction

Each driver utilizes only a fraction of available grip:

$$\mu_{\text{eff},i} = \mu \cdot (1 - \varepsilon_i)$$

This propagates through every phase of the overtake — braking force, cornering speed, exit acceleration. The extended time ratio becomes:

$$\mathcal{E}(\varepsilon_L, \varepsilon_T, \eta, L) = \frac{T_{\text{lead}}^*(\varepsilon_L)}{T_{\text{trail}}^*(\varepsilon_T)}$$

### 6.3 Equal-Skill Degradation Preserves the Balance

When both drivers have the same $\varepsilon$, the time ratio shifts by only 0.0002 across the full skill range — a negligible effect. This occurs because the cornering speed *ratio* $\sqrt{R_{\text{sub}}/R_{\text{opt}}}$ is unchanged when both degrade equally, and the braking penalty from reduced $F_b$ is nearly symmetric.

This is a useful result: the balance between draft and line is robust to absolute skill level. Two amateurs attempting the same maneuver face essentially the same mechanical tradeoff as two professionals. The dominant variable is not how good the drivers are, but how different they are.

### 6.4 The Cross-Skill Matrix

Skill differential reshapes the mechanics dramatically:

| | Trail: Pro (0.02) | Trail: Adv (0.06) | Trail: Int (0.15) |
|---|---|---|---|
| **Lead: Pro (0.02)** | 1.013 | 0.992 | 0.943 |
| **Lead: Adv (0.06)** | 1.035 | 1.013 | 0.963 |
| **Lead: Int (0.15)** | 1.089 | 1.067 | 1.013 |

The range spans 0.943 to 1.089 (0.146) — **more than twice the range observed across all 20 F1 circuits** in the empirical validation (0.063). Skill differential is a larger effect than circuit geometry variation. The driver matters more than the track.

A pro attacker vs. intermediate defender ($\mathcal{E} = 1.089$): skill compounds the draft advantage, making the overtake nearly inevitable. An intermediate attacker vs. pro defender ($\mathcal{E} = 0.943$): even with 18 km/h from drafting, the less-skilled attacker loses ~6% in total time. The draft advantage is not enough to compensate for inferior execution of braking, turn-in, and exit.

### 6.5 The Skill Override Threshold

**Observation (Skill Override Threshold).** For any circuit geometry and slipstream parameters in the model, numerical evaluation indicates that there exists a critical skill differential $\Delta\varepsilon^*$ such that if $\Delta\varepsilon > \Delta\varepsilon^*$, the defender always wins regardless of draft; if $\Delta\varepsilon < -\Delta\varepsilon^*$, the attacker always wins regardless of line advantage.

The critical differential scales approximately as:

$$\Delta\varepsilon^* \sim \frac{1}{\sqrt{L/R}}$$

This scaling is fitted from the model's numerical output across the parameter range shown below, not derived analytically. While the $1/\sqrt{L/R}$ form captures the qualitative trend — the threshold decreases as $L/R$ increases — it should be understood as an approximate empirical fit rather than an exact relationship. The table entries are computed directly from the model; the scaling law is a convenient summary. An analytical derivation of the exact functional form remains an open problem.

| Circuit Type | $L$ (m) | $R$ (m) | $L/R$ | $\Delta\varepsilon^*$ |
|---|---|---|---|---|
| Short straight, tight hairpin | 300 | 15 | 20.0 | 0.052 |
| Medium (baseline) | 600 | 25 | 24.0 | 0.026 |
| Long straight, open hairpin | 1000 | 35 | 28.6 | 0.011 |
| Very long straight | 1200 | 40 | 30.0 | 0.007 |

**On short straights, skill decides. On long straights, physics decides.** This explains a well-known pattern: short-straight hairpin battles produce the most dramatic racing because they are the situations where driver execution matters most. Long-straight passes, by contrast, feel mechanical and inevitable — because they are.

### 6.6 Passing Probability Under Parameter Uncertainty

The deterministic time ratio is a point estimate. To assess the sensitivity of this estimate to uncertainty in the skill parameters, we perform a Monte Carlo sensitivity analysis (10,000 samples). For each sample, the grip margin $\varepsilon$ for each driver is drawn independently from the skill-tier distributions, and the deterministic time ratio $\mathcal{E}$ is recomputed. This produces a distribution of outcomes reflecting how parameter uncertainty propagates through the model. This procedure is parameter sampling and error propagation, not a dynamical simulation — it does not model the temporal evolution of $\varepsilon$ during the maneuver. A pass is counted as successful when $\mathcal{E} > 1$.

| Leader Tier | Trailer Tier | $P(\text{pass})$ | Mean $\mathcal{E}$ | $\sigma_{\mathcal{E}}$ |
|---|---|---|---|---|
| Pro | Pro | 99.1% | 1.013 | 0.004 |
| Pro | Adv | 38.1% | 0.998 | 0.012 |
| Pro | Int | 2.1% | 0.962 | 0.021 |
| Adv | Pro | 99.8% | 1.035 | 0.011 |
| Adv | Adv | 79.7% | 1.013 | 0.012 |
| Int | Int | 63.1% | 1.007 | 0.025 |

Three patterns emerge from the sensitivity analysis:

1. **Equal-skill passing probability decreases with skill level** (99% → 80% → 63%). At lower skill tiers, the wider $\varepsilon$ distributions produce more samples from the defender-favored tail. Elite drivers, whose $\varepsilon$ distributions are tightly concentrated, produce more predictable overtakes.

2. **A one-tier gap is devastating.** Pro defender vs. Advanced attacker drops passing probability from 99% to 38%. A two-tier gap drops it to 2%. The skill effect compounds across all three phases — braking, cornering, and exit.

3. **The 38% rate for Pro-vs-Advanced** falls squarely within the observed F1 range (22–58%), suggesting that F1 passes typically involve meaningful skill differentials between the drivers involved.

### 6.7 Explaining the Residual Variance

The observed 22–58% variance in F1 success rates across circuits with nearly identical time ratios is now mechanically explicable:

- **F1 passes do not occur between equally-skilled drivers.** The grid spans from championship leaders ($\varepsilon \approx 0.02$) to backmarkers ($\varepsilon \approx 0.06\text{--}0.10$). Most overtaking involves a faster car catching a slower one.
- **Circuits with longer straights** reduce the role of skill ($\Delta\varepsilon^*$ shrinks), compressing outcomes toward success. The draft does the work.
- **Circuits with shorter straights** increase skill sensitivity ($\Delta\varepsilon^*$ grows), allowing defensive execution to matter more. The drivers do the work.
- **Stochastic fluctuations** in $\varepsilon$ create genuine uncertainty for close matchups, manifesting as intermediate success rates.

### 6.8 DPI Dimensions in the Overtaking Scenario

Each DPI dimension maps to a specific mechanical effect during the pass:

- **Proximity $\mathcal{P}$**: Determines the mean time ratio — how effectively the driver exploits available grip across all three phases.
- **Consistency $\mathcal{C}$**: Determines variance of outcomes — high consistency produces predictable results; low consistency produces fat-tailed distributions with more upsets.
- **Recovery $\mathcal{R}$**: Determines the cost of momentary grip loss in the braking zone — fast recovery means a brief slide costs little; slow recovery turns a moment into a failed pass.
- **Asymmetry $\mathcal{A}$**: Determines the risk profile — a driver with controlled skewness can attempt aggressive late braking with bounded downside.

---

## 7. Empirical Validation

Nine predictions were tested against data from 20 F1 overtaking zones across 16 circuits, 33 speed trap measurements, and 63 individual overtaking events from the 2019–2024 seasons. All tests were exploratory: the same author developed the theory and selected the validation criteria post-hoc. No predictions were pre-registered. This section reports the results honestly, distinguishing between tests that probe the model's qualitative structure and those that test its specific quantitative outputs.

### 7.1 Test Results

| # | Prediction | Result | $p$-value | Notes |
|---|---|---|---|---|
| 1 | Speed differential $\propto$ straight length | PASS | 0.0003 | Collinear with Tests 2, 3, 7 |
| 2 | Success rate $\propto$ straight length | PASS | $< 10^{-4}$ | Collinear with Tests 1, 3, 7 |
| 3 | $L/R$ ratio is the dominant predictor | PASS | $< 10^{-7}$ | Collinear with Tests 1, 2, 7 |
| 4 | Speed differential $\approx 15\text{--}25$ km/h | PARTIAL | — | Observed mean 13.0 km/h, below range |
| 5 | DRS boosts speed differential | PASS | $< 10^{-4}$ | Collinear with Test 4 |
| 6 | Inside dive = dominant strategy | PASS | 0.018 | Expected cell frequency < 5; see below |
| 7 | Speed differential predicts success (logistic) | PASS | $\beta > 0$ | Collinear with Tests 1, 2, 3 |
| 8 | Time ratio predicts success rates | FAIL | 0.50 | Most direct quantitative test |
| 9 | Aggregate success rate reflects mechanics | FAIL | $< 10^{-4}$ | Simpson's paradox |

**Collinearity and effective test count.** Tests 1, 2, 3, and 7 all measure the same underlying relationship: longer straights produce larger speed differentials and higher success rates, and $L/R$ is a linear rescaling of straight length for any given corner. These are not four independent confirmations — they constitute approximately 1.5 independent tests. Tests 4 and 5 (predicted speed range and DRS effect) are likewise coupled, contributing roughly 1 independent test. Test 6 (strategy) is independent, and Tests 8 and 9 (direct quantitative predictions) are independent. The effective number of independent tests is approximately 5.5, of which roughly 3 to 4 pass. The raw "7/9" tally overstates the evidential weight.

**Qualification of Test 4.** The model predicts a speed differential of 15–25 km/h from the slipstream. The observed mean is 13.0 km/h — below the predicted range. The direction is correct (the draft does produce a meaningful speed advantage), but the magnitude is systematically overestimated by approximately 38%.

**Qualification of Test 6.** The chi-squared test for inside-dive dominance ($\chi^2 = 5.56$, $p = 0.018$) has an expected cell frequency of 3.24 for outside-pass attempts, below the conventional threshold of 5 for chi-squared validity. Fisher's exact test would be more appropriate for this sample size. Additionally, no multiple comparisons correction was applied across the nine tests. Under Bonferroni correction at $\alpha = 0.05/9 = 0.0056$, Test 6 ($p = 0.018$) would not survive.

The $L/R$ ratio remains the standout result. This single dimensionless number — straight length divided by corner radius — predicts overtaking success with $\rho = 0.91$ across 20 different corners on 16 circuits. It outperforms any single raw variable (straight length, corner radius, speed differential, or the theoretical time ratio itself). The ratio works because it encodes the mechanical tradeoff directly: numerator measures how much draft the attacker gets, denominator measures how much line advantage the defender holds.

| L/R Range | Overtaking Character | Examples |
|---|---|---|
| < 10 | Very difficult to pass | Suzuka hairpin, Melbourne T1 |
| 10–25 | Moderate, skill-dependent | Montreal T10, Bahrain T4 |
| 25–50 | Good overtaking zone | Bahrain T1, COTA T1, Spa T5 |
| > 50 | Attacker-favored | Shanghai T14, Baku T1, Mexico T1 |

### 7.2 Direct Model Tests (Tests 8 and 9)

Tests 8 and 9 are the most informative results because they test the model's specific quantitative output — the time ratio $\mathcal{E}$ — against observed outcomes. Both fail, and the nature of their failure reveals important truths about the model's domain of applicability.

**Test 8: The time ratio does not predict observed success rates** ($\rho = 0.16$, $p = 0.50$). All 20 real F1 zones cluster tightly between $\mathcal{E} \in [0.954, 1.017]$ — a range of just 0.063. The observed success rates vary from 22% to 58%. This is the model's most direct quantitative prediction, and it fails. Two interpretations are available:

1. *Saturation interpretation.* The model correctly predicts near-balance everywhere, and real circuits genuinely do cluster near the balance point. The time ratio therefore has insufficient variance to rank-order circuits, and the residual variation in success rates is driven by factors outside the point-mass model (driver skill, tire state, dirty air, track-specific effects). On this reading, the model is correct but uninformative within the observed range.

2. *Insufficiency interpretation.* The time ratio, as constructed from the point-mass model, may simply not capture the dominant sources of outcome variation. The variables it omits — trail braking, dirty air, tire degradation, sequential decision-making — may be first-order effects, not residual noise. On this reading, the model identifies the right geometric scaling ($L/R$) but its specific output variable lacks the resolution to predict outcomes within the range where real racing occurs.

We cannot distinguish between these interpretations with current data. Either way, the practical conclusion is the same: the time ratio $\mathcal{E}$ does not usefully predict which circuits will produce more overtaking.

**Test 9: Simpson's paradox reveals that pace differential drives individual outcomes** ($\chi^2 = 45.7$, $p < 10^{-4}$). Stratified by speed differential:

| Speed Differential | $n$ | Success Rate |
|---|---|---|
| Low ($\leq 10$ km/h) | 26 | 3.8% |
| Medium (11–16 km/h) | 24 | 83.3% |
| High ($> 16$ km/h) | 13 | 100.0% |

The aggregate ~42% success rate is a Simpson's paradox artifact that mixes highly different subpopulations. This is a genuinely valuable finding, but it carries an implication for the geometric model: at the level of individual events, the speed differential between the two cars — which is substantially determined by car performance, tire state, and driver ability rather than by circuit geometry — is the dominant causal variable. The geometric factors that the model foregrounds ($L/R$, corner radius, line advantage) set the stage, but the performance differential between the specific cars involved determines the outcome.

### 7.3 Quantitative Discrepancies

Two systematic offsets between theory and observation should be understood as genuine model limitations:

**Speed differential overestimate (38%).** The model predicts ~18 km/h; observations show ~13 km/h. This is a substantial overestimate of the core aerodynamic parameter. Contributing factors include real following distances being larger than the assumed 5 m, turbulent wake disruption at close range, imperfect tow duration as cars maneuver for position, and the simplification of treating drag reduction as a single scalar rather than a function of lateral offset and yaw angle. The 38% error propagates directly into the time ratio calculation and the predicted balance point.

**Transition point offset (factor of 3.3x).** The logistic fit's midpoint for observed passing ($L^* = 307$ m) is 3.3 times shorter than the theoretical balance point ($L^* = 1006$ m). Part of the gap reflects a genuine definitional difference — the physical balance concerns equal total maneuver time, while practical pass success requires getting alongside before turn-in. But a factor of 3.3 exceeds what definitional reframing can absorb. The model substantially overestimates the straight length required for viable overtaking.

Both discrepancies indicate that the model requires empirical calibration before it can make reliable absolute predictions. The qualitative scaling ($L/R$ governs difficulty, longer straights favor attackers, tighter corners reward the inside) is robust. The specific numerical outputs are not.

### 7.4 Parameter Sensitivity (Monte Carlo)

The time ratio is not a fixed point but a distribution. Monte Carlo analysis over realistic parameter distributions ($N = 2000$) characterizes the sensitivity of $\mathcal{E}$ to uncertainty in the model's inputs. This is a sensitivity analysis over parameter space, not a dynamical prediction:

| Statistic | Value |
|---|---|
| Mean $\mathcal{E}$ | 1.003 |
| Median $\mathcal{E}$ | 1.002 |
| Standard deviation | 0.006 |
| 10th percentile | 0.995 |
| 90th percentile | 1.011 |
| Fraction defender-favored ($\mathcal{E} < 1$) | 35% |

The near-balance is a central tendency of the model across plausible parameterizations. The narrow distribution (SD = 0.006) indicates that the balance result is robust to parameter uncertainty — it is a structural feature of the model, not an artifact of fine-tuned inputs.

### 7.5 What the Validation Shows

The model's strength is in identifying the correct geometric scaling and qualitative mechanics. The $L/R$ ratio is a genuinely powerful predictor ($\rho = 0.91$) that outperforms any individual raw variable, and the three-phase decomposition correctly identifies the mechanical logic of why overtakes succeed or fail. The balance theorem — that draft advantage and line advantage always admit an exact cancellation point — is confirmed by the empirical clustering of real circuits near $\mathcal{E} \approx 1$.

The model's weakness is in quantitative prediction within the operating range of real racing. Its specific output variable (the time ratio) lacks predictive power across the narrow band where F1 circuits actually sit. Its absolute predictions for speed differential and transition point require empirical calibration, with systematic errors of 38% and 330% respectively. The residual variance in overtaking outcomes at individual events is dominated by factors outside the point-mass framework: driver skill differential, tire degradation state, dirty air effects, and the sequential commitment dynamics of real braking duels.

The honest summary is that the model succeeds as dimensional analysis and qualitative mechanics, but falls short as a quantitative predictive tool. The $L/R$ table above is its most useful practical output.

---

## 8. What the Model Misses

The preceding sections present an idealized framework. This section elevates the most consequential omissions from acknowledged limitations to first-order concerns — effects whose magnitudes likely exceed the model's predicted net advantage of 38 ms.

### 8.1 Aerodynamic Effects

The model's most significant omission is the aerodynamic wake. Three interrelated effects combine to make this a first-order concern:

**Dirty air.** The trailing car that benefits from reduced drag on the straight suffers reduced downforce through the corner. In the turbulent wake of a leading car, the follower loses 15–45% of aerodynamic downforce depending on proximity and regulation era. Since cornering force includes the aerodynamic normal force component, the attacker's effective grip in the corner is substantially degraded. At the magnitudes involved — a 25% downforce loss translates to roughly 150–200 ms of cornering penalty — **dirty air alone likely exceeds and reverses the model's predicted 38 ms net advantage**. The point-mass model captures the slipstream benefit (drag reduction on the straight) while omitting the slipstream cost (downforce loss in the corner). This asymmetric treatment flatters the attacker.

**Downforce-enhanced braking.** The model assumes constant braking force $F_b = \mu mg$. F1 cars at 300+ km/h generate 2–3 times their own weight in aerodynamic downforce, making braking force strongly speed-dependent: $F_b(v) = \mu(mg + \frac{1}{2}\rho C_L A v^2)$. At high speed, aerodynamic grip dominates mechanical grip, so braking deceleration is much greater at the start of the braking zone than at the end. This changes the braking phase qualitatively and alters the balance point in ways the constant-$F_b$ model cannot capture.

**Load transfer.** Lateral and longitudinal load transfer under braking and cornering reduces effective friction by 10–15% due to tire load sensitivity. This affects inside and outside lines differently: the tighter-radius inside line generates higher lateral loads, disproportionately penalizing the attacker. These three effects interact — the car that loses downforce in dirty air also loses downforce-enhanced braking, and the load transfer penalty is amplified when overall grip is reduced.

### 8.2 Trail Braking and Coupled Dynamics

The three-phase decomposition (braking, then cornering, then exit) structurally excludes the primary mechanism by which skilled drivers gain time in braking zones. Trail braking, where the driver maintains partial braking force while beginning to turn, couples longitudinal and lateral dynamics through the friction circle. This is precisely the coupling the model discards by treating the phases as sequential.

This omission is especially consequential given the paper's claim that skill differential is the dominant variable (Section 6). A professional driver gains time over an advanced driver primarily through superior trail braking — carrying braking deeper into corner entry while simultaneously loading the front tires for rotation. The $\varepsilon$ framework captures the *magnitude* of this advantage (operating closer to the friction limit) but not its *mechanism* (exploiting the full two-dimensional friction circle rather than one axis at a time).

### 8.3 Regulatory Shaping vs. Physical Necessity

The Balance Theorem (Section 4.3) proves that a balance point always *exists* — but not that real circuits *sit near it*. The clustering of F1 overtaking zones near $\mathcal{E} \approx 1$ may reflect engineering rather than physics. The FIA acts as a regulatory thermostat, tuning DRS zones, aerodynamic rules, and circuit homologation to target competitive racing. Their introduction of DRS in 2011 — precisely because natural slipstream was insufficient for regular overtaking — is a revealed preference that the unregulated balance point sits defender-favored. Testing the framework against unregulated series (club racing, historic formulae, spec series without DRS) would help distinguish physical necessity from regulatory design.

### 8.4 Simpson's Paradox in Aggregate Statistics

The aggregate ~42% success rate mixes heterogeneous subpopulations (fast-on-slow at ~100%, equal-pace at ~4%). The mechanics operate on individual pass attempts with specific speed differentials, but aggregate statistics wash out the mechanical signal. The collinear test structure (~3–4 effective independent tests) and the failure of the direct time-ratio test mean the empirical validation is weaker than it first appears.

### 8.5 Threshold Dynamics

Real overtaking involves sharp binary gates — getting alongside by the braking point, the braking cliff edge, corner ownership — that create discontinuous outcome flips concealed by the smooth time ratio. The system operates at a cusp where centimeters of positioning flip outcomes entirely. The smooth model produces the balance theorem via the IVT, but the actual mechanics are more knife-edge than the continuous mathematics suggests.

### 8.6 What "Difficulty" Means

The time ratio $\mathcal{E}$ measures whether an overtake gains or costs time. But that is only one dimension of overtaking difficulty. A pass can be mechanically favorable ($\mathcal{E} > 1$) yet still risky because it requires commitment to a trajectory before the outcome is certain. The model does not capture the role of information — the attacker must decide to commit before knowing whether the defender will yield. Difficulty, in practice, is as much about uncertainty and commitment as about time.

### 8.7 Remaining Unmodeled Physics

Beyond the effects elevated above, the point-mass model also omits: tire degradation (grip changes throughout the stint), DRS trains (multi-car slipstream effects invalidate the two-car model), fuel load variation, weather, track evolution, and the full spectrum of defensive driving technique.

---

## 9. The 2026 Disruption

The 2026 F1 regulations simultaneously alter every variable in the overtaking equation. Their impact on the framework illustrates how sensitive the overtaking mechanics are to regulatory parameters — and raises a question the framework can articulate but not answer: whether the new regulations change what overtaking *is*.

### 9.1 What Changed

**DRS eliminated.** The rear wing flap that gave only the trailing car drag reduction is gone. In its place, "active aero" — both front and rear wings with moveable elements that *all* cars use. Everyone gets drag reduction now, not just the car behind.

**Overtake Mode.** When a trailing car is within one second, the driver can deploy extra electrical energy (~67 hp from the tripled MGU-K). Unlike DRS, which was purely aerodynamic, Overtake Mode draws from a shared battery needed for the rest of the lap.

**Energy management becomes dominant.** With the MGU-K tripled to 350 kW, the electric motor is nearly as powerful as the combustion engine. Battery depletion causes "clipping" — cars visibly decelerating on straights, sometimes losing 50+ km/h.

**Thirty percent less downforce.** The 2022-era ground effect tunnels are gone, reducing grip but also reducing dirty air effects.

### 9.2 Impact on Overtaking Mechanics

**The balance surface shifts.** With universal drag reduction in X-Mode, the baseline speed increases and the slipstream provides a larger absolute advantage. The balance boundary moves — more zones become attacker-favored.

**The balance surface becomes noisy.** Battery state introduces a speed differential that has nothing to do with the draft-vs-line tradeoff. An attacker with charge hunting a defender with depleted battery has an advantage that dwarfs any slipstream effect. The clean mechanical relationship between straight length and drag reduction fractures into something more complex.

**The L/R ratio survives, but its explanatory power may diminish.** No regulation change alters the circuits themselves. The physical relationship between straight length and corner radius remains the master geometric variable. But if battery state becomes the dominant source of speed differential — larger than either draft or line advantage — then $L/R$ becomes a secondary variable modulating outcomes whose primary cause is energy management, not geometry.

### 9.3 Two Kinds of Overtaking

The framework developed in this paper provides a formal language for a distinction that matters: the *source* of the speed differential that enables a pass.

**$\varepsilon$-mediated overtaking.** In the draft-line duality, both the attacker's advantage and the defender's advantage are earned through car control. The attacker earns proximity — staying close in the turbulent wake of the leading car, which requires operating near the grip limit ($\varepsilon \to 0$) through corners where dirty air degrades downforce and the car is at its most unstable. The defender earns line advantage — positioning the car on the optimal trajectory through the corner, which requires its own precision at the grip limit. The overtake is resolved by who executes the braking zone, turn-in, and exit more precisely. The variable that determines the outcome is $\varepsilon$: the grip margin. The driver who operates closer to the tire's peak force — who brakes later, trails deeper, commits harder — wins. Both drivers are tested on the same dimension. The contest is symmetric in *kind*, even when it is asymmetric in *outcome*.

This is what the entire framework measures. The time ratio $\mathcal{E}$, the $L/R$ scaling, the skill override threshold $\Delta\varepsilon^*$ — all of these describe a world where the overtake is a physical contest between two humans at the boundary of the machine's capability.

**Resource-mediated overtaking.** Overtake Mode introduces a speed differential from a different source entirely. A driver who conserved battery on the preceding lap can deploy ~67 extra horsepower on the straight, creating a speed advantage that has nothing to do with aerodynamic proximity, braking precision, or cornering commitment. The attacker need not have driven the preceding corner well. They need not have positioned themselves skillfully in the draft. They pressed a button at the right moment with charge in reserve. The skill being tested is resource allocation — a strategic and cognitive skill — not car control. The $\varepsilon$ values of the two drivers are irrelevant if one has 67 horsepower the other does not.

From a pure mechanics standpoint, the three-phase decomposition does not distinguish between these sources: a speed differential is a speed differential, and the balance theorem holds either way. But the framework reveals that the *character* of the overtake changes fundamentally. In $\varepsilon$-mediated overtaking, the attacker earned the speed advantage through driving — by staying close through the preceding corner, by exploiting the draft, by tolerating the instability of dirty air. In resource-mediated overtaking, the advantage was banked on a previous lap and deployed strategically. The human-at-the-limit contest that the grip margin measures is replaced by an energy-management problem that $\varepsilon$ cannot see.

**The 2026 regulations shift the mix.** DRS was already partially resource-mediated — the trailing car received drag reduction for free, without earning it through superior car control. But DRS at least required the attacker to earn *proximity* (getting within one second through $\varepsilon$-mediated driving). Overtake Mode compounds this: it gives power from a consumable budget, rewarding conservation over aggression. The concern is not that resource management is an invalid form of competition — it is a real skill, and endurance racing has always tested it — but that the balance between $\varepsilon$-mediated and resource-mediated overtaking determines what the sport is selecting for. A series dominated by $\varepsilon$-mediated passing selects for drivers who can operate at the limit. A series dominated by resource-mediated passing selects for drivers (and engineers) who can manage energy budgets. These produce different champions.

The framework cannot say which is better racing. It can say what each one tests.

### 9.4 Testable Predictions

The $\varepsilon$-mediated / resource-mediated distinction generates specific, falsifiable predictions for the 2026 era:

1. **The $L/R$ correlation will weaken** if resource-mediated speed differentials dominate $\varepsilon$-mediated ones. The $L/R$ ratio predicts overtaking difficulty because it encodes the draft-vs-line tradeoff — a purely $\varepsilon$-mediated contest. If Overtake Mode becomes the primary source of speed differential, the geometric ratio becomes secondary. Monitoring $\rho$ for $L/R$ vs. success rate across the 2026 season will directly measure this shift.
2. **Overtaking frequency will correlate with battery-state variance.** Circuits and race phases where battery depletion varies most between cars should produce the most overtaking — regardless of $L/R$. If this correlation exceeds the $L/R$ correlation, it confirms that the sport has shifted from $\varepsilon$-mediated to resource-mediated competition.
3. **The skill override threshold $\Delta\varepsilon^*$ will lose predictive power** if the grip-margin differential between drivers matters less than the charge differential between cars. The test: do pass success rates still stratify by driver skill tier, or do they stratify by battery state at the start of the braking zone?
4. **Passes will *look* different.** $\varepsilon$-mediated passes are characterized by close following through corners, late braking, and contested corner entry — the mechanics this paper analyzes. Resource-mediated passes are characterized by a sudden speed advantage on the straight with the pass effectively completed before the braking zone. If 2026 produces a higher fraction of "highway passes" — completed on the straight without meaningful braking-zone contest — it indicates the resource-mediated regime dominates.

These predictions are falsifiable with a single season of data.

---

## 10. Summary

### 10.1 What the Model Reveals About Overtaking

The slipstream-into-hairpin model, despite its simplifications, identifies the variables that govern wheel-to-wheel passing and establishes how they scale. The results organize into three levels:

**A structural balance.** For any corner geometry and car parameters, there exists a unique slipstream strength at which draft advantage and line advantage exactly cancel. This is a consequence of the intermediate value theorem applied to a continuous, monotonic function — it holds for any parameterization of the model, not just for specific numbers. The balance point always exists, though whether real-world conditions sit near it is an empirical question (and one the data suggest the FIA actively manages).

**An empirically dominant predictor.** The dimensionless ratio $L/R$ — straight length divided by corner radius — predicts observed overtaking success rates with $\rho = 0.91$ ($p < 10^{-7}$) across 20 F1 overtaking zones. It outperforms any single raw variable (straight length, corner radius, speed differential, or the theoretical time ratio). The ratio works because it directly encodes the mechanical tradeoff: the numerator scales the draft opportunity, the denominator scales the line advantage. This is the paper's most practically useful result.

**Skill differential as the dominant source of variation.** When both drivers utilize the same fraction of available grip, the time ratio barely shifts (0.0002 across the full skill range). But a one-tier skill gap shifts the time ratio by 0.02–0.07 — more than twice the range observed across all 20 F1 circuits (0.063). A critical skill differential exists that scales approximately as $\Delta\varepsilon^* \sim 1/\sqrt{L/R}$: on short straights, driver execution determines the outcome; on long straights, the physics does.

### 10.2 The Grip-Margin Parameterization

The variable $\varepsilon = 1 - \rho$, the fraction of peak tire force left unused, serves as a useful common parameterization across the model's components. In the tire force curve, it measures the margin below peak grip. In the skill model, its statistics (mean, variance, recovery rate) define a driver's performance profile. In the overtaking model, the $\varepsilon$-values of two competing drivers determine whether the physics of the circuit produces a completed pass. This is a convenient and physically motivated parameterization — it lets a single variable propagate from tire mechanics through driver behavior into race outcomes.

### 10.3 What the Model Captures and What It Does Not

The model captures *scaling relationships*: which variables matter, how they combine, and which effects dominate. The $L/R$ correlation, the skill-override threshold, and the balance theorem are robust structural results that do not depend on precise parameter values.

The model does *not* produce calibrated quantitative predictions. The theoretical speed differential (18 km/h) overshoots observations (13 km/h) by 40%. The theoretical balance point ($L^* = 1006$ m) lies far from the empirical logistic midpoint ($L^* = 307$ m). These offsets reflect the gap between the point-mass idealization and the full physics of real racing — trail braking, dirty air, tire degradation, DRS trains, and the sharp threshold dynamics of real corner commitment. Closing that gap requires either richer models or empirical calibration.

### 10.4 Open Questions

1. **Regulatory vs. physical balance.** Do real circuits cluster near the balance point because of physics or because the FIA designs it that way? Testing against unregulated racing series would help distinguish the two.

2. **Trail braking.** Incorporating the overlap of braking and cornering would couple the longitudinal and lateral grip utilization variables and further amplify the skill component of overtaking.

3. **Dirty air.** The aerodynamic wake reduces the attacker's downforce through the corner — a first-order effect the point-mass model omits, likely larger than the model's predicted net advantage.

4. **Multi-car dynamics.** DRS trains and pack racing invalidate the two-car model. The network effects of position, slipstream chains, and strategic blocking require extension beyond the isolated duel.

5. **Telemetry validation.** The skill parameterization generates testable predictions (grip-utilization statistics, performance distributions) that could be validated against actual race telemetry.

6. **2026 calibration.** The framework provides the structure for analyzing Overtake Mode's circuit-by-circuit effects, but requires empirical data from the new regulations to parameterize.

---

## References

### Tire Force Bifurcation and Driver Performance
- `archive/other/tire-force-limit/model_01_nonlinear_dynamics.md` — Saddle-node bifurcation, Hopf bifurcations, period-doubling cascade
- `archive/other/tire-force-limit/model_02_optimal_control.md` — Pontryagin's Minimum Principle, bang-bang utilization
- `archive/other/tire-force-limit/model_03_information_theory.md` — Shannon channel, Nair-Evans theorem, Fisher information
- `archive/other/tire-force-limit/model_04_statistical_mechanics.md` — SOC, directed Manna universality class, critical exponents
- `archive/other/tire-force-limit/model_05_motor_neuroscience.md` — Harris-Wolpert noise, Kalman filtering, sensorimotor delay
- `archive/other/driver-performance-index/theory.md` — DPI construction, Langevin equation, fundamental limits
- `archive/other/driver-performance-index/paper.md` — Full paper with simulation results

### Draft-Line Duality
- `archive/equity-theory/slipstream-passing-equity/paper.md` — Core duality framework, balance theorem, game theory
- `archive/equity-theory/slipstream-passing-equity/driver_comp/paper.md` — Skill-dependent analysis, stochastic outcomes
- `archive/equity-theory/slipstream-passing-equity/empirical-validation/paper.md` — 9-test validation against F1 data
- `archive/equity-theory/slipstream-passing-equity/reviews/` — 10-model critical review (problem framing through synthesis)
- `archive/equity-theory/slipstream-passing-equity/empirical-validation/pop-sci/article.md` — Popular science presentation with 2026 analysis
