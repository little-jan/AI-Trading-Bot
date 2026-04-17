# Differential Evolution (DE)
**Synopsis by Janelle**  
CITS4404 – Part 1

---

## Reference

NA

---

## What problem with existing algorithms is this paper attempting to solve?

Differential Evolution (DE) algorithm was first proposed in 1995 by K.V. Price and R. Storn 
to solve the Chebyshev polynomial fitting problem [1]. Originally, Price solved the problem using
Genetic Annealing (GA), which is a Simulated Annealing (SA) approach applied to genetic components. 
However, Price noticed that this approach was not very practical: 
GA wasn't very user-friendly when compared to DE and it converged slowly.
DE converges faster than GA, and is more user-friendly to use than GA, making it a better approach than GA. 

---

## Why, or in what respect, have previous attempts failed?

Storn and Price compiled a list of common requirements for practical optimisation usages when proposing DE [2]:
- Able to handle non-differentiable and multimodal cost functions
- Able to cope with computation intensive cost functions
- User-friendly (few robust control variables guide minimisation)
- Consistent convergence to global optima in consecutive independent trials

As a result of its SA component, GA depends heavily on its tuning parameters, 
such as temperature and cooling rates, making this algorithm harder to work with. 
As well as its genetic components' parameters, it also had to manage parameters from the SA approach, 
making GA not very user-friendly.
Compared to GA, DE requires less parameter-tuning, making it more user-friendly to implement than GA.
Additionally, DE often outperforms GA algorithms in terms of convergence speed, 
as GA algorithm will search the space more thoroughly when the temperature 'cools', hence converging slower.

---

## What is the new idea presented in this paper?

DE uses a self-organising optimisation method, making it easier to implement and hence user-friendly:
where that the difference vector of two randomly chosen population vectors are taken to affect every population vector.
Furthermore, DE is a greedy algorithm, hence contributing to its speedy and consistent convergence.

---

## How is the new approach demonstrated? What are the results/outcomes and how are they validated?

DE participated in the First International IEEE Competition on Evolutionary Optimisation and 
proved to be the fastest evolutionary algorithm. 
This competition involved problems related to the Traveling Salesman Problem, involving large and small sets of this problem.
For each problem, out of five experiments consisting, each, of twenty random trials, 
participants had to provide the best and the average result.

Storn and Price also conducted various tests comparing other algorithms to DE to determine the usefulness of DE, 
one test (Testbed #1) including the usage of the De Jong function. 
In this test, DE was the only algorithm that could find the all global optima of the test suite.
In the next two testbeds (Testbed #2 and Testbed #3) that Storn and Price conducted their comparisons on, 
DE also exhibited superior performance compared to other algorithms in most instances.

---

## Assessment of the conclusions

According to Storn and Price, it seems that the control variables of DE are not difficult to choose to obtain the best results.
The ease of use of DE's control variables as well as its simple implementation suggest that this algorithm may be a good choice for our trading bot.

---


## References
