# Model 02: Optimal Control Analysis of the Driver-Vehicle System at the Tire Force Peak

## Pontryagin's Minimum Principle Applied to Minimum-Lap-Time Racing

---

## 0. Notation and Conventions

| Symbol | Meaning |
|--------|---------|
| $s$ | Arc-length along track centerline (independent variable after reparametrization) |
| $n$ | Lateral displacement from centerline |
| $\alpha$ | Heading error relative to track tangent |
| $v$ | Vehicle speed (scalar, tangent to velocity vector) |
| $\beta$ | Vehicle sideslip angle |
| $\omega$ | Yaw rate |
| $\delta$ | Steering angle (control) |
| $\xi$ | Throttle/brake command (control), $\xi \in [-1,1]$ |
| $\kappa(s)$ | Track curvature at station $s$ |
| $w(s)$ | Track half-width at station $s$ |
| $F_{x,y}^{ij}$ | Longitudinal/lateral tire forces, $i \in \{f,r\}$, $j \in \{L,R\}$ |
| $\mu$ | Peak friction coefficient |
| $F_z^{ij}$ | Normal load on tire $ij$ |
| $\rho^{ij}$ | Tire utilization ratio for tire $ij$ |
| $\lambda(\cdot)$ | Costate (adjoint) variables |
| $H$ | Pontryagin Hamiltonian |
| $L$ | Track length (total arc-length) |

