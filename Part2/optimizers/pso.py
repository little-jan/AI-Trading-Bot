"""
Particle Swarm Optimisation (PSO)  (Owner: Qi Ming)
====================================================
Implement canonical PSO — Kennedy & Eberhart (1995).

Each particle has a position (candidate solution in parameter space)
and a velocity. At each iteration every particle is attracted toward
its own personal best and the global best found by the swarm.

Velocity update (each iteration):
    v = w*v + c1*r1*(pbest - x) + c2*r2*(gbest - x)
    x = clip(x + v, lb, ub)

where:
    w   inertia weight       (controls momentum)
    c1  cognitive coeff      (pull toward personal best)
    c2  social coeff         (pull toward global best)
    r1, r2  uniform random in [0,1] per dimension per particle

Selection: positions are clipped to [lb, ub].
Personal best and global best are updated whenever a better fitness
is found (MAXIMISE fitness).

Reference:
    Kennedy, J. & Eberhart, R. (1995). Particle Swarm Optimization.
    Proc. ICNN, pp. 1942-1948.
"""
import numpy as np


class PSO:
    """
    Particle Swarm Optimisation — maximises fitness_fn.

    Parameters
    ----------
    fitness_fn   : callable(theta) -> float   higher = better
    bounds       : list of (lb, ub) per dimension
    n_particles  : swarm size
    max_iter     : number of iterations
    w            : inertia weight
    c1           : cognitive coefficient
    c2           : social coefficient
    seed         : random seed for reproducibility
    """

    def __init__(self, fitness_fn, bounds, n_particles=30, max_iter=100,
                 w=0.7, c1=1.5, c2=1.5, seed=None):
        self.fitness_fn  = fitness_fn
        self.bounds      = np.array(bounds, dtype=float)
        self.n_particles = n_particles 
        self.max_iter    = max_iter
        self.w  = w
        self.c1 = c1
        self.c2 = c2
        self.rng = np.random.default_rng(seed)

    def optimise(self):
        """
        Run PSO and return the best solution found.

        Returns
        -------
        best_theta   : 1-D array — best parameter vector found
        best_fitness : float     — fitness of best_theta
        history      : list of global-best fitness per iteration
                       (length = max_iter + 1, first entry = initial best)

        Implementation steps:
        1. Extract lb, ub from self.bounds
        2. Initialise positions  uniformly in [lb, ub]
        3. Initialise velocities to zero
        4. Evaluate fitness for all particles -> personal_best_fit
        5. Set global_best = particle with highest personal_best_fit
        6. Record global_best_fit in history
        7. For each iteration:
            a. Draw r1, r2  uniformly in [0,1]  (shape: n_particles x n_dims)
            b. Update velocities
            c. Update + clip positions
            d. Evaluate fitness
            e. Update personal bests where improved
            f. Update global best if improved
            g. Append global_best_fit to history
        8. Return global_best, global_best_fit, history
        """
        # TODO: implement PSO
        # Extract lb ub from self.bounds
        lb = self.bounds[:, 0]
        ub = self.bounds[:, 1]
        # ndims = self.bounds.shape[0]
        ndims = len(self.bounds)

        # initisalisation
        # positions
        positions = self.rng.uniform(lb, ub, size=(self.n_particles, ndims))
        # velocities
        velocities = np.zeros_like(positions)
        
        # evaluation 
        # fitness
        fitness = np.array([self.fitness_fn(x) for x in positions])
        
        # personal best
        p_best_pos = positions.copy()
        p_best_fit = fitness.copy()

        # global best
        best_idx = np.argmax(p_best_fit)
        global_best_pos = p_best_pos[best_idx].copy()
        global_best_fit = p_best_fit[best_idx]

        # store global_best in history
        history = [global_best_fit]

        for i in range(self.max_iter):
            # Draw r1, r2  uniformly in [0,1]  (shape: n_particles x n_dims)
            r1 = self.rng.uniform(0.0, 1.0, size=(self.n_particles, ndims))
            r2 = self.rng.uniform(0.0, 1.0, size=(self.n_particles, ndims))

            # Update velocities
            """
            Velocity update (each iteration):
            v = w*v + c1*r1*(pbest - x) + c2*r2*(gbest - x)
            x = clip(x + v, lb, ub)
            """
            velocities = (self.w * velocities) + (self.c1 * r1 * (p_best_pos - positions)) + (self.c2 * r2 * (global_best_pos - positions))

            # Update + clip positions
            positions = positions + velocities
            positions = np.clip(positions, lb, ub)

            # Evaluate fitness
            fitness = np.array([self.fitness_fn(x) for x in positions])

            # update personal bests
            improved = fitness > p_best_fit
            p_best_pos[improved] = positions[improved]
            p_best_fit[improved] = fitness[improved]

            # update global best
            best_idx = np.argmax(p_best_fit)
            if p_best_fit[best_idx] > global_best_fit:
                global_best_fit = p_best_fit[best_idx]
                global_best_pos = p_best_pos[best_idx].copy()

            # history
            history.append(global_best_fit)

        # 8) return
        return global_best_pos, global_best_fit, history
        

    @property
    def n_evals(self):
        """Total fitness evaluations used (for fair comparison with DE/RS)."""
        return self.n_particles * (self.max_iter + 1)
