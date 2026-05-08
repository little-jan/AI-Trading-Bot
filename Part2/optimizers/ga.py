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
          1. Pick k random indices from the population (with replacement)
          2. Return the index with the highest fitness among them

        Parameters
        ----------
        fitness : 1-D array of fitness values (length pop_size)
        k       : tournament size

        Returns
        -------
        int : index of the winner
        """
        indices = self.rng.choices(len(fitness), k, replace=False)
        winner: int
        for i in indices:
            if fitness[i] > winner:
                winner = i
        return winner

    def _crossover(self, parent_a, parent_b):
        """
        Uniform crossover between two parent vectors.

        Steps:
          1. If rng.random() > cx_prob: return copies of both parents unchanged
          2. Otherwise: for each gene j, pick from parent_a or parent_b with 50/50 chance
             child_a[j] = parent_a[j] if rng.random() < 0.5 else parent_b[j]
             child_b[j] = the other parent's gene (opposite of child_a)

        Parameters
        ----------
        parent_a, parent_b : 1-D arrays of length n_dim

        Returns
        -------
        child_a, child_b : two new 1-D arrays of length n_dim
        """
        # TODO: implement uniform crossover
        child_a = []
        child_b = []
        if self.rng.random() > self.cx_prob:
            return parent_a, parent_b
        else:
            for j in range(len(parent_a)):
                if self.rng.random() < 0.5:
                    child_a[j] = parent_a[j]
                    child_b[j] = parent_b[j] 
                else:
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
          2. Clip the result to [lb[j], ub[j]] for every gene

        Parameters
        ----------
        individual : 1-D array of length n_dim  (modified in place)

        Returns
        -------
        individual : mutated and clipped array
        """
        lb = self.bounds[:, 0]
        ub = self.bounds[:, 1]
        for j in individual:
            if self.rng.random() < self.mut_prob:
                individual[j] += self.rng.normal(0, self.sigma[j])
            if individual[j] < lb[j]:
                individual[j] = ub[j]
            elif individual[j] > ub[j]:
                individual[j] = ub[j]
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

        Implementation steps
        --------------------
        1. Extract lb, ub, n_dim from self.bounds

        2. Initialise population
               population = rng.uniform(lb, ub, size=(pop_size, n_dim))

        3. Evaluate fitness for all individuals
               fitness = [fitness_fn(ind) for ind in population]

        4. Find and record the initial best; append to history

        5. For each generation in range(n_gen):

            a. Build next generation (empty list)

            b. Elitism — copy the current best individual directly into next_gen

            c. Fill remaining pop_size - 1 slots:
                 - Select parent_a via _tournament(fitness)
                 - Select parent_b via _tournament(fitness)  (different from a)
                 - Apply _crossover(parent_a, parent_b) -> child_a, child_b
                 - Apply _mutate(child_a), _mutate(child_b)
                 - Append child_a (and child_b if still need more slots)

            d. Replace population with next_gen

            e. Evaluate fitness for all individuals in new population

            f. Find current best; update best_theta and best_fitness if improved

            g. Append best_fitness to history

        6. Return best_theta, best_fitness, history
        """
        lb         = self.bounds[:, 0]
        ub         = self.bounds[:, 1]
        n_dim      = self.bounds.shape[0]

        population = self.rng.uniform(lb, ub, size=(self.pop_size, n_dim))

        fitness = [self.fitness_fn(ind) for ind in population]

        #4. Find and record the initial best; append to history
        curr_best = fitness.index(max[fitness])
        best_theta = population[curr_best]
        best_fitness = max(fitness)
        history = [best_fitness]

        #5. For each generation in range(n_gen):
        for g in range(self.n_gen):
           # a. Build next generation (empty list)
            new_gen = []
          #  b. Elitism — copy the current best individual directly into next_gen
            new_gen.append(curr_best)
            #c. Fill remaining pop_size - 1 slots:
            for i in range(self.pop_size - 1):
                parent_a = self.tournament(fitness, k=3)
                parent_b = self.tournament(fitness, k=3)
                if parent_a == parent_b:
                    repeat = True
                    while repeat:
                        parent_b = self.tournament(fitness, k=3)
                        if parent_a != parent_b:
                            repeat = False
                child_a, child_b = self._crossover(parent_a, parent_b)
                self._mutate(child_a)
                self._mutate(child_b)
                new_gen.append(child_a)
                if len(new_gen) < self.n_gen + 1:
                 new_gen.append(child_b)

            #d. Replace population with next_gen
            population = new_gen
           # e. Evaluate fitness for all individuals in new population
            fitness = [self.fitness_fn(ind) for ind in population]  
          #  f. Find current best; update best_theta and best_fitness if improved
            local_best = fitness.index(max[fitness])
            local_best_theta = population[local_best]
            local_best_fitness = max(fitness)
            best_theta = population[curr_best]
            if local_best_fitness > best_fitness:
                best_theta = local_best_theta
                best_fitness = local_best_fitness
         #   g. Append best_fitness to history
            history.append(best_fitness)

        return best_theta, best_fitness, history

    @property
    def n_evals(self):
        """Total fitness evaluations used (for fair comparison with PSO/DE/RS)."""
        return self.pop_size * (self.n_gen + 1)
