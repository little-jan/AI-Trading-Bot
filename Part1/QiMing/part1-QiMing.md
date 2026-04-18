# Improved Grey Wolf Optimiser (IGWO)
**Synopsis by Qi Ming**  
CITS4404 – Part 1

---

## 1. What problem with existing algorithms is this paper attempting to solve?

The original Grey Wolf Optimiser (GWO)[2] is effective, but it can converge too early and struggle to balance exploration and exploitation. This can trap the search in local optima and reduce performance on complex problems.[1] The paper introduces an Improved Grey Wolf Optimiser (IGWO) to strengthen search diversity and improve convergence efficiency.

---

## 2. Why, or in what respect, have previous attempts failed?

Although GWO is simple and easy to implement, it still suffers from slow convergence, limited solution accuracy, and a relatively high chance of settling at a local optimum.[1] These weaknesses reduce its stability on difficult optimisation tasks, and earlier variants did not fully solve the problem. The paper argues that a stronger improvement is needed to improve both convergence behaviour and global search capability.

---

## 3. What is the new idea presented in this paper?

IGWO improves standard GWO through a multi-strategy hybrid design that strengthens both exploration and exploitation. It adds chaotic tent mapping for population initialisation, a nonlinear convergence factor based on a Gaussian distribution to better balance global and local search, and a dynamic proportional weighting strategy to improve position updates and speed up convergence.[1]

---

## 4. How is the new approach demonstrated?

The paper evaluates IGWO on 15 international standard benchmark functions to test performance across different optimisation landscapes. It compares the method against the original GWO, several improved variants such as MGWO, NGWO, and GWO-fuzzy, and classical optimisers including PSO. The experiments use multiple independent runs and report measures such as mean performance and standard deviation.

---

## 5. What are the results or outcomes and how are they validated?

The results show that IGWO generally outperforms standard GWO and several comparator algorithms on most benchmark functions. In many cases it reaches values close to the theoretical optimum, and the authors support this claim with statistical summaries such as mean and standard deviation across multiple runs, together with convergence curves.[1] The evidence suggests that the improved version is more stable and efficient, although it is not the best on every function.

---

## 6. Assessment of the conclusions

The authors' conclusion that IGWO improves convergence speed and solution accuracy is broadly supported by the benchmark results. However, the evaluation is limited to a fixed set of test functions and may not fully represent real-world optimisation problems, which are often noisier and more complex. IGWO also introduces extra computational overhead through mechanisms such as chaotic mapping and dynamic weighting. Overall, the conclusions are reasonable within the scope of the experiments, but further testing on real applications and larger-scale problems would make the claims stronger.


---

## References

[1] Y. Hou, H. Gao, Z. Wang, and C. Du, “Improved Grey Wolf Optimization Algorithm and Application,” Sensors, vol. 22, p. 3810, May 2022, doi: 10.3390/s22103810.

[2] H. Rezaei, X. Chu, and O. Bozorg-Hadd, “(PDF) Grey Wolf Optimization (GWO) Algorithm,” ResearchGate, Jul. 2018, doi: 10.1007/978-981-10-5221-7_9.
