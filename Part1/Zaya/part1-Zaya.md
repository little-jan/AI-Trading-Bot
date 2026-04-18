# Particle Swarm Optimisation: A Literature Review
**Zaya — CITS4404 Part 1**

---

**Problem addressed.** By the mid-1990s, Genetic Algorithms (GAs) dominated population-based optimisation but required carefully designed, domain-specific crossover and mutation operators. Kennedy and Eberhart (1995) set out to build a competitive optimiser that instead modelled *social learning* — how individuals in a group share knowledge — eliminating operator design entirely while retaining the population-based exploration that makes GAs robust.

**Why previous approaches were insufficient.** GAs impose heavy design burden: crossover and mutation operators must be tailored to the solution representation, and their performance is sensitive to these choices. Single-point search methods (gradient descent, hill climbing) fail on non-differentiable or multimodal landscapes. No existing method combined gradient-free search with the simplicity of a small, fixed parameter set applicable across continuous domains.

**The new idea.** PSO maintains a swarm of *N* particles, each a candidate solution with a position *x* and velocity *v*. At every iteration both are updated by:

&nbsp;&nbsp;&nbsp;&nbsp;*v*(t+1) = ω · *v*(t) + c₁r₁(pbest − *x*(t)) + c₂r₂(gbest − *x*(t))

&nbsp;&nbsp;&nbsp;&nbsp;*x*(t+1) = *x*(t) + *v*(t+1)

where `pbest` is the particle's personal best position, `gbest` is the swarm's global best, r₁, r₂ ∈ [0,1] are random scalars, ω is the inertia weight, and c₁, c₂ are acceleration coefficients. No gradient is required. Subsequent key extensions include Shi and Eberhart's (1998) linearly decreasing inertia weight (ω from ~0.9 to ~0.4), which balances exploration with exploitation, and Clerc and Kennedy's (2002) constriction factor that provides convergence guarantees. Kennedy and Mendes (2002) showed that *local-best* topologies (particles share only with neighbours) preserve diversity at the cost of speed compared to the default *global-best* topology.

**Demonstration and validation.** The original paper tested PSO on several continuous benchmark functions (e.g. De Jong's suite) and a neural network training task, comparing against a GA baseline. Results were promising but limited: a single run per configuration, no statistical significance testing, and a small benchmark set by today's standards. Subsequent CEC benchmark studies (e.g. Price et al., 2019) have confirmed PSO's competitiveness across higher-dimensional, multimodal problems, validating the core claims made in 1995.

**Assessment.** The authors' positive conclusions are broadly justified — PSO is genuinely simple to implement and performs well on continuous, gradient-free problems. However, the original validation would not meet current empirical standards. The known weakness is premature convergence under the global topology, where the swarm collapses to a local optimum. For the Part 2 trading bot, PSO is a strong candidate: the fitness function (back-tested return) is non-differentiable, noisy, and multimodal across a 14–21 dimensional search space. A local-best topology or linearly decaying inertia weight variant is preferred to mitigate premature convergence.

---

## References

[1] J. Kennedy and R. Eberhart, "Particle Swarm Optimization," *Proc. IEEE ICNN*, vol. 4, pp. 1942–1948, 1995.

[2] Y. Shi and R. C. Eberhart, "A modified particle swarm optimizer," *Proc. IEEE CEC*, pp. 69–73, 1998.

[3] M. Clerc and J. Kennedy, "The particle swarm — explosion, stability, and convergence in a multidimensional complex space," *IEEE Trans. Evol. Comput.*, vol. 6, pp. 58–73, 2002.

[4] J. Kennedy and R. Mendes, "Population structure and particle swarm performance," *Proc. IEEE CEC*, pp. 1671–1676, 2002.
