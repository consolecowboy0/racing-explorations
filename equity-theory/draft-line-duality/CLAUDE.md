# Research March 9–10: Draft-Line Duality — Mechanics of Overtaking

## Project Question
The slipstream pass into a hairpin is a clean proxy for understanding how overtakes work mechanically. A trailing car drafts down a straight (gaining speed) and dives inside at the braking zone (sacrificing line). This scenario isolates the two fundamental forces in any pass — attacker speed advantage vs. defender positional advantage — and lets us decompose the mechanics quantitatively.

## Project Context
This is part of the `racing-explorations` research series. Prior work:
- **March 7**: Nonlinear dynamics and bifurcation theory at the tire force limit (5 models: nonlinear dynamics, optimal control, information theory, statistical mechanics, motor neuroscience)
- **March 8**: Driver Performance Index (DPI) — bifurcation-theoretic scalar metric with Python simulation and web visualization

## Conventions
- **Mathematical rigor**: All claims must be grounded in formal mathematics (proofs, derivations, or numerical validation)
- **Paper format**: Main deliverable is a comprehensive markdown document (`paper.md` or similar)
- **Simulation**: Python code for numerical validation, stored alongside the paper
- **Notation**: LaTeX math in markdown using `$$` blocks and `$` inline
- **Structure**: Theory first, then simulation, then conclusions
- **Python environment**: Use a local `.venv` virtual environment; install dependencies with pip

## Key Results
- **Balance theorem**: For any corner, a unique balance point always exists where draft advantage and line advantage exactly cancel (IVT on a continuous, monotonic function)
- **L/R ratio**: Straight length / corner radius is the master variable for overtaking difficulty (ρ = 0.91 against F1 data)
- **Skill override**: Driver skill differential is a larger effect than circuit geometry variation; critical threshold scales as Δε* ~ 1/√(L/R) — short straights = skill decides, long straights = physics decides
- **Time ratio (𝓔)**: Replaces the old "equity ratio" framing — measures whether a pass gains or costs time, not whether it's "fair"

## Key Physics
- **Slipstream/Draft**: Aerodynamic drag reduction for a trailing car (~30-50% drag reduction at close following distance)
- **Late braking**: The trailing car's higher straight-line speed allows later braking, but from a higher entry speed
- **Line choice**: The leading car controls the racing line into the corner, forcing the overtaking car to take a suboptimal line
- **Hairpin**: A slow, tight corner where braking performance and line choice matter most

## Tech Stack
- Python 3 with NumPy, SciPy, Matplotlib
- Markdown for the paper
- Optional: interactive visualization (see March 8 app pattern)
