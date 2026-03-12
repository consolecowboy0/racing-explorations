# Game Theory / Strategic Interaction Analysis

## How This Model Applies

The paper includes a 2x2 game theory extension. As a game theorist, this is where the model is most directly testable — and most flawed.

## Key Insight: This Is a Sequential (Stackelberg) Game, Not Simultaneous (Nash)

The leader commits to a line first (visible through positioning). The trailer observes and reacts. The correct solution concept is subgame-perfect equilibrium via backward induction, not Nash equilibrium of a normal form game. In Stackelberg games, the first mover (leader) has an advantage — their equilibrium payoff is at least as good as in the simultaneous game. This directly undermines the equity conclusion.

## Criticisms

### 1. The 2x2 Strategy Space Is Severely Inadequate
Missing leader strategies: partial defense, feint defense (position defensively then abandon at turn-in), variable braking point. Missing trailer strategies: late switch/dummy move, graduated dive depth, alongside-without-passing (switchback setup). At minimum 3x3 or 4x4 is needed; better would be continuous-action formulation.

### 2. This Is a Repeated Game, Not Single-Shot
Within a race, if a pass fails, the trailer tries again. The folk theorem tells us that with sufficiently high discount factor, *any* individually rational payoff is sustainable as a subgame-perfect equilibrium. The unique Nash equilibrium (O, I) at +37.9 ms is just one point in a large set of achievable outcomes.

### 3. The Empirical Validation Is Statistically Vacuous
- 90% inside frequency validates dominant strategy, not Nash equilibrium. To validate equilibrium, you need leader strategy frequencies — not provided.
- 0/6 outside passes is consistent with success probability as high as 39% (Clopper-Pearson 95% CI: [0, 0.393]). Sample too small to conclude anything.
- Selection bias: drivers attempting outside passes are in different strategic situations.

### 4. Crash Risk Is Entirely Missing
A game-theoretic model of overtaking without crash probability is like poker without the possibility of losing. Crash risk fundamentally changes the strategic calculus and is the primary reason drivers don't always dive inside.

## Limitations
- Full extensive-form games with continuous actions are analytically intractable

## Recommendations
1. Reformulate as Stackelberg extensive-form game with continuous action spaces
2. Add crash probability as a function of relative positioning and speed differential — even a simple logistic model would transform the payoff structure
