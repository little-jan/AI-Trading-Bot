# Improved Grey Wolf Optimiser (IGWO)
**Synopsis by Qi Ming**  
CITS4404 – Part 1

---

## 1. What problem with existing algorithms is this paper attempting to solve?

<!-- READING GUIDE: Find this in the introduction (pages 1–2 of the paper).
     Look for what the authors say is missing or flawed in prior work.
     Key phrase to find: how does PSO differ from GA? -->

Traditional optimisation algorithms such as the Grey Wolf Optimiser (GWO)[2] are effective but often struggle with premature convergence and poor balance between exploration and exploitation. This can cause the algorithm to get trapped in local optima and reduce its performance on complex problems.[1] To overcome these limitations, an Improved GWO (IGWO) was introduced with the mechanisms designed to enhance search diversity and convergence efficiency.

---

## 2. Why, or in what respect, have previous attempts failed?

<!-- READING GUIDE: Look for what specific property or behaviour is lacking.
     For PSO the argument is about simplicity and social learning. -->

Although GWO is simple and easy to implement, it suffers from several key limitations, including slow convergence speed, low solution accuracy, and high probability of converging towards a local optima.[1]
These weaknesses limit its stability and performance in complex optimisation tasks, and existing variants have not fully resolved these issues. Therefore, a more effective improvement is required to enhance both convergence behaviour and global search capability.

---

## 3. What is the new idea presented in this paper?

<!-- READING GUIDE: This is the algorithm description section.
     Focus on the velocity update equation — that is the core novelty.
     Write pseudocode in your own words below. -->


The key idea of the paper is to improve the standard GWO by introducing a multi-strategy hybrid approach that enhances both exploration and exploitation. Specifically, the algorithm uses chaotic tent mapping for better population initialisation, a nonlinear convergence factor based on a Gaussian distribution to balance global and local search, and a dynamic proportional weighting strategy to improve position updates and convergence speed.[1]

**Pseudocode:**

```
Initialise n wolves (Xi) using improved chaotic Tent mapping
Initialise chaotic variable z
Evaluate fitness of all wolves
     X_alpha = best wolf, X_beta = second wolf, X_delta = third wolf

For t = 1 to T_max:
     Sort wolves by fitness
     Update chaotic variable z using Tent map
     Update nonlinear convergence factor a (Gaussian-based)

     For each wolf Xi:
          For each dimension j:
               Compute Ax, Cx from (a, random values) (where x is 1 - 3)
               
               Estimate position guided by alpha: X1
               Estimate position guided by beta : X2
               Estimate position guided by delta: X3
               
               Apply dynamic weighting strategy to combine X1, X2, X3
               Update Xi[j] using weighted result
          End For
          
          Clamp Xi to bounds if needed
     End For

     Evaluate fitness of all wolves
     Update alpha, beta, delta
End For
Return alpha (best solution)
```
---

## 4. How is the new approach demonstrated?

<!-- READING GUIDE: Read the experiments / results section.
     What benchmark functions were used? What was PSO compared against? -->
The proposed IGWO algorithm is evaluated using a set of 15 international standard benchmark functions to test its optimisation performance across different problem types.
It is compared against several algorithms, including the original GWO and other improved variants such as MGWO, NGWO, and GWO-fuzzy, as well as classical optimisation algorithms like PSO.
The experiments are conducted over multiple independent runs, and performance is assessed using metrics such as average value and standard deviation.

---

## 5. What are the results or outcomes and how are they validated?

<!-- READING GUIDE: Look for tables or figures comparing PSO vs GA.
     Note: does PSO always win, or only on some functions? -->

The results show that IGWO generally performs better than standard GWO and several comparator algorithms on most benchmark functions. It achieves values close to the theoretical optimum in many cases, and the paper supports this using statistical measures such as mean and standard deviation over multiple runs, along with convergence curves.[1] In conclusion, the experimental evidence suggests that the improved version is more stable and efficient, though not uniformly best on every function.

---

## 6. Assessment of the conclusions

<!-- READING GUIDE: Are the claims justified by the evidence?
     Consider: sample size of experiments, comparison baselines, overfitting risk. -->

The authors conclude that IGWO improves convergence speed and solution accuracy is generally supported by the benchmark results.
However, the evaluation is limited to a specific set of functions and may not fully represent real-world optimisation scenarios which can be more complex and noisy.
While IGWO shows improved performance, it also introduces higher computational complexity due to additional mechanisms such as chaotic mapping and dynamic weighting.
Therefore, while the conclusions are valid within the scope of the experiments, further validation on real-world applications and larger-scale problems would strengthen the claims.

---

## Key parameters for Part 2 implementation

| Parameter | Typical value | Notes |
|---|---|---|
| Population Size N | 20–50 | Higher numbers improve searching but slow calculation |
| Convergence factor, $\alpha$ | nonlinear (Gaussian-based decay) | To manage exploration and exploitation. |
| Weight Coefficients (A,C) | not fixed | Stochastic vectors calculated based on '$\alpha$', used to update wolf positions |
| Social Hierarchy | 3 leaders | Focuses on the top 3 best solutions (Alpha, Beta, Delta) |
| Max iterations | 100–500 | Total search cycles |

---

## References

[1] Y. Hou, H. Gao, Z. Wang, and C. Du, “Improved Grey Wolf Optimization Algorithm and Application,” Sensors, vol. 22, p. 3810, May 2022, doi: 10.3390/s22103810.

[2] H. Rezaei, X. Chu, and O. Bozorg-Hadd, “(PDF) Grey Wolf Optimization (GWO) Algorithm,” ResearchGate, Jul. 2018, doi: 10.1007/978-981-10-5221-7_9.
