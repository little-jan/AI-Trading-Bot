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
where that the difference vector of two randomly chosen population vectors are taken to affect every population vector [2].
Furthermore, DE is a greedy algorithm, hence contributing to its speedy and consistent convergence.

---

## How is the new approach demonstrated? What are the results/outcomes and how are they validated?

DE participated in the First International IEEE Competition on Evolutionary Optimisation and 
proved to be the fastest evolutionary algorithm [3]. 
This competition involved problems related to the Traveling Salesman Problem, involving large and small sets of this problem.
For each problem, out of five experiments consisting, each, of twenty random trials, 
participants had to provide the best and the average result [4].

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
[1]A. Qing, “Basics of Differential Evolution,” Evolutionary Learning and Optimization, pp. 19–42, 2010, doi: https://doi.org/10.1007/978-3-642-12869-1_2.

[2]R. Storn and K. Price, “Differential Evolution – A Simple and Efficient Heuristic for global Optimization over Continuous Spaces,” Journal of Global Optimization, vol. 11, no. 4, pp. 341–359, 1997, doi: https://doi.org/10.1023/a:1008202821328.

[3]S. Das, P. N. Suganthan, and C. A. Coello Coello, “Guest Editorial Special Issue on Differential Evolution,” IEEE Transactions on Evolutionary Computation, vol. 15, no. 1, pp. 1–3, Feb. 2011, doi: https://doi.org/10.1109/tevc.2011.2108970.

[4]H. Bersini, M. Dorigo, S. Langerman, G. Seront, and L. Gambardella, “Results of the first international contest on evolutionary optimisation (1st ICEO),” Proceedings of IEEE International Conference on Evolutionary Computation, pp. 611–615, Jun. 1996, doi: https://doi.org/10.1109/icec.1996.542670.