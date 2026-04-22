# Improved Grey Wolf Optimiser (IGWO)
**Synopsis by Qi Ming**  
CITS4404 – Part 1

---

##### 1. What problem with existing algorithms is this paper attempting to solve?

Grey Wolf Optimiser (GWO) is a population-based meta-heuristics algorithm that simulates the leadership hierarchy and hunting mechanism of grey wolves in nature. [2] While it is effective, it can converge too early and struggle to balance exploration and exploitation. This can trap the search in local optima, reducing performance on complex problems.[3] The paper introduces an Improved Grey Wolf Optimiser (IGWO) to strengthen search diversity and improve convergence efficiency.

---

##### 2. Why, or in what respect, have previous attempts failed?

Although GWO is simple and easy to implement, it still suffers from slow convergence, limited solution accuracy, and a high risk of settling into a local optimum.[3] These weaknesses reduce its stability on difficult optimisation tasks, and earlier variants did not fully solve the problem. The paper argues that, because existing variants do not sufficiently address the exploration-exploitation trade-off, their limitations compromise both convergence efficiency and global search capability.

---

##### 3. What is the new idea presented in this paper?

The standard GWO is improved by IGWO, which uses a multi-strategy hybrid design that enhances both exploration and exploitation. It introduces chaotic tent mapping, which generates a deterministic yet sensitive sequence to initialise the wolf population, producing a more diverse spread of candidate solutions across the search space and reducing the risk of clustering. A nonlinear convergence factor based on a Gaussian distribution is also added to replace the linear convergence factor in standard GWO, enabling finer control over the exploration–exploitation balance. IGWO also uses a dynamic proportional weighting strategy to modify how the leading wolves influence position updates, thereby accelerating convergence and improving search precision. [3]

---

##### 4. How is the new approach demonstrated?

The paper evaluates IGWO on 15 international standard benchmark functions to test performance across different optimisation landscapes. To ensure fairness, all the compared algorithms are configured with the same consistent parameters. IGWO is compared against the original GWO, several improved variants such as MGWO, NGWO, and GWO-fuzzy, and classical optimisers including PSO.[3]
After the experiment is conducted, performance is evaluated using metrics such as mean best-fitness values and standard deviation, with the best results highlighted for comparison. In addition, convergence curves are analysed to assess optimisation speed and stability across selected benchmark functions.[3]

---

##### 5. What are the results or outcomes and how are they validated?

The results show that IGWO generally outperforms standard GWO and several comparator algorithms on most benchmark functions. In many cases, it reaches values close to the theoretical optimum, and the authors support this claim with statistical summaries, including means and standard deviations across multiple runs, as well as convergence curves.[3] The evidence suggests that the improved version is more stable and efficient, although it is not the best on every function.

---

##### 6. Assessment of the conclusions

The authors’ conclusion that IGWO improves convergence speed and solution accuracy is broadly supported by the benchmark results. With other variants of IGWO proposed, this suggests continued interest in improving GWO performance.[1] However, the evaluation is limited to a fixed set of test functions and may not fully represent real-world optimisation problems, which often involve noisy, high-dimensional, dynamically changing hypothesis spaces. IGWO also introduces extra computational overhead through mechanisms such as chaotic mapping and dynamic weighting. Overall, IGWO enhances GWO by improving population diversity, which refines the exploration-exploitation balance and improves the reliability of convergence across complex optimisation landscapes, though further testing in real-world applications and on larger-scale problems would strengthen the claims.

---

##### References

[1] Y. Qiu, X. Yang, and S. Chen, “An improved gray wolf optimization algorithm solving to functional optimization and engineering design problems,” Sci Rep, vol. 14, p. 14190, Jun. 2024, doi: 10.1038/s41598-024-64526-2.

[2] S. Mirjalili, S. Mirjalili, and A. Lewis, “Grey Wolf Optimizer,” Advances in Engineering Software, vol. 69, pp. 46–61, Mar. 2014, doi: 10.1016/j.advengsoft.2013.12.007.

[3] Y. Hou, H. Gao, Z. Wang, and C. Du, “Improved Grey Wolf Optimization Algorithm and Application,” Sensors, vol. 22, p. 3810, May 2022, doi: 10.3390/s22103810.

