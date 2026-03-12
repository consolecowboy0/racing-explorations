# Tipping Point / Threshold Model Analysis

## How This Model Applies

The research models equity as a smooth, continuous function. Real overtaking is dominated by sharp thresholds the smooth model cannot represent.

## Key Insight: The "Getting Alongside" Threshold — A Binary Gate the Model Ignores

The trailing car must be sufficiently alongside the leader before turn-in to have any claim to the corner. This is a step function, not a smooth gradient. A car 0.1 m short of "alongside" gets nothing; 0.1 m past it gets the full inside line. The equity ratio of 1.003 is meaningless if the trailer cannot cross this threshold.

## Criticisms

### 1. The Braking Commitment Cliff
The trailing car faces a cliff-edge decision at the braking point. At 349 km/h (~97 m/s), a braking point error of 50 milliseconds corresponds to ~4.8 meters. Given braking distances of ~150-180 m, a 3% timing error can push the driver past the feasibility boundary — from "clean pass" to "crash." The smooth equity ratio gives no indication the trailer operates on this knife-edge.

### 2. Corner Entry Position Creates a Three-Regime System
- Trailer far behind: No overtake possible
- Trailer alongside but behind: Heavily compromised line (λ=0.7-0.9)
- Trailer alongside and ahead: Controls corner (λ=0.2-0.3)

The model treats λ as fixed at 0.7. Reality has it determined by a threshold function, creating a discontinuous jump in equity at the positional threshold — a positive feedback loop near the tipping point.

### 3. The 38 ms "Equity" Conceals Bimodal Outcomes
Real overtaking outcomes are bimodal: succeed or fail. The logistic regression reveals this — steep transition with coefficient 1.18 means moving from 11 to 8 km/h advantage drops success from ~47% to ~28%. The equity point sits at the inflection of maximum uncertainty, not maximum fairness.

## Limitations
- Threshold models sacrifice the elegant closed-form solutions

## Recommendations
1. Reformulate as a threshold-crossing problem: define success only if speed differential exceeds "alongside threshold" AND braking distance fits AND position exceeds "corner ownership threshold"
2. Report the width of the transition region (the "sharpness" of the tipping point) alongside the equity ratio
