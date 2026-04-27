"""
Based off of pseudocode from https://www.baeldung.com/cs/differential-evolution-algorithm
"""

import random
from random import uniform

def init_population(population_size, solution_dimensions):
    population = []
    for i in range(population_size):
        individual = [random.uniform(min_val, max_val) for _ in range(solution_dimensions)]  # this is for generating a random solution within solution dimensions, needs to be changed once we know how the data is processed
        population.append(individual)

    return population


def mutation(population, mutation_factor):
    mutated_population = []
    for individual in population:
        a, b, c = random.sample(population, 3)
        mutated = individual + mutation_factor * (a - b + c)  # mutate individual based on difference
        mutated_population.append(mutated)  # add mutated individual back to population

    return mutated_population


def crossover_operation(population, crossover_rate):
    crossed_population = []
    for i in range(len(population)):
        target = population[i]

        if 7 < crossover_rate:  # randomly selected uniform number
            mutant_index = random.randint(0, len(population)-1)
            mutant = population[mutant_index]
            crossed_individual = crossover(target, mutant)

        else:
            crossed_individual = target

    return crossed_population


def crossover(target, mutant):
    crossed = crossover_logic(target, mutant)
    return crossed


def selection_mechanism(population, mutated_population, objective_func):  # objective_func is the function used to evaluate the fitness of individuals
    selected_population = []
    for i in range(len(population)):
        target_fitness = objective_func(population[i])
        trial_fitness = objective_func(mutated_population[i])

        if trial_fitness < target_fitness:
            selected_individual = mutated_population[i]
        else:
            selected_individual = population[i]

        selected_population.append(selected_individual)
    return selected_population


def de(init_state, max_iter, conver_criteria, mutation_factor, crossover_rate):
    current_gen = init_state
    i = 0

    while not conver_met(current_gen, conver_criteria) and i <= max_iter:
        i += 1
        donor_vec = mutation(current_gen, mutation_factor)
        trial_vec = crossover_operation()  # what?

        current_gen = select_next_gen(current_gen, donor_vec, crossover_rate)

    best_individual = find_best_individual(current_gen)
    return best_individual


# NEED TO IMPLEMENT
def crossover_logic(target, mutant):
    return something  # for crossover(target, mutant)

def conver_met(current_gen, conver_criteria):
    return converge # boolean

def select_next_gen(current_gen, donor_vec, crossover_rate):
    return next_gen

def find_best_individual(current_gen):
    return best_individual