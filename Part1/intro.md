## I. Description and Critical Review

### A. Objectives Description

This report aims to study and compare a selection of nature-inspired, population-based optimisation algorithms — specifically those applicable to continuous, gradient-free search problems — with a view to selecting the most suitable candidates for the trading bot optimisation task in Part 2. We focus on understanding each algorithm's core mechanism, historical development, known strengths and weaknesses, and empirical performance as reported in the original and follow-up literature.

We also analyse the mechanisms behind key performance differences: velocity dynamics and topology effects in Particle Swarm Optimisation (PSO); mutation strategies and selection pressure in Evolutionary Algorithms; and convergence guarantees introduced by later theoretical work (Clerc and Kennedy, 2002; Shi and Eberhart, 1998). From this review, we identify core limitations relevant to our setting — particularly premature convergence on multimodal landscapes and sensitivity to parameter initialisation.

Finally, we outline the criteria for algorithm selection in Part 2 and directions for empirical comparison. The goal is a clear picture of the exploration–exploitation trade-offs under a constrained evaluation budget, and practical guidance for tuning each algorithm on the 14–21 dimensional, noisy, non-differentiable fitness landscape of back-tested trading returns.

### B. Scope and Structure

Each team member independently reviewed one algorithm from the literature, producing a synopsis covering: the problem the algorithm addresses, its core mechanism, key parameters, experimental validation in the original paper, and critical assessment of its claims. These synopses are compiled below, followed by a joint comparison and conclusion section identifying which algorithms will be carried forward to Part 2.
