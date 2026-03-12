# Markov / Path Dependence Model Analysis

## How This Model Applies

The model treats each pass as memoryless. Path dependence analysis reveals critical history effects.

## Key Insight: The Equal-Speed Entry Assumption Hides a Critical State Dependency

The model assumes both cars start the straight at identical speeds. In reality, the trailing car typically exits the previous corner 2-5 km/h slower due to dirty air and suboptimal positioning. The slipstream must first overcome a speed deficit before creating an advantage. Correcting for a realistic 3 km/h exit speed deficit would shift the equity ratio downward — potentially below 1.0.

## Criticisms

### 1. Tire Degradation Is Non-Markovian
A trailing car spending 15 laps in dirty air has elevated front tire temperatures. By lap 16, grip may have degraded from μ=1.6 to μ=1.45 while the leader sits at μ=1.52. The equity ratio at attempt n depends on the entire history of attempts 1 through n-1 through cumulative tire wear — a textbook violation of the Markov property.

### 2. Within-Attempt Phases Are Not Conditionally Independent
The approach distance determines aerodynamic wake structure at corner entry. The wake doesn't vanish when the trailing car pulls alongside — it creates asymmetric downforce persisting through braking and corner entry. The aerodynamic state at mid-corner is a function of approach distance, not just braking state.

### 3. Fuel Load Creates Deterministic History Dependence
Fuel mass decreases ~1.5 kg/lap. Early-race and late-race overtaking attempts have different equity ratios purely from fuel state, which is a deterministic function of lap number.

## Limitations
- State-augmented Markov models become computationally expensive
- Empirical data may not have sufficient resolution to detect path effects

## Recommendations
1. Reformulate as a semi-Markov process with state vector (v, μ_lead, μ_trail, T_brake, n_attempts, lap)
2. Validate against lap-stratified data — test whether success rates remain constant across a stint or decline as path dependence predicts
