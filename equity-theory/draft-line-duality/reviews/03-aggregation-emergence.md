# Aggregation & Emergence Model Analysis

## How This Model Applies

The paper models a single representative pass, then validates against aggregate success rates from heterogeneous events. This is a textbook aggregation problem.

## Key Insight: The Ecological Fallacy at the Heart of the Validation

The paper commits a direct ecological fallacy: it infers that because the *aggregate* success rate is near 50%, *individual* pass attempts must be approximately fair contests. But the aggregate rate is a composition of highly unequal contests that happen to average out. A casino where half the games favor the house and half favor the player has a 50% aggregate win rate — no one would call that "equitable."

## Criticisms

### 1. Simpson's Paradox Risk
The aggregate 42% success rate at Montreal T10 likely decomposes as: faster-on-slower (65% success, 60% of attempts), equal-pace (30% success, 25%), slower-on-faster (10% success, 15%). The weighted average lands near 42%, but the equity story is completely different within each stratum. The equity ratio of 1.003 describes none of these subpopulations.

### 2. Strategic Endogeneity
Drivers *choose* when to attempt passes — disproportionately when they believe they have an advantage. The observed success rate is endogenous to driver decision-making, not an exogenous measure of physical equity. The paper models the inner game (inside vs. outside) while validating against data shaped by the outer game (attempt vs. don't attempt).

### 3. "The Physics Demands Competitive Racing" Is a Non-Sequitur
Even accepting the equity ratio, it describes a necessary condition (physics *permits* competitive racing under specific conditions), not a sufficient one. The pop-science claim extracts a universal from a particular.

## Limitations
- Properly modeling heterogeneity requires data the paper doesn't have (pace deltas, tire age per event)

## Recommendations
1. Replace the single scenario with Monte Carlo simulation sampling from empirically estimated distributions of pace delta, tire age, fuel load
2. Model the attempt selection process — why certain passes are attempted — to distinguish physical equity from selection-induced apparent equity
