"""
Random Search — single-state baseline optimiser.

Uniformly samples the search space for a fixed evaluation budget.
Used as a baseline against PSO and DE on an equal evaluation count.
No population, no memory — purely random.
"""
import numpy as np


class RandomSearch:
    """
    Random Search — maximises fitness_fn.

    Parameters
    ----------
    fitness_fn : callable(theta) -> float  (higher = better)
    bounds     : list of (lb, ub) per dimension
    max_evals  : total number of fitness evaluations
    seed       : random seed for reproducibility
    """

    def __init__(self, fitness_fn, bounds, max_evals=3000, seed=None):
        self.fitness_fn = fitness_fn
        self.bounds     = np.array(bounds, dtype=float)
        self.max_evals  = max_evals
        self.rng        = np.random.default_rng(seed)

    def optimise(self):
        """
        Run random search.

        Returns
        -------
        best_theta   : best parameter vector found
        best_fitness : fitness of best_theta
        history      : list of running-best fitness per evaluation (length max_evals)
        """
        lb    = self.bounds[:, 0]
        ub    = self.bounds[:, 1]
        n_dim = len(self.bounds)

        best         = None
        best_fitness = -np.inf
        history      = []

        for _ in range(self.max_evals):
            candidate = self.rng.uniform(lb, ub, n_dim)
            f = self.fitness_fn(candidate)
            if f > best_fitness:
                best_fitness = f
                best         = candidate.copy()
            history.append(best_fitness)

        return best, best_fitness, history

    @property
    def n_evals(self):
        return self.max_evals
