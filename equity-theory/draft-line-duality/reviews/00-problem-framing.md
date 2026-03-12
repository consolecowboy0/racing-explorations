# Problem Framing: Critical Review of the Slipstream Passing Equity Theory

## The Research Under Review

A three-part research project claims to answer the question: "Is it fair when a trailing Formula 1 car uses the slipstream to overtake with late braking into a hairpin corner?"

The research consists of:

1. **A theoretical paper** (`paper.md`) that builds a point-mass vehicle model with aerodynamic drag, friction-limited braking and cornering, and geometric racing line optimization. It defines an "equity ratio" (leader's time / trailer's time), proves a theorem that an equity point always exists (via the intermediate value theorem), and finds that for realistic F1 parameters, the equity ratio is ~1.003 (38 ms advantage to the trailer over a full kilometer of racing). It includes a 2x2 game-theoretic extension finding the Nash equilibrium is (Optimal Exit, Inside Dive).

2. **An empirical validation** (`empirical-validation/paper.md`) testing 8 predictions against data from 20 F1 overtaking zones, 33 speed trap measurements, and 63 individual overtaking events. Reports 7/8 predictions confirmed. The star result is the L/R ratio (straight length / corner radius) correlating with overtaking success at ρ = 0.91.

3. **A pop-science article** (`empirical-validation/pop-sci/article.md`) presenting the findings for a general audience with 8 custom visualizations.

## Key Claims to Scrutinize

1. The equity ratio of ~1.003 means the maneuver is "approximately equitable"
2. The existence theorem (IVT-based) is mathematically meaningful and non-trivial
3. The 7/8 empirical test pass rate constitutes "strong support"
4. The L/R ratio is a genuine governing dimensionless parameter (ρ = 0.91)
5. The game theory (Nash equilibrium = Inside Dive + Optimal Exit) is validated by 90% inside-dive frequency
6. Real circuits have "evolved" to cluster near the equity point
7. The 38 ms figure is robust and meaningful
8. The data is reliable and the statistical methods appropriate

## Key Variables and Actors

- **Physical variables**: Slipstream drag reduction (η), straight length (L), corner radius (R), track width (W), tire friction (μ), car mass, power, drag coefficient
- **Strategic actors**: Leading driver, trailing driver, circuit designers, FIA regulators
- **Outcome variables**: Equity ratio, overtaking success rate, speed differential
- **Model assumptions**: Point-mass vehicle, constant-radius hairpin, separated braking/cornering phases, static slipstream, no dirty air in cornering

## What We're Looking For

Each model-thinker agent should identify **flaws, weaknesses, and blind spots** in the theory, the empirical validation, and the pop-science presentation. We want to find:
- Logical fallacies or circular reasoning
- Statistical errors or methodological weaknesses
- Unjustified assumptions that materially affect conclusions
- Missing variables or unmodeled effects that could change the answer
- Rhetorical overreach in the pop-science presentation
- Ways the research could be strengthened
