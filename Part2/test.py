import numpy as np
from optimizers.pso import PSO

def fitness_fn(x):
    # Maximum at x = 0, value = 0
    return -np.sum(x**2)

bounds = [(-10,10), (-10, 10)]
pso = PSO(fitness_fn, bounds, n_particles=30, max_iter=1000, seed=42)

best_theta, best_fitness, history = pso.optimise()
print("best_theta:", best_theta)
print("best_fitness:", best_fitness)
print("history[-1]:", history[-1])