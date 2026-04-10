# To choose proper candidates

## Our project goal
The project goal is to apply nature-inspired optimization algorithms to tune trading bot parameters. This helps you learn how to represent an optimization problem, implement search algorithms, and compare their effectiveness on a real-world problem.

> Market Data → Indicator → Signal → Strategy → PSO Optimizer → Best Params → Trading Bot

## Fast way to scan nature_inspired_algorithms to get a shortlist
When scanning the dataset, focus on a few high-value fields first:
- Algorithm name: Helps with synopsis, implementation planning, and report writing.
- Year: Helps track chronology and how algorithms have evolved.
- Category: Helps pick diverse algorithms for fair comparison.
- Application area: Shows what the algorithm was originally designed for. If it mentions continuous optimization or engineering design, it is often suitable for bot parameter tuning.

## Why this investigation helps
For developing a trading bot, we want algorithms that are:
- Optimization methods
- Population-based
- Continuous-parameter friendly
- Practical to implement and explain

---

## Framework: choosing the best optimization algorithms for the trading bot

### 1) Use the dataset correctly
Use the Mendeley dataset as a filtering catalog, not as a popularity list.

Focus on metadata:
- Category
- Subcategory
- Application area
- Year

Prioritize entries linked to:
- Numerical optimization
- Benchmark optimization
- Engineering optimization

### 2) Fast filtering rules (pass/fail)
Keep an algorithm only if all answers are Yes:

| Question | Yes/No |
|---|---|
| Is it an optimization algorithm? |  |
| Is it population-based? |  |
| Does it support real-valued/continuous parameters? |  |
| Is it practical to explain and implement from scratch? |  |

Reject algorithms mainly for:
- Classification/prediction tasks
- Neural-network modeling focus
- Domain-specific non-optimizer hybrids

### 3) Categories to inspect first
1. Swarm Intelligence
2. Evolutionary Algorithms
3. Other nature-inspired optimization (if needed)

### 4) Selection strategy for final 4
Pick algorithms with different search behaviors (avoid near-duplicates):
- 1 swarm-based
- 1 evolutionary
- 1 differential/variation-based
- 1 attraction-based

This gives a fair and meaningful comparison in your report.

### 5) Recommended starting shortlist
- Particle Swarm Optimization (PSO)
- Differential Evolution (DE)
- Genetic Algorithm (GA)
- Firefly Algorithm (FA)

Why this set:
- Well-established
- Suitable for continuous tuning
- Easy to justify academically
- Feasible to implement and compare

### 6) 10-minute team decision process
1. Filter the dataset with the 4 pass/fail rules.
2. Remove non-optimizers and non-continuous methods.
3. Keep only population-based candidates.
4. Select 4 with different search styles.
5. Confirm implementation feasibility and reporting clarity.

## One-line team rule
Choose only algorithms that are optimizer + population-based + continuous + implementable.
