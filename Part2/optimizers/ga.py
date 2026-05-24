"""
Genetic Algorithm (GA)  (Owner: Jacob)
=======================================
Implement a real-valued GA with tournament selection, uniform crossover,
and Gaussian mutation.

Each generation:
  1. Selection:  tournament — pick 2 parents independently via k=3 tournaments
  2. Crossover:  uniform — each gene taken from parent A or B with 50/50 chance
                 applied with probability cx_prob
  3. Mutation:   Gaussian — add N(0, sigma) noise to each gene with prob mut_prob
                 clip result to [lb, ub]
  4. Elitism:    best individual from previous generation always survives

Repeat for n_gen generations. MAXIMISE fitness.

Equal evaluation budget to PSO and DE:
    n_evals = pop_size * (n_gen + 1) = 30 * 101 = 3,030

Reference:
    Holland, J. H. (1992). Genetic Algorithms. Scientific American, 267(1), 66-73.
"""
import numpy as np


class GA:
    """
    Genetic Algorithm — maximises fitness_fn.

    Parameters
    ----------
    fitness_fn : callable(theta) -> float   higher = better
    bounds     : list of (lb, ub) per dimension
    pop_size   : number of individuals in the population
    n_gen      : number of generations
    cx_prob    : probability of crossover occurring between two parents (e.g. 0.9)
    mut_prob   : per-gene probability of mutation (e.g. 0.1)
    sigma      : standard deviation of Gaussian mutation noise
                 if None, defaults to 5% of each dimension's range
    seed       : random seed for reproducibility
    """

    def __init__(self, fitness_fn, bounds, pop_size=30, n_gen=100,
                 cx_prob=0.9, mut_prob=0.1, sigma=None, seed=None):
        self.fitness_fn = fitness_fn
        self.bounds     = np.array(bounds, dtype=float)
        self.pop_size   = pop_size
        self.n_gen      = n_gen
        self.cx_prob    = cx_prob
        self.mut_prob   = mut_prob
        self.rng        = np.random.default_rng(seed)

        lb, ub = self.bounds[:, 0], self.bounds[:, 1]
        self.sigma = sigma if sigma is not None else 0.05 * (ub - lb)

    def _tournament(self, fitness, k=3):
        """
        Select one individual index via tournament selection.

        Steps:
          1. Pick k random indices from the population (without replacement)
          2. Return the index with the highest fitness among them
        """
        # fix: rng.choice (not choices), initialise winner to first candidate
        indices = self.rng.choice(len(fitness), k, replace=False)
        winner = indices[0]
        for i in indices[1:]:
            if fitness[i] > fitness[winner]:
                winner = i
        return int(winner)

    def _crossover(self, parent_a, parent_b):
        """
        Uniform crossover between two parent vectors.

        Steps:
          1. If rng.random() > cx_prob: return copies of both parents unchanged
          2. Otherwise: for each gene j, pick from parent_a or parent_b with
             50/50 chance; child_b gets the opposite gene
        """
        # fix: start from copies, not empty lists
        child_a = parent_a.copy()
        child_b = parent_b.copy()
        if self.rng.random() > self.cx_prob:
            return child_a, child_b
        for j in range(len(parent_a)):
            if self.rng.random() < 0.5:
                child_a[j] = parent_b[j]
                child_b[j] = parent_a[j]
        return child_a, child_b

    def _mutate(self, individual):
        """
        Gaussian mutation — perturb each gene independently.

        Steps:
          1. For each gene j:
               if rng.random() < mut_prob:
                   individual[j] += rng.normal(0, sigma[j])
          2. Clip result to [lb[j], ub[j]] for every gene
        """
        lb = self.bounds[:, 0]
        ub = self.bounds[:, 1]
        # fix: iterate over indices, not values; clamp low to lb not ub
        for j in range(len(individual)):
            if self.rng.random() < self.mut_prob:
                individual[j] += self.rng.normal(0, self.sigma[j])
            individual[j] = np.clip(individual[j], lb[j], ub[j])
        return individual

    def optimise(self):
        """
        Run the GA and return the best solution found.

        Returns
        -------
        best_theta   : 1-D array — best parameter vector found
        best_fitness : float     — fitness of best_theta
        history      : list of global-best fitness per generation
                       (length = n_gen + 1, first entry = initial best)
        """
        lb    = self.bounds[:, 0]
        ub    = self.bounds[:, 1]
        n_dim = self.bounds.shape[0]

        # 2. Initialise population
        population = self.rng.uniform(lb, ub, size=(self.pop_size, n_dim))

        # 3. Evaluate fitness
        fitness = [self.fitness_fn(ind) for ind in population]

        # 4. Initial best
        # fix: max(fitness) not max[fitness]
        curr_best    = int(np.argmax(fitness))
        best_theta   = population[curr_best].copy()
        best_fitness = fitness[curr_best]
        history      = [best_fitness]

        # 5. Generational loop
        for _ in range(self.n_gen):

            # a+b. Start next gen with elite individual
            # fix: append the actual individual, not the index
            new_gen = [population[curr_best].copy()]

            # c. Fill remaining slots
            while len(new_gen) < self.pop_size:
                # fix: call _tournament not tournament
                idx_a = self._tournament(fitness)
                idx_b = self._tournament(fitness)
                while idx_b == idx_a:
                    idx_b = self._tournament(fitness)

                child_a, child_b = self._crossover(
                    population[idx_a], population[idx_b]
                )
                self._mutate(child_a)
                self._mutate(child_b)

                new_gen.append(child_a)
                # fix: check against pop_size, not n_gen
                if len(new_gen) < self.pop_size:
                    new_gen.append(child_b)

            # d+e. Replace population and evaluate
            population = new_gen
            fitness    = [self.fitness_fn(ind) for ind in population]

            # f. Update best
            curr_best        = int(np.argmax(fitness))
            local_best_fit   = fitness[curr_best]
            if local_best_fit > best_fitness:
                best_fitness = local_best_fit
                best_theta   = population[curr_best].copy()

            # g. Record
            history.append(best_fitness)

        return best_theta, best_fitness, history

    @property
    def n_evals(self):
        """Total fitness evaluations used (for fair comparison with PSO/DE/RS)."""
        return self.pop_size * (self.n_gen + 1)
