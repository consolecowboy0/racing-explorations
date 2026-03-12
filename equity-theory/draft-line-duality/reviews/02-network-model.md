# Network Model Analysis: Slipstream Passing Equity at the Hairpin

## How This Model Applies

The research treats each overtaking zone as an isolated dyadic interaction. A network model reveals what this isolation misses.

## Key Insight: DRS Trains Invalidate the Two-Car Model

In modern F1, you rarely see a clean two-car interaction. "DRS trains" of 3-8 cars within one second of each other create compounded, position-dependent slipstream effects. Car 5 in a train gets fundamentally different aerodynamics than Car 2. The equity ratio of 1.003, calibrated for a two-car interaction, may be an artifact of averaging across clean passes (where it works) and train situations (where it doesn't).

## Criticisms

### 1. The 20-Zone Sample Conflates Topologically Distinct Network Positions
A hairpin after a 1.2 km straight following a slow chicane lives in a different network position than a hairpin after 0.6 km following a fast kink. The L/R ratio correlation of 0.91 may be driven by straight-length variation (a confound) rather than the equity mechanism. A network-aware analysis would control for what feeds into each overtaking node and what follows it.

### 2. Cannot Distinguish Single-Node Equity from Circuit-Level Equity
Some circuits (e.g., Bahrain with multiple overtaking zones) enable "pass-and-repass" dynamics where the network structure guarantees equity even if individual nodes are inequitable. The research would need to show equity at isolated hairpins with no subsequent overtaking opportunity.

### 3. Multi-Car Battles Change the Strategic Space
The 2x2 game assumes two players. In reality, Car A's defensive line against Car B may open vulnerability to Car C. The Nash equilibrium of the dyadic game may not survive embedding in the larger competitive network.

## Limitations
- Network modeling creates complexity explosion — the point-mass model's simplicity is a feature
- Data sparsity prevents robust network-stratified analysis at n=20

## Recommendations
1. Stratify the validation by local circuit topology (whether subsequent overtaking exists within 3 corners, typical DRS train length)
2. Model DRS trains as chain graphs with position-dependent drag reduction — this is analytically tractable and would bound the domain of validity
