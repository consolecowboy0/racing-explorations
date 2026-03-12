# Growth & Diffusion Model Analysis

## How This Model Applies

The model is static — a snapshot of current F1 parameters. Growth and diffusion analysis reveals temporal dynamics it ignores.

## Key Insight: The 2022 Regulation Discontinuity Invalidates Cross-Era Pooling

The 2019-2024 data straddles the largest aerodynamic overhaul in decades. Pre-2022 cars lost ~45% downforce when following; post-2022 cars lose ~15%. Pooling data across this discontinuity is statistically illegitimate — the two eras have different equity ratios, different optimal strategies, and different physics.

## Criticisms

### 1. Circuit "Evolution" Is Survivorship Bias, Not Design Diffusion
The F1 calendar is curated — circuits producing poor racing are dropped. The clustering near equity is a selection effect, not design convergence. There is no documented tradition where architects target slipstream equity ratios. Counter-examples (Valencia, Korea, India) were removed, inflating the apparent clustering.

### 2. Knowledge Diffusion Shifts the Equilibrium
Tactical knowledge follows an S-curve: early-era drivers discover optimal strategies, knowledge diffuses in 1-2 seasons, defenders adapt. The equity ratio is not a constant but a function of where the grid sits on the knowledge S-curve. The data window conflates physics with adaptation.

### 3. DRS Zone Placement Is Endogenous
The FIA adjusts DRS zone lengths in response to observed overtaking rates. The observed equity near 1.0 may reflect active regulatory tuning rather than intrinsic physics. The model cannot distinguish natural equity from regulatory calibration.

## Limitations
- Historical data pre-DRS is harder to obtain
- Separating physics from regulation requires counterfactual analysis

## Recommendations
1. Split data into pre-2022 and post-2022 subsets; test whether predictions hold independently
2. Model the regulatory feedback loop explicitly — decompose observed equity into natural vs. regulated components
