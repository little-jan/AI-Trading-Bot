# Particle Swarm Optimisation (PSO)
**Synopsis by Zaya**  
CITS4404 – Part 1

---

## Reference

Kennedy, J. and Eberhart, R. (1995) "Particle Swarm Optimization,"
*Proceedings of the IEEE International Conference on Neural Networks*,
Perth, Australia, vol. 4, pp. 1942–1948. IEEE.
doi: 10.1109/ICNN.1995.488968

---

## 1. What problem with existing algorithms is this paper attempting to solve?

<!-- READING GUIDE: Find this in the introduction (pages 1–2 of the paper).
     Look for what the authors say is missing or flawed in prior work.
     Key phrase to find: how does PSO differ from GA? -->

*(Write 2–3 sentences here after reading the introduction.)*

By 1995, Genetic Algorithms (GAs) were the dominant population-based optimiser for
continuous functions. However, GAs rely on biologically motivated operators —
crossover and mutation — that are complex to implement and require careful parameter
tuning. Kennedy and Eberhart sought a simpler mechanism grounded in **social
behaviour** rather than genetics: the emergent intelligence of bird flocking and fish
schooling, where individuals adjust their trajectory based on their own experience
and the knowledge of their neighbours.

---

## 2. Why, or in what respect, have previous attempts failed?

<!-- READING GUIDE: Look for what specific property or behaviour is lacking.
     For PSO the argument is about simplicity and social learning. -->

*(Write 2–3 sentences here.)*

GAs require domain-specific choices — representation encoding, crossover operators,
selection pressure — that make them difficult to apply out-of-the-box to continuous
real-valued search spaces. Evolution Strategies (Rechenberg 1973; Schwefel 1995),
while better suited to continuous problems, still rely on self-adaptation of mutation
step-sizes, adding complexity. The authors argue that a direct model of collective
social learning — where agents share information about the best positions found —
can achieve competitive optimisation with far fewer moving parts.

---

## 3. What is the new idea presented in this paper?

<!-- READING GUIDE: This is the algorithm description section.
     Focus on the velocity update equation — that is the core novelty.
     Write pseudocode in your own words below. -->

PSO maintains a **swarm** of particles, each representing a candidate solution
(a position vector in the search space). At each iteration, every particle updates
its velocity and position according to:

```
v(t+1) = ω · v(t)
        + c₁ · r₁ · (pbest - x(t))    ← cognitive: pull toward personal best
        + c₂ · r₂ · (gbest - x(t))    ← social: pull toward global best

x(t+1) = x(t) + v(t+1)
```

Where:
- `ω`  = inertia weight (controls exploration vs exploitation trade-off)
- `c₁, c₂` = acceleration coefficients (typically both = 2.0)
- `r₁, r₂` = random values in [0, 1] sampled each iteration
- `pbest` = best position this particle has ever found
- `gbest` = best position any particle in the swarm has ever found

The key insight is that **no crossover or mutation operator is needed**. The social
sharing of `gbest` across the entire swarm drives convergence, while the personal
memory `pbest` preserves individual exploration history.

**Pseudocode:**

```
Initialise N particles with random positions x and velocities v
Evaluate fitness of each particle; set pbest = x, gbest = best of all pbests

For each iteration t = 1, 2, ..., T_max:
    For each particle i:
        Update velocity: v_i = ω·v_i + c₁·r₁·(pbest_i - x_i) + c₂·r₂·(gbest - x_i)
        Clip velocity to [v_min, v_max]
        Update position: x_i = x_i + v_i
        Evaluate fitness f(x_i)
        If f(x_i) better than f(pbest_i): pbest_i = x_i
        If f(x_i) better than f(gbest):   gbest = x_i

Return gbest as the best solution found
```

---

## 4. How is the new approach demonstrated?

<!-- READING GUIDE: Read the experiments / results section.
     What benchmark functions were used? What was PSO compared against? -->

*(Write 2–3 sentences here after reading the experiments section.)*

The authors demonstrated PSO on standard nonlinear benchmark functions commonly
used to evaluate optimisers, including the De Jong test suite. PSO was compared
directly against a GA with equivalent population size and number of evaluations.
The implementation was tested in both a **global best** topology (all particles
share one `gbest`) and a **local best** topology (particles only share with
their nearest neighbours in the swarm), showing that local topology provides
better diversity at the cost of convergence speed.

---

## 5. What are the results or outcomes and how are they validated?

<!-- READING GUIDE: Look for tables or figures comparing PSO vs GA.
     Note: does PSO always win, or only on some functions? -->

*(Write 3–4 sentences here.)*

PSO matched or exceeded GA performance on the benchmark functions tested, while
requiring significantly fewer lines of code and fewer algorithm-specific parameters.
The global-best variant converged faster but was prone to premature convergence on
multimodal functions. The local-best variant was more robust but slower. The paper
did not provide extensive statistical validation (e.g., no repeated trials with
confidence intervals), which limits the strength of its empirical claims — a
reflection of the standards of the field at the time.

**Relevance to the trading bot:** The trading bot fitness function is almost certainly
multimodal — multiple combinations of window sizes and weights may produce similar
back-test returns, with no gradient information available. PSO's gradient-free
nature makes it directly applicable, but the premature convergence risk on multimodal
landscapes is a concern worth investigating in Part 2.

---

## 6. Assessment of the conclusions

<!-- READING GUIDE: Are the claims justified by the evidence?
     Consider: sample size of experiments, comparison baselines, overfitting risk. -->

*(Write 3–4 sentences here — including your own critical view.)*

The authors claim PSO is a competitive alternative to GA with superior simplicity.
This claim is broadly justified for the functions tested, though the benchmark suite
is limited compared to modern standards (e.g., the CEC 2019 suite referenced in
Price et al. which the unit spec cites). A significant limitation not discussed in
the original paper is **velocity explosion** — without careful bounding, particle
velocities can grow without limit, destabilising the search. This was later addressed
by Shi and Eberhart (1998) via the inertia weight `ω`, and by Clerc and Kennedy
(2002) via a constriction factor — both of which should be incorporated in any
practical PSO implementation for Part 2.

---

## Key parameters for Part 2 implementation

| Parameter | Typical value | Notes |
|---|---|---|
| Swarm size N | 20–50 | Larger for higher dimensions |
| Inertia weight ω | 0.4 – 0.9 (linearly decreasing) | Start high (explore), reduce over time |
| Cognitive coeff. c₁ | 2.0 | Pull toward personal best |
| Social coeff. c₂ | 2.0 | Pull toward global best |
| Max velocity | 20% of search range | Prevent velocity explosion |
| Max iterations | 100–500 | Depends on evaluation cost |

---

## References

Kennedy, J. and Eberhart, R. (1995) "Particle Swarm Optimization," *Proc. IEEE ICNN*, pp. 1942–1948.

Shi, Y. and Eberhart, R.C. (1998) "A modified particle swarm optimizer," *Proc. IEEE CEC*, pp. 69–73.

Clerc, M. and Kennedy, J. (2002) "The particle swarm — explosion, stability, and convergence in a multidimensional complex space," *IEEE Trans. Evolutionary Computation*, vol. 6, pp. 58–73.
