# Feedback Loop / Systems Dynamics Analysis

## How This Model Applies

The model is open-loop: parameters in, equity out. Real overtaking is a closed-loop dynamical system with multiple interacting feedback mechanisms.

## Key Insight: The "Equity Is Designed, Not Discovered" Problem

The FIA acts as a thermostat controller with an implicit setpoint near "entertaining but competitive overtaking." The paper's finding that equity ratio ≈ 1.0 may be measuring the FIA's revealed preference, not an intrinsic physical property. If you measured room temperatures across 100 thermostat-controlled buildings, you'd find they cluster around 21°C — that doesn't prove 21°C is a thermodynamic equilibrium.

## Criticisms

### 1. Missing Driver Adaptation Feedback
A failed pass generates information that feeds back: the attacker learns the defender's braking point, commitment level, and vulnerability. This is a negative feedback loop (failed attempt → strategy adjustment → altered parameters) that the memoryless model ignores.

### 2. Missing Tire Degradation Feedback
Late braking → elevated tire temperature → reduced grip → must brake earlier → reduced advantage. The attacker's advantage is self-depleting. The equity ratio of 1.003 may hold for lap 1 but drift substantially by lap 15.

### 3. Trail Braking Creates Within-Maneuver Feedback
The model separates braking and cornering as independent phases. Real drivers modulate brake pressure while increasing steering angle — a tight feedback loop where the higher entry speed from drafting changes the entire trail-braking envelope, not just the braking point.

### 4. Stability Is Uncharacterized
The paper finds an equity point but never asks: is it stable? If perturbed to 1.05, do feedback loops restore it to 1.0 (attractor) or amplify the deviation (unstable)? There are reasons to suspect instability in certain regimes (defender tire wear → further disadvantage → positive feedback away from equity).

## Limitations
- Adding feedback loops sacrifices closed-form analytical solutions

## Recommendations
1. Introduce a minimal dynamic model with tire grip as a state variable that degrades with aggressive braking
2. Explicitly separate the "physics equilibrium" claim from the "regulatory equilibrium" claim — or reframe as: "modern circuits, through decades of regulatory iteration, have converged on geometries producing approximately equitable overtaking"
