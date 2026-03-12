# Power Law / Long Tail Model Analysis

## How This Model Applies

The research reaches conclusions from central tendencies. Power-law analysis asks: what happens in the tails?

## Key Insight: The Representative Scenario Fails Under Jensen's Inequality

The equity ratio is evaluated at parameter means. But braking distance scales as v² (convex). By Jensen's inequality, the average braking challenge at the average speed ≠ the average braking challenge across the distribution of speeds. If speed differentials have fat tails, the representative scenario systematically underestimates difficulty. The equity ratio of 1.003 may be an artifact of evaluating at the mean.

## Criticisms

### 1. The L/R Range (13 to 79) Suggests Power-Law Scaling
A 6:1 ratio in a sample of 20 is inconsistent with Gaussian variation. The authors should test for power-law scaling via maximum likelihood estimation. If L/R follows a power law with exponent α < 3, variance is theoretically infinite and the sample correlation of 0.91 is not a stable statistic.

### 2. 63 Events Cannot Capture Tail Behavior
Standard rule of thumb requires ~50 observations in the tail alone (Clauset et al., 2009). With 63 total events, the tail (top 10%) has 6-7 observations. Cannot distinguish power law from log-normal. How many outlier events (safety car restarts, wet weather, mechanical failures) are hidden?

### 3. Fat-Tail Scenarios Where Equity Breaks Down
- Safety car restarts: following distance → 0, tow maximal, equity ratio likely exceeds 1.5
- Extreme tire degradation asymmetry: 40-lap-old hards vs. 5-lap-old softs — braking differential dwarfs slipstream
- Wet-to-dry transitions: spatially heterogeneous grip invalidates the deterministic model

These scenarios may be 10-20% of attempts collectively. Their outcomes are likely far from equitable.

## Limitations
- Heavy-tail analysis requires larger samples than available

## Recommendations
1. Fit explicit distributional models to speed differentials and L/R ratios; test for heavy tails
2. Report equity ratio at 10th, 50th, and 90th percentiles, not just the mean
3. Perform conditional tail analysis: partition events into body (middle 80%) and tail (extreme 20%), compute equity separately