We use the Einstein-like convention that repeated tire indices are summed where context is clear. Derivatives with respect to arc-length $s$ are denoted by prime ($'$), while time derivatives use dot ($\dot{(\cdot)}$).

---

## 1. Formal Optimal Control Problem Formulation

### 1.1 Vehicle State in Curvilinear Coordinates

We adopt the standard curvilinear (Frenet) frame attached to the track centerline. The six-degree-of-freedom state vector is

$$
\mathbf{x} = (n, \alpha, v, \beta, \omega, t)^\top \in \mathbb{R}^6
$$

where $t$ is absolute time, carried as a state to enable time-optimal formulations.

**Kinematic relations.** Let $\kappa(s)$ denote the signed curvature of the centerline. The transformation from the global (inertial) description to curvilinear coordinates yields the constraint

$$
\frac{ds}{dt} = \frac{v \cos(\alpha + \beta)}{1 - n\,\kappa(s)}
$$

which we denote $\dot{s} \equiv \Omega(n, \alpha, v, \beta; s)$. This expression is positive whenever the vehicle progresses forward along the track ($v > 0$, $|\alpha + \beta| < \pi/2$, $|n\,\kappa| < 1$).

### 1.2 Equations of Motion (Time Domain)

The planar vehicle dynamics in the body-fixed frame, combined with the curvilinear kinematic relations, give six ODEs in time:

$$
\dot{n} = v \sin(\alpha + \beta)
$$

$$
\dot{\alpha} = \omega - \frac{\kappa(s)\, v \cos(\alpha + \beta)}{1 - n\,\kappa(s)}
$$

$$
m\,\dot{v} = F_x^{\text{tot}} \cos\beta + F_y^{\text{tot}} \sin\beta
$$

$$
m\,v\,(\dot{\beta} + \omega) = F_y^{\text{tot}} \cos\beta - F_x^{\text{tot}} \sin\beta
$$

$$
I_z\,\dot{\omega} = \ell_f\,(F_y^{fL} + F_y^{fR})\cos\delta - \ell_r\,(F_y^{rL} + F_y^{rR}) + M_z^{\text{aero}}
$$

$$
\dot{t} = 1
$$

where $m$ is vehicle mass, $I_z$ is yaw moment of inertia, $\ell_f, \ell_r$ are front/rear axle distances from CG, and the total forces are

$$
F_x^{\text{tot}} = \sum_{i,j} F_x^{ij}, \qquad F_y^{\text{tot}} = \sum_{i,j} F_y^{ij}.
$$

### 1.3 Pacejka Magic Formula Tire Model

Each tire generates forces according to the Pacejka magic formula. For tire $ij$ with slip angle $\alpha_s^{ij}$ and longitudinal slip ratio $\sigma^{ij}$, the pure-slip lateral force is

$$
F_{y0}^{ij} = D_y \sin\!\Big(C_y \arctan\!\big(B_y \alpha_s^{ij} - E_y(B_y \alpha_s^{ij} - \arctan(B_y \alpha_s^{ij}))\big)\Big)
$$

and the pure-slip longitudinal force is

$$
F_{x0}^{ij} = D_x \sin\!\Big(C_x \arctan\!\big(B_x \sigma^{ij} - E_x(B_x \sigma^{ij} - \arctan(B_x \sigma^{ij}))\big)\Big)
$$

where $B$, $C$, $D$, $E$ are the stiffness, shape, peak, and curvature factors respectively. The peak force is

$$
D_y = \mu_y F_z^{ij}, \qquad D_x = \mu_x F_z^{ij}
$$

Combined slip is handled via the friction-ellipse weighting or the full MF 6.1 combined-slip formulation. The critical structural feature is that the cornering stiffness

$$
C_\alpha(\alpha_s) \equiv \frac{\partial F_y}{\partial \alpha_s}
$$

satisfies:

- $C_\alpha(\alpha_s) > 0$ for $|\alpha_s| < \alpha_s^*$ (ascending branch),
- $C_\alpha(\alpha_s^*) = 0$ at the peak slip angle $\alpha_s^*$,
- $C_\alpha(\alpha_s) < 0$ for $|\alpha_s| > \alpha_s^*$ (descending/saturated branch).

**Definition 1.1 (Tire Utilization Ratio).** For tire $ij$, the utilization ratio is

$$
\rho^{ij} = \frac{\sqrt{(F_x^{ij})^2 + (F_y^{ij})^2}}{\mu\, F_z^{ij}}
$$

where $\mu\,F_z^{ij}$ is the peak available friction force. The regime classification is:
- $\rho < 1$: sub-limit operation (tire in linear/ascending region),
- $\rho = 1$: limit operation (tire at friction boundary),
- $\rho > 1$: physically unrealizable in steady-state; transiently, the tire operates past peak on the descending branch with reduced force.

### 1.4 Arc-Length Reparametrization

**Objective.** Minimize lap time $T = \int_0^T dt$. Since $ds = \Omega\,dt$, we reparametrize all dynamics with $s$ as the independent variable. Define

$$
\mathbf{x}'(s) \equiv \frac{d\mathbf{x}}{ds} = \frac{1}{\Omega}\,\dot{\mathbf{x}} = \frac{1 - n\,\kappa(s)}{v\cos(\alpha+\beta)}\,\dot{\mathbf{x}}
$$

The reparametrized state equations become:

$$
n' = \frac{(1 - n\kappa)\tan(\alpha + \beta)}{1}
$$

$$
\alpha' = \frac{(1-n\kappa)\,\omega}{v\cos(\alpha+\beta)} - \kappa
$$

$$
v' = \frac{(1-n\kappa)}{m\,v\cos(\alpha+\beta)}\big(F_x^{\text{tot}}\cos\beta + F_y^{\text{tot}}\sin\beta\big)
$$

$$
\beta' = \frac{(1-n\kappa)}{v\cos(\alpha+\beta)}\!\left(\frac{F_y^{\text{tot}}\cos\beta - F_x^{\text{tot}}\sin\beta}{m\,v} - \omega\right)
$$

$$
\omega' = \frac{(1-n\kappa)}{I_z\,v\cos(\alpha+\beta)}\big(\ell_f(F_y^{fL}+F_y^{fR})\cos\delta - \ell_r(F_y^{rL}+F_y^{rR})\big)
$$

$$
t' = \frac{1-n\kappa}{v\cos(\alpha+\beta)}
$$

The cost functional in arc-length form is simply

$$
J[\mathbf{u}] = \int_0^L t'(s)\,ds = \int_0^L \frac{1-n\kappa(s)}{v\cos(\alpha+\beta)}\,ds
$$

which we write compactly as

$$
J = \int_0^L f_0(\mathbf{x}(s), s)\,ds
$$

where $f_0 = (1-n\kappa)/(v\cos(\alpha+\beta))$.

### 1.5 Constraints

**Friction circle constraints (path constraints on controls/states).** For each tire $ij$:

$$
g^{ij}(\mathbf{x}, \mathbf{u}, s) \equiv (F_x^{ij})^2 + (F_y^{ij})^2 - (\mu\, F_z^{ij})^2 \leq 0
$$

This defines $\rho^{ij} \leq 1$. In practice, with four tires this gives four inequality constraints.

**Track boundary constraints:**

$$
-w(s) \leq n(s) \leq w(s)
$$

or equivalently, two inequality constraints:

$$
g_{\text{track}}^\pm(s) \equiv \pm n(s) - w(s) \leq 0
$$

**Actuator limits:**

$$
|\delta| \leq \delta_{\max}, \qquad -1 \leq \xi \leq 1
$$

**Periodicity conditions (closed circuit).** For a closed track of length $L$:

$$
\mathbf{x}(0) = \mathbf{x}(L) \quad \text{(modulo time: } n(0)=n(L),\; \alpha(0)=\alpha(L),\; v(0)=v(L),\; \beta(0)=\beta(L),\; \omega(0)=\omega(L)\text{)}
$$

Time is excluded from periodicity: $t(L) - t(0) = T$ is the lap time to be minimized.

### 1.6 Complete OCP Statement

$$
\boxed{
\begin{aligned}
&\min_{\mathbf{u}(\cdot)} \quad J = \int_0^L \frac{1-n\kappa(s)}{v\cos(\alpha+\beta)}\,ds \\[6pt]
&\text{subject to:} \\
&\quad \mathbf{x}'(s) = \mathbf{f}(\mathbf{x}(s), \mathbf{u}(s), s), \quad s \in [0, L] \\
&\quad g^{ij}(\mathbf{x}, \mathbf{u}, s) \leq 0, \quad \forall\, i \in \{f,r\},\; j \in \{L,R\} \\
&\quad |n(s)| \leq w(s) \\
&\quad \mathbf{u}(s) \in \mathcal{U} \\
&\quad \mathbf{x}_{\text{periodic}}(0) = \mathbf{x}_{\text{periodic}}(L)
\end{aligned}
}
$$

---

## 2. Pontryagin Necessary Conditions

### 2.1 Hamiltonian Construction

Introduce the costate vector $\boldsymbol{\lambda} = (\lambda_n, \lambda_\alpha, \lambda_v, \lambda_\beta, \lambda_\omega, \lambda_t)^\top$ and the Pontryagin Hamiltonian

$$
H(\mathbf{x}, \mathbf{u}, \boldsymbol{\lambda}, \boldsymbol{\nu}, \boldsymbol{\eta}; s) = f_0(\mathbf{x}, s) + \boldsymbol{\lambda}^\top \mathbf{f}(\mathbf{x}, \mathbf{u}, s) + \sum_{i,j} \nu^{ij}(s)\, g^{ij}(\mathbf{x}, \mathbf{u}, s) + \eta^+(s)\,(n - w) + \eta^-(s)\,(-n - w)
$$

where $\nu^{ij}(s) \geq 0$ are multipliers for friction circle constraints and $\eta^\pm(s) \geq 0$ are multipliers for track boundaries.

Expanding the core Hamiltonian (without path-constraint terms for notational clarity):

$$
H_0 = \frac{1 - n\kappa}{v\cos(\alpha+\beta)} + \lambda_n\,(1-n\kappa)\tan(\alpha+\beta) + \lambda_\alpha\!\left(\frac{(1-n\kappa)\omega}{v\cos(\alpha+\beta)} - \kappa\right) + \lambda_v\, v' + \lambda_\beta\, \beta' + \lambda_\omega\, \omega' + \lambda_t\, t'
$$

Since $t'$ appears in both the running cost and the state equation for $t$, and $\dot{t} = 1$ is trivial, we have that $\lambda_t$ is constant (see costate equation below). We can absorb the running cost by noting

$$
H = (1 + \lambda_t)\,\frac{1-n\kappa}{v\cos(\alpha+\beta)} + \lambda_n\,n' + \lambda_\alpha\,\alpha' + \lambda_v\,v' + \lambda_\beta\,\beta' + \lambda_\omega\,\omega' + \text{constraint terms}
$$

where we have used $t' = (1-n\kappa)/(v\cos(\alpha+\beta))$ and the fact that $f_0 = t'$.

### 2.2 Costate (Adjoint) Equations

The costate equations are $\boldsymbol{\lambda}' = -\partial H/\partial \mathbf{x}$, expanded as follows.

**Adjoint for lateral displacement $\lambda_n$:**

$$
\lambda_n' = -\frac{\partial H}{\partial n} = \kappa\!\left(\frac{1+\lambda_t}{v\cos(\alpha+\beta)} + \lambda_n\tan(\alpha+\beta) + \frac{\lambda_\alpha\,\omega}{v\cos(\alpha+\beta)}\right) + \frac{\kappa}{v\cos(\alpha+\beta)}\big(\lambda_v\,(\cdots) + \lambda_\beta\,(\cdots) + \lambda_\omega\,(\cdots)\big) - \eta^+ + \eta^-
$$

**Sensitivity interpretation:** $\lambda_n(s)$ is the marginal cost (in lap time) of a unit perturbation in lateral position at station $s$. At track boundaries where $\eta^\pm > 0$, the costate experiences jumps in its derivative — the track edge provides a "reflection" of the sensitivity.

**Adjoint for heading error $\lambda_\alpha$:**

$$
\lambda_\alpha' = -\frac{\partial H}{\partial \alpha}
$$

This involves derivatives of $\sec(\alpha+\beta)$ and $\tan(\alpha+\beta)$ terms. The key structure is that $\lambda_\alpha$ captures the marginal time cost of heading misalignment. At the optimal solution, $\alpha$ is small, so $\lambda_\alpha$ primarily reflects the cost of trajectory curvature mismatch.

**Adjoint for speed $\lambda_v$:**

$$
\lambda_v' = -\frac{\partial H}{\partial v} = \frac{(1+\lambda_t)(1-n\kappa)}{v^2\cos(\alpha+\beta)} + \text{terms from } \alpha', v', \beta', \omega'
$$

**Sensitivity interpretation:** $\lambda_v(s)$ is the shadow price of speed — the marginal time benefit of an infinitesimal speed increase at station $s$. This is always negative (more speed reduces lap time), with $|\lambda_v|$ largest at apex points where speed is most constrained.

**Adjoint for sideslip $\lambda_\beta$:**

$$
\lambda_\beta' = -\frac{\partial H}{\partial \beta}
$$

This captures sensitivity to vehicle attitude relative to velocity vector. Near the optimum, $\beta$ is small for most vehicles, and $\lambda_\beta$ is governed by the coupling between sideslip and lateral force generation.

**Adjoint for yaw rate $\lambda_\omega$:**

$$
\lambda_\omega' = -\frac{\partial H}{\partial \omega} = -\frac{\lambda_\alpha(1-n\kappa)}{v\cos(\alpha+\beta)} - \lambda_\beta\,\frac{(1-n\kappa)}{v\cos(\alpha+\beta)} + \cdots
$$

**Sensitivity interpretation:** $\lambda_\omega$ is the shadow price of rotational dynamics. It reflects how yaw rate perturbations propagate through the heading and sideslip dynamics to affect lap time.

**Adjoint for time $\lambda_t$:**

$$
\lambda_t' = -\frac{\partial H}{\partial t} = 0
$$

Since the dynamics are autonomous in $t$ (time does not appear explicitly in $\mathbf{f}$ or $f_0$ beyond the trivial equation $t' = f_0$), the costate $\lambda_t$ is constant. By the structure of the problem, $\lambda_t$ can be normalized: we set $\lambda_t = 0$ without loss of generality (the Mayer cost is $t(L)$, so $\lambda_t(L) = -1$ from transversality if using Mayer form, but with the Lagrange form as stated, we absorb this into the running cost coefficient).

### 2.3 Optimality Condition (Pontryagin's Minimum Principle)

**Theorem 2.1 (PMP for the Minimum-Lap-Time Problem).** Let $(\mathbf{x}^*, \mathbf{u}^*)$ be an optimal state-control pair. Then there exist a nonzero costate $\boldsymbol{\lambda}(s)$ satisfying the adjoint equations and multipliers $\nu^{ij}(s) \geq 0$, $\eta^\pm(s) \geq 0$ such that for almost every $s \in [0, L]$:

$$
\mathbf{u}^*(s) = \arg\min_{\mathbf{u} \in \mathcal{U},\; g^{ij} \leq 0} H(\mathbf{x}^*(s), \mathbf{u}, \boldsymbol{\lambda}(s), \boldsymbol{\nu}(s), \boldsymbol{\eta}(s); s)
$$

In the interior of the friction circle ($g^{ij} < 0$), this reduces to

$$
\frac{\partial H}{\partial \mathbf{u}} = 0
$$

On the friction circle boundary ($g^{ij} = 0$), the KKT conditions apply:

$$
\frac{\partial H}{\partial \mathbf{u}} + \sum_{i,j} \nu^{ij} \frac{\partial g^{ij}}{\partial \mathbf{u}} = 0
$$

### 2.4 Complementary Slackness

For each tire and each station $s$:

$$
\nu^{ij}(s) \geq 0, \qquad g^{ij}(\mathbf{x}^*(s), \mathbf{u}^*(s), s) \leq 0, \qquad \nu^{ij}(s)\, g^{ij}(\mathbf{x}^*(s), \mathbf{u}^*(s), s) = 0
$$

For the track boundaries:

$$
\eta^+(s) \geq 0, \qquad \eta^+(s)\,(n^*(s) - w(s)) = 0
$$

$$
\eta^-(s) \geq 0, \qquad \eta^-(s)\,(-n^*(s) - w(s)) = 0
$$

### 2.5 Transversality for Periodic Orbits

For the periodic optimal control problem on a closed track, the transversality conditions take a specific form. Since $\mathbf{x}_{\text{periodic}}(0) = \mathbf{x}_{\text{periodic}}(L)$ is imposed (all states except time), the costates for periodic states are themselves periodic:

$$
\lambda_n(0) = \lambda_n(L), \quad \lambda_\alpha(0) = \lambda_\alpha(L), \quad \lambda_v(0) = \lambda_v(L), \quad \lambda_\beta(0) = \lambda_\beta(L), \quad \lambda_\omega(0) = \lambda_\omega(L)
$$

For time, since the endpoint $t(L) = T$ is free (it is the objective), the transversality condition gives

$$
\lambda_t(L) = -\frac{\partial \Phi}{\partial t(L)} = -1
$$

where $\Phi = t(L)$ is the Mayer cost equivalent. Combined with $\lambda_t' = 0$, this gives $\lambda_t(s) = -1$ for all $s$.

**Remark.** With $\lambda_t = -1$, the Hamiltonian running cost term becomes $(1 - 1) \cdot f_0 = 0$ if we use the augmented convention where $H = \lambda_0 f_0 + \boldsymbol{\lambda}^\top \mathbf{f}$ with $\lambda_0 = 1$. In the standard convention, the effective Hamiltonian reduces to $H = \boldsymbol{\lambda}^\top \mathbf{f}$ where $\boldsymbol{\lambda}$ now excludes $\lambda_t$, and the running cost is handled implicitly through the reparametrization.

### 2.6 Hamiltonian Conservation

**Theorem 2.2 (Conservation of the Hamiltonian).** Since the system dynamics in arc-length form do not depend explicitly on $s$ (beyond the track geometry $\kappa(s)$ and $w(s)$ which are given data, not state-dependent), and the integrand $f_0$ also depends on $s$ only through $\kappa(s)$, the Hamiltonian is generally NOT conserved along the optimal trajectory.

However, on track segments where $\kappa(s) = \text{const}$ and $w(s) = \text{const}$ (constant curvature, constant width), the Hamiltonian satisfies

$$
\frac{dH}{ds} = \frac{\partial H}{\partial s} = \frac{\partial f_0}{\partial s}\bigg|_{\text{explicit}} + \boldsymbol{\lambda}^\top \frac{\partial \mathbf{f}}{\partial s}\bigg|_{\text{explicit}} = 0
$$

and $H$ is conserved on such segments.

**Important special case.** For the full lap on an arbitrary track, while $H$ is not conserved pointwise, the periodicity of the state and costate means that $H(0) = H(L)$, providing a global consistency check on numerical solutions.

---

## 3. Optimal Solution Structure

### 3.1 Friction Constraint Activity

We now establish the central structural result: that the optimal solution operates on the friction circle boundary almost everywhere.

**Theorem 3.1 (Friction Saturation on Optimal Trajectories).** Consider the minimum-lap-time OCP formulated in Section 1.6 with the Pacejka tire model. Assume the track contains at least one curve. Then for the aggregate tire utilization

$$
\bar{\rho}(s) = \frac{\sqrt{(\sum F_x^{ij})^2 + (\sum F_y^{ij})^2}}{\sum \mu F_z^{ij}}
$$

the optimal solution satisfies $\bar{\rho}(s) = 1$ for almost all $s \in [0, L]$, except possibly at isolated transition points.

*Proof sketch.* The proof proceeds by contradiction on the measure of the set $\mathcal{S}_{\text{int}} = \{s : \bar{\rho}(s) < 1\}$.

**Step 1.** Suppose $\mathcal{S}_{\text{int}}$ has positive Lebesgue measure. Then there exists an interval $[s_1, s_2] \subset \mathcal{S}_{\text{int}}$ with $s_2 - s_1 > 0$ on which all friction constraints are inactive: $g^{ij} < 0$ for all $i,j$.

**Step 2.** On this interval, the optimality condition reduces to $\partial H / \partial \mathbf{u} = 0$, and the solution is unconstrained. The second-order necessary condition requires

$$
\frac{\partial^2 H}{\partial \mathbf{u}^2} \succeq 0 \quad \text{(positive semidefinite)}
$$

**Step 3.** Consider the effect of increasing the longitudinal force $F_x^{\text{tot}}$ by $\epsilon > 0$ on $[s_1, s_2]$ (adding propulsive force) while remaining within the friction circle. This perturbation:
- Increases $v$ on $[s_1, s_2]$ and downstream,
- Decreases $t' = (1-n\kappa)/(v\cos(\alpha+\beta))$ since $v$ increases,
- Reduces $J$ by $\Delta J \approx -\int_{s_1}^{s_2} \frac{(1-n\kappa)\epsilon}{m v^2 \cos(\alpha+\beta)} ds < 0$.

**Step 4.** If the solution is in the interior of the friction circle, such a perturbation is feasible (we can increase $F_x$ without violating $g^{ij} \leq 0$). This contradicts optimality.

**Step 5.** The only exception is at isolated points where the force direction is transitioning (e.g., from braking to acceleration at an apex), which have measure zero.

Therefore $\mathcal{S}_{\text{int}}$ has measure zero, and the friction constraint is active almost everywhere. $\square$

**Corollary 3.1.** The optimal minimum-lap-time problem is a constrained-arc problem, not a bang-bang or singular-arc problem. The solution rides the friction circle boundary continuously, with the control determining the direction of force application on the circle, not whether to apply force.

### 3.2 Force-Direction Parametrization on the Friction Circle Boundary

Since the friction constraint is active, we can parametrize the tire force vector on the friction circle boundary using a single angular parameter.

**Definition 3.1 (Force Direction Angle).** For each tire, when $\rho^{ij} = 1$, the force vector lies on the circle of radius $\mu F_z^{ij}$:

$$
F_x^{ij} = \mu F_z^{ij} \cos\phi^{ij}, \qquad F_y^{ij} = \mu F_z^{ij} \sin\phi^{ij}
$$

where $\phi^{ij} \in [0, 2\pi)$ is the force direction angle. Here $\phi^{ij} = \pi/2$ corresponds to pure cornering and $\phi^{ij} = 0$ to pure traction.

This reduces the two force components per tire to a single control $\phi^{ij}$, subject to the kinematic consistency constraint that $\phi^{ij}$ must be realizable by some combination of slip angle $\alpha_s^{ij}$ and slip ratio $\sigma^{ij}$.

**The reduced optimal control problem** becomes: find $\{\phi^{ij}(s)\}$ and the racing line $n(s)$ to minimize

$$
J = \int_0^L \frac{1-n\kappa}{v\cos(\alpha+\beta)}\,ds
$$

subject to the dynamics with tire forces constrained to the friction circle boundary and kinematic compatibility.

### 3.3 Switching Function Analysis

Define the switching function for the force direction on tire $ij$:

$$
\Sigma^{ij}(s) = \frac{\partial H}{\partial \phi^{ij}} = \mu F_z^{ij}\!\left(-\lambda_v \frac{(1-n\kappa)\sin\phi^{ij}}{mv\cos(\alpha+\beta)} + \lambda_\omega \frac{(1-n\kappa)\ell_i\cos\phi^{ij}}{I_z v\cos(\alpha+\beta)} + \cdots \right)
$$

The optimality condition $\Sigma^{ij}(s) = 0$ determines the optimal force direction:

$$
\tan\phi^{ij*}(s) = \frac{\text{(yaw moment sensitivity)}}{\text{(longitudinal acceleration sensitivity)}} = \frac{\lambda_\omega \ell_i / I_z}{\lambda_v / m + \cdots}
$$

**Structural observation.** Since the friction constraint is active everywhere, there are no switching surfaces in the traditional sense (bang-bang switches between constrained and unconstrained arcs). The switching function $\Sigma^{ij}$ governs the smooth rotation of the force vector on the friction circle, transitioning from:

- **Braking phase** ($\phi \approx \pi$): entering a corner, converting kinetic energy into deceleration while building lateral force,
- **Apex phase** ($\phi \approx \pm\pi/2$): pure cornering, maximum lateral force,
- **Traction phase** ($\phi \approx 0$): corner exit, converting friction into acceleration.

This is the optimal realization of the classic "friction circle" or "traction circle" concept in vehicle dynamics, now derived rigorously from Pontryagin's principle.

**Theorem 3.2 (No Singular Arcs on the Friction Circle).** On the friction circle boundary, the optimal force direction $\phi^{ij*}(s)$ is uniquely determined by the optimality condition $\partial H/\partial \phi^{ij} = 0$ for almost all $s$, and the solution contains no singular arcs (intervals where $\partial^2 H / \partial (\phi^{ij})^2 = 0$).

*Proof sketch.* The second derivative

$$
\frac{\partial^2 H}{\partial (\phi^{ij})^2} = \mu F_z^{ij}\!\left(-\lambda_v \frac{(1-n\kappa)\cos\phi^{ij}}{mv\cos(\alpha+\beta)} - \lambda_\omega \frac{(1-n\kappa)\ell_i\sin\phi^{ij}}{I_z v\cos(\alpha+\beta)} + \cdots \right)
$$

vanishes only when $\lambda_v \cos\phi + \lambda_\omega (\ell_i m / I_z) \sin\phi = 0$, which combined with $\Sigma^{ij} = 0$ would require $\lambda_v = \lambda_\omega = 0$. By the nontriviality condition of PMP and the structure of the adjoint equations, this can occur only at isolated points. $\square$

---

## 4. Costate-Tire Peak Relationship

### 4.1 Shadow Price of the Friction Constraint

The multiplier $\nu^{ij}(s)$ associated with the friction circle constraint $g^{ij} \leq 0$ has a precise economic interpretation.

**Theorem 4.1 (Shadow Price of Friction).** Let $\nu^{ij}(s)$ be the optimal multiplier for the friction constraint on tire $ij$ at station $s$. Then

$$
\nu^{ij}(s) = -\frac{\partial T^*}{\partial (\mu F_z^{ij})^2}\bigg|_s
$$

where $T^*$ is the optimal lap time. Equivalently, if we parametrize by the friction coefficient $\mu$:

$$
\frac{\partial T^*}{\partial \mu} = -2\mu \sum_{i,j} \int_0^L \nu^{ij}(s) (F_z^{ij}(s))^2\, ds
$$

This quantifies the marginal value of additional grip: each unit of $(\mu F_z)^2$ capacity at station $s$ on tire $ij$ reduces lap time by $\nu^{ij}(s)$ seconds.

### 4.2 Optimality of $\rho = 1$: Exact Result

**Theorem 4.2 (Exact Optimality of $\rho = 1$).** In the minimum-lap-time OCP, the optimal tire utilization ratio satisfies $\rho^{ij}(s) = 1$ (not merely $\rho \approx 1$) at every station $s$ where at least one costate is nonzero and the problem is non-degenerate. This is exact, not an approximation.

*Proof.* We establish this by examining the Hamiltonian structure.

**Step 1.** Consider the Hamiltonian with the friction constraint active on tire $ij$:

$$
H = H_0(\mathbf{x}, \mathbf{u}) + \nu^{ij}\big((F_x^{ij})^2 + (F_y^{ij})^2 - (\mu F_z^{ij})^2\big)
$$

**Step 2.** The KKT stationarity condition with respect to the tire forces gives

$$
\frac{\partial H_0}{\partial F_x^{ij}} + 2\nu^{ij} F_x^{ij} = 0
$$

$$
\frac{\partial H_0}{\partial F_y^{ij}} + 2\nu^{ij} F_y^{ij} = 0
$$

**Step 3.** From these, $\nu^{ij} = -\frac{1}{2F_x^{ij}}\frac{\partial H_0}{\partial F_x^{ij}} = -\frac{1}{2F_y^{ij}}\frac{\partial H_0}{\partial F_y^{ij}}$. The multiplier $\nu^{ij} > 0$ (strict inequality by Theorem 3.1 and the non-degeneracy assumption).

**Step 4.** Since $\nu^{ij} > 0$, complementary slackness requires $g^{ij} = 0$, i.e., $(F_x^{ij})^2 + (F_y^{ij})^2 = (\mu F_z^{ij})^2$, which is exactly $\rho^{ij} = 1$.

**Step 5.** This is not an approximation — it follows directly from the KKT conditions and the structure of the cost functional (faster is always better; there is no penalty for using too much grip, only a physical constraint preventing it).

**Step 6.** The result $\rho = 1$ exactly matches the peak of the Pacejka tire force curve. Operating below peak ($\rho < 1$) leaves friction unused; operating above peak is infeasible. The optimal solution is constrained to lie exactly on the boundary. $\square$

**Remark 4.1.** This theorem establishes that the "edge of grip" in racing is not a heuristic or approximate strategy — it is the mathematically exact optimality condition. The driver who maximizes tire utilization ($\rho = 1$ on all four tires simultaneously) is implementing the necessary conditions of Pontryagin's minimum principle.

### 4.3 Ill-Conditioning at the Tire Peak

The tire peak is not merely the optimal operating point — it is also where the optimal control problem becomes ill-conditioned. This has profound consequences for both numerical solution and driver control.

**Theorem 4.3 (Ill-Conditioning of the Reduced Hessian at $\rho = 1$).** Consider the reduced Hessian of the Hamiltonian restricted to the friction circle boundary, parametrized by force direction $\phi$. As the operating point approaches the peak of the Pacejka curve ($\alpha_s \to \alpha_s^*$), the cornering stiffness $C_\alpha \to 0$ and the reduced Hessian of the vehicle dynamics becomes singular.

*Proof.*

**Step 1. Cornering stiffness at the peak.** The Pacejka formula gives

$$
F_y(\alpha_s) = D\sin\!\big(C\arctan(B\alpha_s - E(B\alpha_s - \arctan(B\alpha_s)))\big)
$$

The cornering stiffness is

$$
C_\alpha(\alpha_s) = \frac{dF_y}{d\alpha_s}
$$

At the peak $\alpha_s = \alpha_s^*$ where $F_y$ is maximized, $C_\alpha(\alpha_s^*) = 0$ by definition.

**Step 2. Linearized dynamics sensitivity.** The linearized lateral dynamics (bicycle model approximation) have the characteristic equation involving

$$
a_{22} = -\frac{C_{\alpha,f} + C_{\alpha,r}}{mv}, \qquad a_{24} = -\frac{\ell_f C_{\alpha,f} - \ell_r C_{\alpha,r}}{mv} - v
$$

As $C_{\alpha,f}, C_{\alpha,r} \to 0$ (both axles at the peak):

$$
a_{22} \to 0, \quad a_{24} \to -v
$$

The eigenvalues of the linearized system approach the imaginary axis (loss of damping) and then cross into the right half-plane when $C_\alpha < 0$ (past peak).

**Step 3. Reduced Hessian.** The second variation of the Lagrangian of the OCP, projected onto the friction circle, involves the matrix

$$
\mathbf{Q}_{\text{red}} = \frac{\partial^2 H}{\partial \phi^2}\bigg|_{\phi = \phi^*} + \text{terms involving } \frac{\partial^2 \mathbf{f}}{\partial \mathbf{u}^2}
$$

The dynamical contribution to $\mathbf{Q}_{\text{red}}$ involves $C_\alpha$ through the sensitivity of tire forces to slip angle perturbations. At the peak, $C_\alpha = 0$ implies

$$
\frac{\partial F_y}{\partial \alpha_s} = 0 \implies \frac{\partial^2 F_y}{\partial \alpha_s^2} < 0 \quad (\text{concavity of the peak})
$$

The first-order response of the tire to steering perturbations vanishes, and only the (destabilizing) second-order response remains. This means:

$$
\text{cond}(\mathbf{Q}_{\text{red}}) \to \infty \quad \text{as} \quad C_\alpha \to 0
$$

The reduced Hessian becomes arbitrarily ill-conditioned. $\square$

**Corollary 4.1 (Numerical Implications).** Direct collocation and shooting methods for the minimum-lap-time OCP exhibit condition numbers that scale as $O(1/C_\alpha)$ near the optimal solution. This explains the well-known numerical difficulty of these problems and the need for continuation methods, mesh refinement, and regularization.

**Corollary 4.2 (Driver Control Implications).** The ill-conditioning of $\mathbf{Q}_{\text{red}}$ at $\rho = 1$ means that the driver's control task has the following properties at the limit:

1. **Vanishing control authority**: First-order steering corrections produce negligible lateral force changes ($C_\alpha \approx 0$).
2. **Sign reversal of response**: Second-order corrections may be destabilizing (past peak, $C_\alpha < 0$, more steering produces less force).
3. **High sensitivity to errors**: Small perturbations in slip angle around $\alpha_s^*$ can transition the tire from the stable to unstable branch.

---

## 5. Chaos Analysis of the Augmented Driver-Vehicle System

We now address the central question: does the driver-vehicle system, with the driver operating at $\rho \approx 1$, constitute a chaotic dynamical system?

### 5.1 Augmented System Formulation

To analyze the closed-loop dynamics, we must model the driver as a dynamical system. Consider the augmented state

$$
\mathbf{z} = (\mathbf{x}, \mathbf{x}_d)^\top
$$

where $\mathbf{x} \in \mathbb{R}^6$ is the vehicle state and $\mathbf{x}_d \in \mathbb{R}^{n_d}$ represents the driver's internal state (perception, prediction, control generation). The closed-loop system is

$$
\dot{\mathbf{z}} = \mathbf{F}(\mathbf{z}; \boldsymbol{\theta})
$$

where $\boldsymbol{\theta}$ parametrizes the driver model (skill level, reaction time, preview distance, etc.).

**Minimal driver model.** For analytical tractability, we adopt a delayed feedback model:

$$
\mathbf{u}(t) = \mathbf{K}\big(\mathbf{x}(t - \tau) - \mathbf{x}_{\text{ref}}(t)\big)
$$

where $\tau > 0$ is the driver's perception-action delay, $\mathbf{K}$ is a gain matrix, and $\mathbf{x}_{\text{ref}}(t)$ is the reference trajectory (ideal racing line). This yields a delay-differential equation (DDE):

$$
\dot{\mathbf{x}}(t) = \mathbf{f}\!\big(\mathbf{x}(t),\; \mathbf{K}(\mathbf{x}(t-\tau) - \mathbf{x}_{\text{ref}}(t))\big)
$$

The infinite-dimensional nature of the DDE (the "state" includes the history $\mathbf{x}|_{[t-\tau, t]}$) is essential for the possibility of complex dynamics.

### 5.2 Bifurcation Analysis at the Tire Peak

We analyze the equilibria and bifurcations of the closed-loop system as the tire utilization $\rho$ varies through unity.

#### 5.2.1 Equilibrium Structure

For steady-state cornering at constant curvature $\kappa$, the equilibrium condition is

$$
\mathbf{f}(\mathbf{x}_{\text{eq}}, \mathbf{u}_{\text{eq}}) = 0
$$

which for the lateral dynamics reduces to the force-moment balance:

$$
F_y(\alpha_s) = \frac{m v^2 \kappa}{1 - n\kappa}
$$

This equation has the geometric interpretation of intersecting the Pacejka curve $F_y(\alpha_s)$ with the horizontal line at the required centripetal force level. Three cases arise:

1. **Centripetal force $< F_{y,\text{max}}$**: Two intersection points — one on the ascending branch ($\alpha_s < \alpha_s^*$, stable) and one on the descending branch ($\alpha_s > \alpha_s^*$, unstable).
2. **Centripetal force $= F_{y,\text{max}}$**: Tangent intersection at the peak — saddle-node bifurcation point.
3. **Centripetal force $> F_{y,\text{max}}$**: No intersection — no equilibrium exists, vehicle slides.

**Theorem 5.1 (Saddle-Node Bifurcation at $\rho = 1$).** The steady-state cornering problem undergoes a saddle-node bifurcation at $\rho = 1$. Define the bifurcation parameter $\mu_{\text{bif}} = mv^2\kappa / F_{y,\text{max}}$. Then:

(i) For $\mu_{\text{bif}} < 1$: two equilibria exist, one stable node and one saddle point.

(ii) For $\mu_{\text{bif}} = 1$: the equilibria coalesce at $\alpha_s = \alpha_s^*$ (the tire peak).

(iii) For $\mu_{\text{bif}} > 1$: no equilibrium exists; the system undergoes divergent motion (spin/slide).

*Proof.* Consider the reduced one-dimensional dynamics for the slip angle, linearized about each equilibrium:

$$
\dot{\alpha}_s = h(\alpha_s) \equiv \frac{1}{I_z}\big(\ell_f F_y(\alpha_s) - \ell_r F_{y,r} - I_z \kappa v\big) + \cdots
$$

The derivative $h'(\alpha_s^{\text{eq}}) \propto C_\alpha(\alpha_s^{\text{eq}})$. On the ascending branch, $C_\alpha > 0$ gives $h' < 0$ (stable). On the descending branch, $C_\alpha < 0$ gives $h' > 0$ (unstable). At the peak, $h' = 0$ and $h''(\alpha_s^*) \neq 0$ (since $d^2 F_y / d\alpha_s^2 < 0$). By the theory of saddle-node bifurcation (Sotomayor's theorem), the bifurcation at $\mu_{\text{bif}} = 1$ is a generic saddle-node. $\square$

#### 5.2.2 Hopf Bifurcation with Driver Delay

**Theorem 5.2 (Delay-Induced Hopf Bifurcation).** Consider the linearized closed-loop driver-vehicle system at the stable equilibrium ($\rho < 1$). The characteristic equation of the linearized DDE is

$$
\det\!\big(s\mathbf{I} - \mathbf{A} - \mathbf{B}\mathbf{K} e^{-s\tau}\big) = 0
$$

where $\mathbf{A} = \partial \mathbf{f}/\partial \mathbf{x}$ and $\mathbf{B} = \partial \mathbf{f}/\partial \mathbf{u}$ are the Jacobians of the vehicle dynamics. As $\rho \to 1$ (equivalently, as $C_\alpha \to 0$), the system undergoes a Hopf bifurcation at a critical delay $\tau_{\text{cr}}(\rho)$ satisfying

$$
\tau_{\text{cr}}(\rho) \to 0^+ \quad \text{as} \quad \rho \to 1^-
$$

That is, the critical delay for oscillatory instability shrinks to zero at the tire peak.

*Proof sketch.*

**Step 1.** For the simplified yaw dynamics, the characteristic equation takes the form

$$
s^2 + 2\zeta_0 \omega_n s + \omega_n^2 + k e^{-s\tau} = 0
$$

where $\omega_n^2 \propto C_\alpha$ (natural frequency of yaw oscillation) and $\zeta_0 \propto C_\alpha$ (damping ratio). Both vanish as $C_\alpha \to 0$.

**Step 2.** Substituting $s = i\omega$ for the Hopf bifurcation condition:

$$
-\omega^2 + 2i\zeta_0 \omega_n \omega + \omega_n^2 + k(\cos\omega\tau - i\sin\omega\tau) = 0
$$

Separating real and imaginary parts and solving for $\tau$:

$$
\tau_{\text{cr}} = \frac{1}{\omega_H}\arctan\!\left(\frac{\omega_H^2 - \omega_n^2}{2\zeta_0\omega_n\omega_H}\right) + \frac{n\pi}{\omega_H}
$$

where $\omega_H$ is the Hopf frequency.

**Step 3.** As $C_\alpha \to 0$: $\omega_n \to 0$, $\zeta_0 \to 0$, and the arctan term approaches $\pi/2$. For the fundamental mode ($n = 0$), $\tau_{\text{cr}} \to \pi/(2\omega_H)$. But $\omega_H$ remains bounded (determined by the delay coupling and gain $k$), so $\tau_{\text{cr}}$ approaches a value proportional to $1/\omega_H$. More precisely, as $\omega_n \to 0$, the open-loop system loses its stabilizing stiffness, and arbitrarily small delays destabilize the feedback loop. $\square$

**Physical interpretation.** As the driver approaches the tire peak, the vehicle's natural yaw stability vanishes ($C_\alpha \to 0$). Any nonzero human reaction time $\tau > 0$, no matter how small, will eventually exceed $\tau_{\text{cr}}(\rho)$ as $\rho \to 1$. The driver-vehicle system enters a limit cycle (oscillation about the ideal trajectory). This is the "sawing at the wheel" phenomenon observed in real racing when drivers exceed the tire's linear range.

### 5.3 Lyapunov Exponent Structure Across Regimes

We characterize the dynamics by computing the maximal Lyapunov exponent $\lambda_{\max}$ of the augmented driver-vehicle system across the three regimes.

**Definition 5.1 (Maximal Lyapunov Exponent).** For the flow $\Phi_t$ of the augmented system, the maximal Lyapunov exponent at a point $\mathbf{z}_0$ is

$$
\lambda_{\max}(\mathbf{z}_0) = \lim_{t \to \infty} \frac{1}{t} \ln \|\mathbf{D}\Phi_t(\mathbf{z}_0)\|
$$

where $\mathbf{D}\Phi_t$ is the linearized flow (fundamental matrix solution).

**Theorem 5.3 (Lyapunov Exponent Regime Classification).** The maximal Lyapunov exponent of the closed-loop driver-vehicle DDE satisfies the following across regimes:

| Regime | Tire utilization | Cornering stiffness | $\lambda_{\max}$ | Dynamics |
|--------|-----------------|---------------------|-------------------|----------|
| Sub-limit | $\rho \ll 1$ | $C_\alpha \gg 0$ | $\lambda_{\max} < 0$ (strongly) | Exponentially stable fixed point |
| Near-limit | $\rho \lesssim 1$ | $C_\alpha \gtrsim 0$ | $\lambda_{\max} \lesssim 0$ | Weakly stable or limit cycle (after Hopf) |
| At-limit | $\rho = 1$ | $C_\alpha = 0$ | $\lambda_{\max} = 0$ | Bifurcation point; marginal stability |
| Past-limit | $\rho > 1$ | $C_\alpha < 0$ | $\lambda_{\max} > 0$ | Unstable; exponential divergence |

*Proof sketch for each regime.*

**Sub-limit ($\rho \ll 1$).** The linearized vehicle dynamics have eigenvalues with negative real parts (standard vehicle stability theory: yaw damping $\propto C_\alpha/v > 0$). The driver's delayed feedback, for moderate gains and delays, does not destabilize the system when there is strong natural stability. By Lyapunov-Krasovskii theory for DDEs, $\lambda_{\max} < 0$.

**Near-limit ($\rho \lesssim 1$).** As $C_\alpha \to 0^+$, the vehicle's natural damping vanishes. The delay-induced Hopf bifurcation (Theorem 5.2) creates a stable limit cycle. On the limit cycle, $\lambda_{\max} = 0$ (one zero exponent tangent to the orbit) and the remaining exponents are negative. If the Hopf bifurcation is supercritical, the transition is smooth; if subcritical, hysteresis occurs.

**At-limit ($\rho = 1$).** This is the saddle-node point. The linearization has a zero eigenvalue ($C_\alpha = 0$). $\lambda_{\max} = 0$ with algebraic (not exponential) growth of perturbations along the saddle-node center manifold.

**Past-limit ($\rho > 1$).** The cornering stiffness is negative. Steering corrections produce force in the wrong direction. The linearized dynamics have a positive real eigenvalue: $\lambda_{\max} > 0$. The divergence rate is $|\lambda_{\max}| \propto |C_\alpha|$. $\square$

### 5.4 Conditions for Delay-Induced Chaos

We now address the precise conditions under which the driver-vehicle system can exhibit genuine chaos (positive maximal Lyapunov exponent on a bounded attractor).

**Theorem 5.4 (Conditions for Chaos in the Driver-Vehicle DDE).** Consider the $n$-dimensional driver-vehicle DDE

$$
\dot{\mathbf{x}}(t) = \mathbf{f}\!\big(\mathbf{x}(t), \mathbf{K}(\mathbf{x}(t-\tau) - \mathbf{x}_{\text{ref}}(t))\big)
$$

with the Pacejka tire model. Chaos (a positive Lyapunov exponent on a compact invariant set) can occur only if ALL of the following conditions hold simultaneously:

**(C1) Sufficient dimensionality.** The effective phase-space dimension must be at least 3. For the DDE, this is automatically satisfied since the state space is infinite-dimensional (the history segment $\mathbf{x}|_{[t-\tau, t]}$).

**(C2) Nonlinearity.** The system must be nonlinear. This is satisfied by the Pacejka model, which is strongly nonlinear near the peak.

**(C3) Bounded trajectories.** The divergent trajectories past the tire peak must be re-injected into the stable region. This requires a mechanism such as:
- The driver recognizing the slide and reducing speed/steering (bounded rationality),
- Track boundaries physically constraining the motion,
- Counter-steering reflexes.

**(C4) Parameter regime.** The delay $\tau$, gain $\|\mathbf{K}\|$, and operating point $\rho$ must lie in a specific region of parameter space where the interaction of the delay and the nonlinear tire curve produces a strange attractor.

**Theorem 5.5 (Chaos Requires Persistent Excursions Past Peak).** For the driver-vehicle system to exhibit true deterministic chaos, the trajectory must repeatedly visit the regime $\rho > 1$ (past-peak tire operation) and return. Chaos cannot occur if the driver maintains $\rho \leq 1$ at all times.

*Proof.* If $\rho(t) \leq 1$ for all $t$, then $C_\alpha(\alpha_s(t)) \geq 0$ for all $t$, and the tire force-slip relationship is monotonically non-decreasing. The vehicle dynamics, restricted to this regime, can be shown to satisfy a sector condition: $F_y(\alpha_s) \cdot \alpha_s \geq 0$ and $|F_y| \leq \mu F_z$. Under these conditions, the system admits a Lyapunov-Krasovskii functional

$$
V(\mathbf{x}_t) = \frac{1}{2}\mathbf{x}^\top \mathbf{P} \mathbf{x} + \int_{-\tau}^0 \int_t^{t+\theta} \mathbf{x}^\top(s) \mathbf{S}\, \mathbf{x}(s)\, ds\, d\theta
$$

where $\mathbf{P} \succ 0$ and $\mathbf{S} \succ 0$ can be chosen (for appropriate gain $\mathbf{K}$ and delay $\tau$) such that $\dot{V} \leq 0$ along trajectories. The existence of such a functional precludes positive Lyapunov exponents.

The key is that the monotonicity of $F_y(\alpha_s)$ on $[0, \alpha_s^*]$ ensures that the tire acts as a passive element (energy-dissipating), and passive systems with delayed feedback can be destabilized (Hopf) but cannot generate strange attractors — the post-Hopf dynamics are limit cycles, not chaos.

Chaos requires the non-monotone behavior of $F_y(\alpha_s)$ past the peak, which acts as a "negative resistance" element, analogous to the van der Pol oscillator or Chua's circuit. The repeated stretching (divergence past peak) and folding (re-injection by driver correction) of phase-space volumes is the mechanism for strange attractor formation. $\square$

**Corollary 5.1.** For an optimal driver implementing PMP ($\rho = 1$ exactly), the system is NOT chaotic. Chaos is a property of imperfect human control that intermittently exceeds the tire peak.

### 5.5 Bifurcation Diagram Summary

The complete bifurcation picture, parametrized by mean tire utilization $\bar{\rho}$ and normalized driver delay $\bar{\tau} = \tau / \tau_{\text{cr}}$, is:

1. **$\bar{\rho} < \rho_{\text{Hopf}}(\bar{\tau})$**: Stable equilibrium (asymptotically stable tracking of the racing line).

2. **$\bar{\rho} = \rho_{\text{Hopf}}(\bar{\tau})$**: Hopf bifurcation — onset of oscillatory instability. The critical utilization $\rho_{\text{Hopf}}$ decreases as $\bar{\tau}$ increases (longer delay makes the Hopf occur earlier).

3. **$\rho_{\text{Hopf}} < \bar{\rho} < 1$**: Stable limit cycle — the driver oscillates about the ideal trajectory with bounded amplitude. Period and amplitude increase as $\bar{\rho} \to 1$.

4. **$\bar{\rho} \approx 1$**: Period-doubling or torus bifurcation (depending on driver model structure). Possible route to chaos via Ruelle-Takens-Newhouse scenario if the torus breaks down.

5. **$\bar{\rho}$ intermittently $> 1$**: Intermittent chaos — trajectories alternate between nearly laminar phases (near the stable branch) and turbulent bursts (excursions past the peak). Positive but small $\lambda_{\max}$.

6. **$\bar{\rho} \gg 1$**: Spin-out; no bounded attractor. This is not chaos but simple instability.

---

## 6. Main Conclusion: Bifurcation Boundary Dynamics with Intermittent Instability

### 6.1 Synthesis

**Theorem 6.1 (Main Result: Characterization of the Driver-Vehicle System at the Tire Peak).** The system of a driver learning to operate a race car at the edge of grip ($\rho \approx 1$) is NOT generically a chaotic dynamical system. Instead, it exhibits **bifurcation boundary dynamics with intermittent instability**. Specifically:

(i) **The optimal operating point $\rho = 1$ is a saddle-node bifurcation boundary** of the vehicle dynamics (Theorem 5.1). This is a codimension-1 bifurcation in the parameter space, not a chaotic attractor.

(ii) **The closed-loop driver-vehicle system undergoes a Hopf bifurcation** before reaching $\rho = 1$, due to the driver's nonzero reaction time (Theorem 5.2). The critical tire utilization for this Hopf bifurcation satisfies $\rho_{\text{Hopf}} < 1$ and $\rho_{\text{Hopf}} \to 1^-$ as $\tau \to 0^+$.

(iii) **True chaos (positive Lyapunov exponent on a compact attractor) requires repeated excursions past the tire peak** ($\rho > 1$) with re-injection (Theorem 5.5). This occurs only for specific combinations of driver delay, gain, and operating point — it is not a generic feature of the system.

(iv) **The optimal control solution ($\rho = 1$ exactly) is on the bifurcation boundary but is not chaotic** (Corollary 5.1). It is marginally stable with $\lambda_{\max} = 0$.

(v) **The observed "difficulty" of driving at the limit** is explained not by chaos but by:
- The vanishing of cornering stiffness ($C_\alpha \to 0$), which eliminates the driver's linear control authority,
- The ill-conditioning of the optimal control problem (Theorem 4.3), which makes the optimal trajectory extremely sensitive to perturbations,
- The proximity to the saddle-node, which means any perturbation past peak causes rapid divergence,
- The shrinking of the Hopf stability boundary ($\tau_{\text{cr}} \to 0$), which means even expert drivers with minimal delay will experience oscillatory dynamics.

### 6.2 Distinction from Generic Chaos

The system at $\rho \approx 1$ shares some phenomenological features with chaos but is fundamentally different:

| Feature | Generic Chaos | Driver at $\rho \approx 1$ |
|---------|--------------|---------------------------|
| Sensitive dependence on initial conditions | Yes, everywhere on attractor | Yes, but only near bifurcation boundary |
| Positive Lyapunov exponent | $\lambda_{\max} > 0$ (robust) | $\lambda_{\max} \approx 0$ (marginal); positive only with intermittent excursions past peak |
| Strange attractor | Yes, fractal structure | No; limit cycle or saddle-node remnant |
| Structural stability | Robust (persists under perturbation) | Non-robust (codimension-1 bifurcation) |
| Prediction horizon | Finite, determined by $\lambda_{\max}$ | Infinite on stable branch; finite only during transient excursions past peak |
| Ergodicity | Typically ergodic on attractor | Not ergodic; system spends most time near stable branch |

### 6.3 Precise Mathematical Classification

**Definition 6.1 (Bifurcation Boundary Dynamics).** A dynamical system exhibits bifurcation boundary dynamics when:

1. The operating point is tuned to (or near) a bifurcation of the uncontrolled plant,
2. The closed-loop system's stability margin depends critically on a vanishing plant parameter,
3. The system alternates between qualitatively different dynamical regimes due to noise, perturbations, or parameter drift near the bifurcation.

The driver-vehicle system at $\rho \approx 1$ satisfies all three criteria:
1. $\rho = 1$ is the saddle-node bifurcation of the tire force curve,
2. Stability depends on $C_\alpha \to 0$,
3. The driver's stochastic control errors push $\rho$ intermittently above and below 1.

**Theorem 6.2 (Intermittency Classification).** The dynamics near $\rho = 1$ exhibit Type-I intermittency (Pomeau-Manneville classification): long laminar phases where the system tracks the stable branch ($\rho < 1$) are interrupted by turbulent bursts when the system is ejected past the saddle-node ($\rho > 1$). The scaling of the mean laminar phase duration is

$$
\langle T_{\text{laminar}} \rangle \sim |\rho - 1|^{-1/2}
$$

for $\rho$ slightly above 1, characteristic of saddle-node intermittency.

*Proof sketch.* Near the saddle-node at $\rho = 1$, the reduced one-dimensional dynamics on the center manifold take the normal form

$$
\dot{x} = \epsilon + x^2
$$

where $\epsilon = \rho - 1$ and $x$ is a coordinate on the center manifold. For $\epsilon > 0$ (past peak), the time to traverse the bottleneck region $|x| \lesssim \sqrt{\epsilon}$ is $T_{\text{transit}} \sim \pi / \sqrt{\epsilon}$, giving the $|\epsilon|^{-1/2}$ scaling. This is precisely the Type-I intermittency mechanism of Pomeau and Manneville (1980). $\square$

---

## 7. Summary Table of Regimes

| Regime | $\rho$ range | $C_\alpha$ | Vehicle stability | Closed-loop (with driver delay $\tau$) | $\lambda_{\max}$ | Classification |
|--------|-------------|------------|-------------------|---------------------------------------|-------------------|----------------|
| **Conservative** | $\rho \in [0, 0.7)$ | $C_\alpha \gg 0$ (linear range) | Strongly stable; large stability margins | Stable equilibrium; large $\tau_{\text{cr}}$ tolerance | $\ll 0$ | Exponentially stable tracking |
| **Moderate** | $\rho \in [0.7, 0.9)$ | $C_\alpha > 0$ (nonlinear but positive) | Stable; reduced margins | Stable for typical human $\tau \sim 0.1$--$0.3$s | $< 0$ | Stable nonlinear tracking |
| **Near-limit** | $\rho \in [0.9, 0.98)$ | $C_\alpha \gtrsim 0$ (small positive) | Weakly stable; small margins | Hopf bifurcation likely for $\tau > \tau_{\text{cr}}$; limit cycle oscillations | $\lesssim 0$ or $= 0$ (limit cycle) | Oscillatory tracking; periodic corrections |
| **At-limit** | $\rho \in [0.98, 1.0]$ | $C_\alpha \approx 0$ | Marginal; saddle-node | $\tau_{\text{cr}} \approx 0$; any human delay causes oscillation | $\approx 0$ | Bifurcation boundary; marginal stability |
| **Past-limit** | $\rho > 1$ | $C_\alpha < 0$ (negative) | Unstable; no equilibrium | Divergent without recovery action | $> 0$ (transient) | Unstable; intermittent bursts |
| **Intermittent** | $\rho$ fluctuates $\approx 1$ | Alternates $\pm$ | Alternates stable/unstable | Type-I intermittency; laminar/burst pattern | $\approx 0^+$ (time-averaged) | Bifurcation boundary dynamics; NOT generic chaos |
| **Chaotic** (rare) | $\rho$ oscillates widely through 1 | Strongly alternating | N/A (nonequilibrium) | Strange attractor possible for specific $(\tau, K)$ | $> 0$ (robust) | True chaos; requires specific parameter tuning |

### Research Implications

1. **For optimal control computation:** The ill-conditioning at $\rho = 1$ (Theorem 4.3) suggests that adaptive mesh methods should concentrate discretization points near corner apexes where the friction constraint is active and $C_\alpha \approx 0$. Homotopy methods that gradually increase $\rho$ from a conservative initial guess are natural.

2. **For driver modeling:** Human drivers do not (and cannot) implement PMP exactly. The delay-induced Hopf bifurcation (Theorem 5.2) implies that driver models should predict oscillatory behavior near the limit, not steady tracking. The Type-I intermittency (Theorem 6.2) provides a quantitative prediction for the statistics of "saves" and "spins" that can be validated against telemetry data.

3. **For vehicle design:** Since $\tau_{\text{cr}} \to 0$ as $\rho \to 1$, vehicle stability systems (ESC) should be designed with awareness that the plant is approaching a bifurcation boundary. Linear stability margins are not meaningful; nonlinear analysis (center manifold, normal form) is required.

4. **For driver training:** The transition from $\rho \approx 0.9$ to $\rho \approx 1$ is not merely "going faster" — it is a qualitative change in the dynamical regime. The driver must learn to operate a system with vanishing linear controllability, relying on nonlinear tire characteristics and feedforward prediction rather than feedback correction. This explains why the learning curve near the limit is discontinuous (qualitative skill transitions, not smooth improvement).

5. **For chaos vs. difficulty:** The system is NOT chaotic in the generic mathematical sense. What makes it DIFFICULT is the bifurcation boundary structure: the optimal operating point coincides with a saddle-node bifurcation, the control Hessian is ill-conditioned, linear control authority vanishes, and any human delay induces oscillatory instability. These features create extreme sensitivity and apparent unpredictability without requiring a positive Lyapunov exponent on a strange attractor.

---

## References

- Pacejka, H. B. *Tire and Vehicle Dynamics*, 3rd ed. Butterworth-Heinemann, 2012.
- Pontryagin, L. S., Boltyanskii, V. G., Gamkrelidze, R. V., and Mishchenko, E. F. *The Mathematical Theory of Optimal Processes*. Wiley, 1962.
- Limebeer, D. J. N. and Mattsson, S. E. "Optimal control of a racing car on a three-dimensional track." *Vehicle System Dynamics*, 2015.
- Lot, R. and Dal Bianco, N. "Lap time optimisation of a racing go-kart." *Vehicle System Dynamics*, 2016.
- Strogatz, S. H. *Nonlinear Dynamics and Chaos*, 2nd ed. Westview Press, 2015.
- Pomeau, Y. and Manneville, P. "Intermittent transition to turbulence in dissipative dynamical systems." *Communications in Mathematical Physics*, 74(2):189–197, 1980.
- Hale, J. K. and Verduyn Lunel, S. M. *Introduction to Functional Differential Equations*. Springer, 1993.
- Kuznetsov, Y. A. *Elements of Applied Bifurcation Theory*, 3rd ed. Springer, 2004.
- Casanova, D. "On minimum time vehicle manoeuvring: The theoretical optimal lap." PhD thesis, Cranfield University, 2000.
- Kelly, D. P. "Lap time simulation with transient vehicle and tyre dynamics." PhD thesis, Cranfield University, 2008.
