# Rational Actor Model Analysis: Slipstream Passing Equity at the Hairpin

## How This Model Applies

The Rational Actor Model examines whether agents in the system are correctly modeled as utility optimizers and identifies incentive misalignments.

## Key Insight: Drivers Don't Optimize Corner Time — They Optimize Championship Points

The model's equity ratio measures lap time differential at a single corner. But rational drivers optimize expected championship points across an entire season. A 38ms advantage at one corner is meaningless if it comes with a 5% probability of contact that results in a 25-point loss. The paper conflates a physical observable (time advantage) with an economic concept (equity/fairness) without establishing that the mapping is valid.

## Criticisms

### 1. The Equity Ratio Is Not a Utility-Relevant Metric
A proper rational actor analysis would compute expected utility under different strategies, incorporating probability of successful pass, probability of contact, tire degradation costs, and downstream race effects. The paper treats "time gained" as the sole payoff, ignoring risk.

### 2. Selection Bias Invalidates the Rational Actor Framing
The dataset captures only *attempted* overtakes (63 events). It does not capture the far larger set of cases where a rational trailing driver *chose not to attempt* a pass. The observed 40-50% success rate is conditional on the decision to attack — which itself reflects the driver's private assessment of success probability. The data measures physics conditional on action, not strategic equilibrium.

### 3. Missing Agents: Teams, Regulators, Circuit Designers
- **Teams**: ~40-50% of F1 overtakes involve teammates or allied teams. Team orders break the independent-optimizer assumption.
- **FIA regulators**: The FIA introduced DRS *because* slipstream-only passing was insufficient — their revealed preference contradicts the "natural equity" claim.
- **Circuit designers**: They optimize for safety, spectator views, land constraints, and commercial considerations — not equity ratios.

### 4. The Nash Equilibrium Validation Is Circular
90% of passes being inside dives doesn't require Nash equilibrium — basic physics (shortest path, aerodynamic pull to inside) suffices. The 10% outside passes represent cases where the model fails, dismissed as noise rather than recognized as evidence of richer strategic structure.

## Limitations of This Lens
- Bounded rationality: Drivers at 300+ km/h use heuristics, not utility calculations
- The rational actor model may overstate strategic sophistication while understating instinct

## Recommendations
1. Model the full sequential game including the decision *whether* to attempt a pass (not just inside vs. outside)
2. Use revealed preference data to estimate what drivers actually optimize — if they decline favorable-looking opportunities, their utility function includes costs the model omits
