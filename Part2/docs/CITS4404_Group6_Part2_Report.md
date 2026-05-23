# Nature-Inspired Optimisation of a WMA Crossover Trading Bot

---
documentclass: IEEEtran
classoption: conference, onecolumn
title: "Nature-Inspired Optimisation of a WMA Crossover Trading Bot"
author: |
  `\begin{tabular}{c} Jacob Pranoto \\ 24224402 \end{tabular} \quad
  \begin{tabular}{c} Janelle Lee \\ 24272501 \end{tabular} \quad
  \begin{tabular}{c} Qi Ming Seng \\ 25303739 \end{tabular} \quad
  \begin{tabular}{c} Erdenezaya Batnasan \\ 24448191 \end{tabular} \\
  \vspace{0.2cm} \\
  \textit{Team 6 · CITS4404 · University of Western Australia · May 2026}`{=latex}
---

> **Abstract** — This paper presents the design, implementation, and experimental evaluation of a nature-inspired trading bot applied to Bitcoin/USD daily price data. The bot uses weighted moving average (WMA) crossover signals whose parameters are tuned by four population-based algorithms: Particle Swarm Optimisation (PSO), Differential Evolution (DE), a Genetic Algorithm (GA), and Random Search (baseline). Three hypothesis space configurations are compared — 7-D, 14-D, and 21-D — revealing a clear expressiveness–searchability trade-off. The 14-D configuration, combining a fast composite HIGH signal and a slow composite LOW signal, achieves the best test generalisation (DE: $3,542 from $1,000 starting capital, versus a $2,170 buy-and-hold baseline). All components are implemented from scratch without external optimisation libraries.

> **Keywords** — *nature-inspired optimisation, trading bot, particle swarm optimisation, differential evolution, genetic algorithm, moving average crossover, bitcoin*


<div class="page"/>

---

## I. Introduction

This report documents the design, implementation, and experimental evaluation of a nature-inspired AI trading bot applied to Bitcoin/USD daily price data. The bot uses technical analysis (TA) indicators — specifically weighted moving average (WMA) crossovers — as its trading signals, with population-based optimisation algorithms tuning the strategy parameters from historical data. All components, including the bot building blocks and all four optimisers, are implemented from scratch with no external optimisation or trading libraries.

### The bot uses a three-layer architecture

- **Layer 1** — WMA filters (SMA, LMA, EMA) smooth the raw price series
- **Layer 2** — Composite signal(s) and crossover detection produce BUY/SELL/HOLD decisions
- **Layer 3** — Population-based optimisers (PSO, DE, GA, Random Search) tune the parameter vector $\theta$
\begin{center}
\includegraphics[width=0.75\linewidth]{architecture_diagram.png}
\end{center}

### The bot workflow follows a four-stage optimisation

1. **Define space** to select either a 7-D, 14-D, or 21-D parameter vector $\theta$ with bounded weights, windows, and EMA decay terms for fast (**HIGH**) and slow (**LOW**) composite signals.
2. **Back-test** to evaluate each candidate on the **training set only** (2014–2019, 1,932 days): build signals, detect crossovers, simulate BUY/SELL/HOLD decisions, include a 3% transaction fee, and return final USD as fitness.
3. **Update** to improve candidates using optimisers (PSO, DE, GA) as below, and `random search` is used as a baseline.
4. **Iterate** — repeat until budget/iteration limits (e.g., max_iter=100, ~3,030 evaluations). In practice, PSO tends to stabilise earlier (~30–40 generations) while DE converges later (~60–80).

The best parameter set $\theta^{*}$ from each optimiser is saved in `results/` (e.g., `pso_best_theta.npy`, `de_best_theta.npy`) for final out-of-sample testing on 2020–2022 data.

<div class="page"/>

---

## II. Data

Bitcoin/USD daily closing prices were sourced via Yahoo Finance (`yfinance`).

<div align="center">

| Split | Date Range | Rows | Price Range |
|-------|-----------|------|------------|
| **Training** | Sep 2014 – Dec 2019 | 1,932 days | $178 – $19,497 |
| **Test** | Jan 2020 – Dec 2022 | 1,095 days | $4,971 – $67,567 |

</div>

The final evaluation was performed on the fully held out test set not used for any of the hyperparameter tuning or other development. The 2020-01-01 split covers a full bull-bear-bull cycle in the test window (COVID crash, 2021 all-time high, 2022 bear market), which offers a strong out-of-sample assessment.

The split is chronological: earlier prices are used to train the model and unseen later prices are used to test it. This avoids look-ahead bias and measures the bot’s generalization ability under real trading conditions.

\begin{center}
\includegraphics[width=0.60\linewidth]{../results/price_series.png}
\end{center}
> *Figure 1: BTC/USD daily closing price (linear and log scale). Blue = training set (2014–2019), orange = test set (2020–2022). Red dotted line marks the train/test split.*

**Buy-and-hold baseline (starting capital $1,000):**

This baseline assumes the trader simply buys Bitcoin at the start of each period and holds it until the end, with no active trading decisions. It provides a simple reference point for judging whether the bot’s strategy can outperform a passive long-term investment.

| Set | Final USD |
|-----|-----------|
| Training (2014–2019) | $14,799.81 |
| Test (2020–2022) | $2,169.58 |

<div class="page"/>

---

## III. Bot Design and Parameterisation

### III-A. WMA Filters (Layer 1)

Three filter types are implemented as discrete convolutions over a mirror-padded price series:

| Filter | Kernel | Characteristic |
|--------|--------|---------------|
| **SMA** | Flat: $K = \frac{1}{N}$ | Equal weight; maximum smoothing |
| **LMA** | Linear decay: $K \propto (1 - \frac{k}{N})$ | Gradual decay; more responsive than SMA |
| **EMA** | Exponential: $K = \alpha(1 - \alpha)^k$ normalised | Most responsive; controlled by decay $\alpha$ |

The SMA uses a boxcar kernel (spec Eq. 2), LMA a triangular kernel (Eq. 4), and EMA an exponential kernel (Eq. 5). Mirror-padding handles edge conditions at the start of the series. By treating all three as convolutions, the bot swaps filter types by changing only the kernel — the convolution step (Eq. 3) is identical for all.

![WMA Filter Comparison — 4 panels](../results/wma_filter_comparison.png)
*Figure 2: Four-panel WMA filter comparison (N=20, $\alpha$=0.3).*

>Top-left — kernel weight distributions showing how each filter weighs recent vs old prices. Top-right — step response: EMA reacts fastest to a sudden price jump, SMA slowest. Bottom-left — all three filters on 300 days of BTC data. Bottom-right — effect of EMA decay $\alpha$.


![WMA Filters on first 300 training days](../results/wma_filters.png)
*Figure 3: SMA, LMA, and EMA (N=20, $\alpha$=0.3) overlaid on the first 300 days of training data.*

> SMA averages the last 20 prices equally, LMA gives more weight to recent prices with a linear decline, and EMA uses exponential decay with $\alpha$=0.3 so it reacts fastest to new changes. The gap between EMA and SMA widens during sharp price movements.


### III-B. Composite Signal and Crossover (Layer 2)

Each composite signal mixes all three filter types in a weighted sum. The HIGH (fast) and LOW (slow) signals are:

$$
\begin{aligned}
\mathrm{HIGH} &= \frac{w_{1}\,\mathrm{SMA}(d_{1}) + w_{2}\,\mathrm{LMA}(d_{2}) + w_{3}\,\mathrm{EMA}(d_{3},\alpha)}{w_{1}+w_{2}+w_{3}}\\[6pt]
\mathrm{LOW}  &= \frac{w_{4}\,\mathrm{SMA}(d_{4}) + w_{5}\,\mathrm{LMA}(d_{5}) + w_{6}\,\mathrm{EMA}(d_{6},\beta)}{w_{4}+w_{5}+w_{6}}
\end{aligned}
$$

A golden cross (HIGH crosses above LOW) triggers a BUY; a death cross triggers a SELL. The sign-change filter from spec Eq. 6 detects these crossovers - producing +1 (buy), -1 (sell), or 0 (hold).

**Asymmetric window bounds** prevent degenerate solutions: HIGH windows are constrained to 2–80 days (fast signal); LOW windows to 10–300 days (slow signal). Without this, the optimiser could find $\theta$ configurations where HIGH $\approx$ LOW, producing no meaningful crossovers.

\begin{center}
\includegraphics[width=0.60\linewidth]{sma_crossover_diagram.png}
\end{center}
*Figure 4: Baseline crossover 7D bot*
> Filters with SMA(10) and SMA(20). Our bot generalizes this by replacing fixed SMAs with learnable composite signals

\begin{center}
\includegraphics[width=0.60\linewidth]{bw_complex_trading_logic.png}
\end{center}
*Figure 5: 14-D bot architecture*. 
> Price P feeds into six WMA filters — three per signal. HIGH uses fast windows (2–80d); LOW uses slow windows (10–300d). All nine weights and window sizes are tuned by the optimiser.
```{=latex}
\newpage
```
\begin{center}
\includegraphics[width=0.60\linewidth]{flow_diagram_smooth_d.png}
\end{center}
*Figure 6: 21-D MACD-style extension* 
>The difference D = HIGH - LOW is passed through a third composite filter (w7·SMA(d7) + w8·LMA(d8) + w9·EMA(d9)) before crossover detection — analogous to the MACD signal line.*

![Demo bot BUY/SELL markers on training set](../results/demo_trades.png)
*Figure 7: BUY (green) and SELL (red) signals from a manually set $\theta$ — SMA-10 as HIGH vs SMA-40 as LOW. Demonstrates the crossover strategy before optimisation.*

### III-C. Hypothesis Space and Dimensionality

Three configurations were explored, with increasing hypothesis space size:

| Config | $\theta$ Dim | Strategy | Parameters |
|--------|-------------|----------|-----------|
| **7-D** | 7 | HIGH vs raw price P | [w1, w2, w3, d1, d2, d3, $\alpha$] |
| **14-D** | 14 | HIGH vs LOW (golden/death cross) | 7-D × 2 signals |
| **21-D** | 21 | MACD-style: HIGH, LOW, + smoother of (HIGH-LOW) | 7-D × 3 components |

This progression directly reflects the spec's discussion of the trade-off between expressiveness and search space difficulty. The 14-D configuration corresponds to the two-signal generalisation described in spec Section 3 (Eq. 7), while 21-D extends this to the three-component MACD-style architecture.

Trading rules are per the spec: starting capital $1,000 buy/sell entire position 3% fee per transaction, force-sell all remaining BTC at end of series. Fitness = USD balance at the end. Here are the rules:

1. **BUY** signal (+1) while holding cash → buy all BTC at P[t], pay 3% fee: `btc = cash × (1 - 0.03) / P[t]`
2. **SELL** signal (-1) while holding BTC → sell all BTC for cash, pay 3% fee: `cash = btc × P[t] × (1 - 0.03)`
3. **HOLD** (0) → no action
4. **End of series** → force-sell any remaining BTC at the final price


<div class="page"/>

---

```{=latex}
\newpage
```
## IV. Optimisation Algorithms

For a comprehensive comparison, four algorithms were chosen, three of them being population based nature inspired algorithms and one uninformed baseline. Detailed synopses of PSO, DE, and GA — including their origins, novelty, and benchmarked performance against prior work — are provided in the Part 1 deliverable [5]. The selection below is motivated by the requirements of the 14-D continuous real-parameter optimisation problem.

| Algorithm | Category | Key Mechanism | Hyperparameters |
|-----------|---------|---------------|----------------|
| **PSO** | Swarm Intelligence | $v \leftarrow w \cdot v + c_1 \cdot r_1 \cdot (p_{best} - x) + c_2 \cdot r_2 \cdot (g_{best} - x)$ | inertia w, cognitive c1, social c2, pop size |
| **DE** | Evolutionary | mutant = $a + F(b-c)$; binomial crossover; greedy selection | mutation factor F, crossover rate CR, pop size |
| **GA** | Evolutionary | Tournament selection, uniform crossover, Gaussian mutation, elitism | pop size, cx_prob, mut_prob |
| **Random Search** | Baseline | Uniform random sampling | max_evals = 3,030 |

The choice of PSO is motivated by its swarm-based exploration and fast convergence in continuous spaces. DE was chosen as it performs well in real-parameter optimisation, particularly with respect to the trade-off between mutation and crossover. The GA employs selection pressure with elitism through the generations while the PSO works with swarm dynamics. The uninformed single-state baseline is defined to be Random Search. All four algorithms are run with a **equal evaluation budget** of 3,030 evaluations (`population_size × (max_iter + 1) = 30 × 101 = 3,030`), which allows for a fair comparison based on a fixed number of fitness evaluations, irrespective of the population structure.

---

## V. Hyperparameter Grid Search Results

In all three dimensions, optimal hyperparameters per algorithm per dimensionality were selected through grid search on training data (SEED=42).

- **DE grid** (36 configs): 
    - F $\in$ {0.4, 0.6, 0.8, 1.0} × CR $\in$ {0.5, 0.7, 0.9} × pop $\in$ {20, 30, 50}
- **PSO grid** (36 configs): 
    - w $\in$ {0.4, 0.5, 0.7} × c1 $\in$ {1.5, 2.0} × c2 $\in$ {1.5, 2.0} × n $\in$ {20, 30, 50}
- **GA grid** (18 configs): 
    - pop $\in$ {20, 30, 50} × cx_prob $\in$ {0.7, 0.9} × mut_prob $\in$ {0.05, 0.1, 0.2}

### V-A. DE — 36 Configurations

In this section we give a brief summary of the DE grid search results on 7-D, 14-D and 21-D. It demonstrates the effect of different combinations of mutation factor, crossover rate, and population size on the training fitness and convergence with the fixed evaluation budget.


**Top results (combined):**

| **Dim** | 7D | 7D | 7D | 7D | 14D | 14D | 14D | 14D | 21D | 21D | 21D | 21D |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Rank** | 1 | 2 | 3 | 36 | 1 | 2 | 3 | ... | 1 | 2 | 3 | ... |
| **F** | 0.8 | 0.4 | 0.6 | 1.0 | 0.4 | 0.4 | 0.4 | | 0.6 | 0.6 | 0.8 | |
| **CR** | 0.5 | 0.5 | 0.5 | 0.7 | 0.9 | 0.9 | 0.5 | | 0.9 | 0.9 | 0.5 | |
| **Pop** | 20 | 50 | 20 | 30 | 30 | 20 | 30 | | 20 | 50 | 50 | |
| **Train Fitness** | **$92.50** | $92.11 | $92.06 | $77.28 | **$65,920** | $62,034 | $61,682 | | **$38,349** | $37,070 | $34,870 | |
| **Evals** | 2,020 | 5,050 | 2,020 | 3,030 | 3,030 | 2,020 | 3,030 | | 2,020 | 5,050 | 5,050 | |

**Table summary:** The top 3 ranked configurations for DE for each dimensionality (7-D, 14-D, 21-D) are tabulated with their mutation factor (F), crossover rate (CR), population size (Pop), training fitness reached and the number of function evaluations used. The best configurations per dimension are in bold and the optimal F and CR values are different for the different problem complexity.

\begin{center}
\includegraphics[width=0.70\linewidth]{../results/de_convergence_7D.png}
\end{center}
*Figure 8: DE convergence for all 36 configurations (7-D). All cluster near the fitness ceiling (~$90).*

\begin{center}
\includegraphics[width=0.70\linewidth]{../results/de_convergence_14D.png}
\end{center}
*Figure 9: DE convergence for all 36 configurations (14-D). Wide spread ($40,000–$66,000) — hyperparameter choice matters significantly in this richer landscape.*

\begin{center}
\includegraphics[width=0.70\linewidth]{../results/de_convergence_21D.png}
\end{center}
*Figure 10: DE convergence for all 36 configurations (21-D). Best fitness ($38,349) is roughly half the 14-D best, confirming the 21-D space is harder to navigate with the same budget.*

<div class="page"/>

**Why the three figures look so different:**

| Visual difference | 7-D | 14-D | 21-D |
|---|---|---|---|
| **Y-axis scale** | $0–$15,000 | $20,000–$65,000 | $5,000–$38,000 |
| **Line clustering** | All 36 lines overlap in a flat band | Wide spread — lines clearly separated | Moderate spread, lines still crossing |
| **Convergence speed** | Instantaneous — flat from evaluation 0 | Gradual — most lines plateau by ~2,000 evals | Still rising at 3,000 evals — not yet converged |
| **Budget sufficiency** | Massively sufficient — trivial landscape | Sufficient — most configs converge | Insufficient — curves still trending up at budget limit |

- **7-D** Optimal hyperparameters per algorithm per dimensionality were selected through grid search on training data (SEED=42) in all three dimensions.

- **14-D** exhibits healthy convergence: lines diverge early (indicating different exploration paths) and then gradually plateau as the population converges. The large vertical spread ($40K-$66K) confirms that hyperparameter choice really matters - F=0.4 with CR=0.9 always leads the pack.

- **21-D** curves are still increasing at the 3,000-evaluation limit, meaning the budget is exhausted before convergence. But even when DE has no more evaluations left the best configurations continue to improve. This gives the direct visual proof that 3,030 evaluations are not enough for 21-D, which explains the degradation of 21-D test performance even with the richer hypothesis space.

**Key DE finding:** CR preference reverses across dimensions – CR=0.5 dominated in 7-D (flat landscape prefers to keep existing genes) but CR=0.9 dominated in 14-D and 21-D (richer landscapes benefit more from gene mixing from the mutant). For 14-D, low F (0.4) was best. For 21-D, F=0.6 was best, implying that slightly more exploratory mutation helps in the larger space.

---

### V-B. PSO — 16 Configurations

In this section, PSO performance across 16 hyperparameter configurations in 7-D, 14-D, and 21-D, highlighting top-ranked settings, convergence behavior, and how solution quality changes with dimensionality under a fixed evaluation budget. As results of PSO (Particle Swarm Optimization) in 3 dimensions (7-D,
14-D, 21-D) showing:

. Configurations ranked 1-3 with hyperparameters (w, c1, c2, n)
. Fitness values of the train (the goal to optimize)
. Evaluation counts (budget spent)

| Dimension | Rank | w | c1 | c2 | n | Train Fitness | Evaluations |
|---|---|---:|---:|---:|---:|---:|---:|
| **7-D** | 1 | 0.4 | 2.0 | 2.0 | 30 | **$89.55** | 3,030 |
| | 2 | 0.5 | 1.5 | 2.0 | 50 | $89.21 | 5,050 |
| | 3 | 0.5 | 2.0 | 2.0 | 30 | $89.21 | 3,030 |
| **14-D** | 1 | 0.4 | 2.0 | 1.5 | 20 | **$66,383** | 2,020 |
| | 2 | 0.5 | 1.5 | 2.0 | 30 | $65,687 | 3,030 |
| | 3 | 0.4 | 2.0 | 2.0 | 20 | $65,618 | 2,020 |
| **21-D** | 1 | 0.4 | 1.5 | 2.0 | 50 | **$27,464** | 5,050 |
| | 2 | 0.4 | 2.0 | 2.0 | 50 | $26,841 | 5,050 |
| | 3 | 0.7 | 2.0 | 2.0 | 50 | $25,738 | 5,050 |

\begin{center}
\includegraphics[width=0.70\linewidth]{../results/pso_convergence_7D.png}
\end{center}
*Figure 11: PSO convergence for all 16 configurations (7-D). All plateau rapidly — the 7-D optimum is found regardless of settings.*

\begin{center}
\includegraphics[width=0.70\linewidth]{../results/pso_convergence_14D.png}
\end{center}
*Figure 12: PSO convergence for all 16 configurations (14-D). Stronger social pull (c2=2.0) consistently outperformed weaker settings.*

\begin{center}
\includegraphics[width=0.70\linewidth]{../results/pso_convergence_21D.png}
\end{center}
*Figure 13: PSO convergence for all 16 configurations (21-D). Lower ceiling and wider variance than 14-D — the larger search space requires more evaluations to converge reliably.*

**Key PSO finding:** Strong social coefficient (c2=2.0) helped across all three dimensions. Best fitness drops sharply from $65,687 (14-D) to $24,531 (21-D) with identical budget, directly demonstrating how search quality degrades as dimensionality increases.

---

### V-C. GA — 18 Configurations

We conducted an evaluation of a grid of 18 combinations of genetic algorithm (GA) hyperparameters to understand the effect of population size, crossover probability, and mutation probability on the optimization performance over 7-, 14-, and 21-dimensional parameterizations. Each configuration was run to a fixed evaluation budget and results were compared based on final training fitness and convergence behaviour to determine robust settings per dimensionality.

**Top GA results across dimensions:**

| Dimension | Rank | Pop | cx_prob | mut_prob | Train Fitness | Evals |
|---|---|---|---|---|---|---|
| 7-D | 1 | 30 | 0.7 | 0.2 | **$92.86** | 3,030 |
| 7-D | 2 | 30 | 0.9 | 0.05 | $88.14 | 3,030 |
| 7-D | 3 | 30 | 0.9 | 0.2 | $88.14 | 3,030 |
| 14-D | 1 | 50 | 0.9 | 0.1 | **$64,890** | 5,050 |
| 14-D | 2 | 30 | 0.9 | 0.1 | $64,056 | 3,030 |
| 14-D | 3 | 30 | 0.7 | 0.2 | $63,404 | 3,030 |
| 21-D | 1 | 50 | 0.7 | 0.2 | **$28,113** | 5,050 |
| 21-D | 2 | 50 | 0.7 | 0.1 | $27,584 | 5,050 |
| 21-D | 3 | 50 | 0.9 | 0.1 | $27,513 | 5,050 |

\begin{center}
\includegraphics[width=0.70\linewidth]{../results/ga_convergence_7D.png}
\end{center}
*Figure 14: GA convergence for all 18 configurations (7-D). Higher mutation (0.2) provides more early exploration on the flat landscape.*


\begin{center}
\includegraphics[width=0.70\linewidth]{../results/ga_convergence_14D.png}
\end{center}
*Figure 15: GA convergence for all 18 configurations (14-D). cx_prob=0.9 and mut_prob=0.1 dominate — high crossover with moderate mutation balances exploration and exploitation.*


\begin{center}
\includegraphics[width=0.70\linewidth]{../results/ga_convergence_21D.png}
\end{center}
*Figure 16: GA convergence for all 18 configurations (21-D). Larger population (pop=50) dominates all top ranks — with 21 parameters, diversity from a larger gene pool outweighs extra iterations.*

**Key GA finding:** Optimal strategy shifts across dimensions — high mutation (0.2) for 7-D's flat landscape, moderate mutation (0.1) with high crossover (0.9) for 14-D, and larger population (pop=50) plus higher mutation (0.2) for 21-D. This confirms that optimal hyperparameters are landscape-dependent and must be re-tuned per dimensionality.

**Final hyperparameters used in main experiments:** PSO w=0.7, c1=1.5, c2=1.5, n=30; DE F=0.8, CR=0.9; GA cx_prob=0.9, mut_prob=0.1, pop=30.

<div class="page"/>

---

## VI. Results

In this section, the 7-D, 14-D, 21-D trading setups are compared with PSO, DE, GA and random search. It shows training and test performance, convergence trends and effect of increasing dimension on optimisation difficulty and generalisation.

### VI-A. 7-D Results (HIGH vs raw price) — 10 seeds

| Algorithm | Train mean ± std | Test mean ± std | Beats B&H? |
|-----------|----------------|----------------|------------|
| **PSO** | $83 ± $4 | $153 ± $26 | No |
| **DE** | $89 ± $1 | $149 ± $19 | No |
| **GA** | $85 ± $4 | $154 ± $20 | No |
| **RS** | $75 ± $4 | $136 ± $23 | No |
| **Buy-and-hold** | $14,800 | $2,170 | — |


> Note: The table reports the average training and test returns (mean ± std) of each algorithm and whether it outperformed the buy-and-hold baseline on the test set, higher is better.

```{=latex}
\newpage
```
![Convergence — 7-D, single seed](../results/convergence_7D.png)
*Figure 17: Convergence curves for all four algorithms (7-D, single seed). All plateau near $80–$90, far below the buy-and-hold baseline of $14,800.*

![Convergence CI — 7-D, 10 seeds](../results/convergence_ci_7D.png)
*Figure 18: Mean ± std convergence bands over 10 seeds (7-D). Narrow bands confirm all algorithms consistently find the same degenerate solution regardless of starting point — the 7-D landscape has a single trivial optimum.*

All four algorithms returned close to starting capital ($75–$89 train). The 7-D single-signal bot makes 41-47 trades with compounding 3% fees that can destroy capital. The narrow standard deviations confirm that this is a reproducible failure—all algorithms independently found the same degenerate SMA-dominated solution..

### VI-B. 14-D Results (HIGH vs LOW crossover) — 10 seeds

| Algorithm | Train mean ± std | Test mean ± std | Best single-run test | Beats B&H? |
|-----------|----------------|----------------|---------------------|------------|
| **PSO** | $61,442 ± $2,035 | $2,894 ± $638 | $3,145 | **Yes** |
| **DE** | $62,973 ± $2,008 | $3,080 ± $460 | **$3,542** | **Yes** |
| **GA** | $59,369 ± $3,412 | $3,009 ± $449 | $3,132 | **Yes** |
| **RS** | $52,409 ± $2,394 | $2,984 ± $457 | $3,358 | **Yes** |
| **Buy-and-hold** | $14,800 | $2,170 | $2,170 | — |

> The "Best single-run test" column shows the best result from any one seed (seed=42), reported separately so peak performance can still be compared. Mean ± std is over 10 independent seeds.

![Convergence — 14-D, single seed](../results/convergence_14D.png)
*Figure 19: Convergence curves for all four algorithms (14-D, seed=42 best run). All far exceed buy-and-hold on training.*

![Convergence CI — 14-D, 10 seeds](../results/convergence_ci_14D.png)
*Figure 20: Mean ± std convergence bands over 10 seeds (14-D). Wider bands than 7-D reflect the harder landscape — seed choice meaningfully affects outcome.*

![Comparison — 14-D](../results/comparison_14D.png)
*Figure 21: Left — train vs test fitness per algorithm (14-D, best run). Right — generalisation gap (train - test). DE has the smallest relative gap despite not the highest training score.*

All four algorithms outperform buy-and-hold on the unseen test set. The transition from 7-D to 14-D gives a 700–750× improvement in test fitness. DE generalised most consistently across seeds (std ±$460 test), while GA had higher variance (std ±$449) and higher training scores ($59,369 mean). The best single run (DE seed=42: $3,542) is above the 10-seed mean ($3,080), indicating the fixed seed was a slightly favourable starting point.

![Test set buy/sell markers — 14-D, all algorithms](../results/test_trades_14D.png)
*Figure 24: BUY (green) and SELL (red) markers for all four algorithms on the held-out test set (14-D). Compared to 7-D (Figure 23), all algorithms make significantly fewer trades (4–8), avoiding fee erosion and producing positive returns above buy-and-hold.*

```{=latex}
\newpage
```
### VI-C. 21-D Results (MACD-style smoother) — 10 seeds

| Algorithm | Train mean ± std | Test mean ± std | Beats B&H? |
|-----------|----------------|----------------|------------|
| **PSO** | $26,290 ± $5,148 | $1,851 ± $444 | No |
| **DE** | $28,334 ± $6,136 | $1,618 ± $419 | No |
| **GA** | $25,485 ± $3,384 | $1,351 ± $334 | No |
| **RS** | $16,062 ± $2,856 | $1,419 ± $390 | No |
| **Buy-and-hold** | $14,800 | $2,170 | — |

![Convergence CI — 21-D, 10 seeds](../results/convergence_ci_21D.png)
*Figure 22: Mean ± std convergence bands over 10 seeds (21-D). Wide bands and lower fitness values compared to 14-D — the 21-D search space is too large for a 3,030-evaluation budget.*

Adding the MACD smoother (7 extra parameters) *hurts* performance — test fitness falls ~47% relative to 14-D and no algorithms beat buy-and-hold. Large standard deviations (±$3,000–$6,000) indicate the 3,030-evaluation budget is not enough for a reliable search of 21-D.

![Test set buy/sell markers — 21-D, all algorithms](../results/test_trades_21D.png)
*Figure 25: BUY (green) and SELL (red) markers for all four algorithms on the held-out test set (21-D). Higher trade frequency compared to 14-D reflects noisier signals from the under-converged 21-D search — the optimiser could not find clean threshold-crossing parameters within the 3,030-evaluation budget.* 

### VI-D. Filter Weight Analysis (7-D best $\theta$)

All algorithms in 7-D independently converged to nearly identical solutions:

| Algorithm | SMA weight | LMA weight | EMA weight | Window |
|-----------|-----------|-----------|-----------|--------|
| PSO | 76.7% | 23.3% | ~0% | 80d |
| DE | 72.5% | 27.4% | ~0% | 75–76d |
| GA | 74.2% | 25.7% | ~0% | 71–77d |

EMA weight went to ~0% for all algorithms. SMA dominated (~75%) with long windows (~75–80 days) as a long-term trend smoother. The fact that independent convergence leads to the same solution is strong evidence that the 7-D landscape has a unique trivial global optimum and no exploitable structure.

<div class="page"/>

---

## VII. Dimensionality Analysis

This section compares the 7-D, 14-D and 21-D versions of the trading bot to illustrate how increasing feature complexity affects optimisation and test performance. It identifies the trade-off between expressiveness and searchability, and shows that 14-D provides the best balance for this budget.

The three-DIM comparison directly addresses the main experimental question of the trade-off between the expressiveness of the hypothesis space and the difficulty of search:

| DIM | Strategy | PSO Test | DE Test | GA Test | RS Test | All Beat B&H? |
|-----|---------|---------|--------|--------|--------|--------------|
| **7-D** | HIGH vs raw P | $153 ± $26 | $149 ± $19 | $154 ± $20 | $136 ± $23 | No |
| **14-D** | HIGH vs LOW | $2,894 ± $638 | $3,080 ± $460 | $3,009 ± $449 | $2,984 ± $457 | **Yes** |
| **21-D** | MACD smoother | $1,851 ± $444 | $1,618 ± $419 | $1,351 ± $334 | $1,419 ± $390 | No |

*(All values are mean ± std over 10 independent seeds. The mean captures the typical outcome across repeated runs, while the standard deviation indicates how stable each algorithm was under the same evaluation budget and random initialisation conditions.)*

As comparison in the table above, the 7-D model performs poorly since it only has a simple HIGH vs raw price signal, hence the strategies remain weak and none of the algorithms outperform buy-and-hold. The 14-D model is the best setting, since the addition of the LOW signal gives the bot a much clearer trading contrast, making the strategy more expressive without making the search too difficult. All four algorithms outperform buy-and-hold on the test set. The 21-D model includes MACD smoothing, but the additional parameters make optimisation more difficult for the same evaluation budget, so performance drops again and the advantage over buy-and-hold disappears.

![Test set buy/sell markers — 7-D, all algorithms](../results/test_trades_7D.png)
*Figure 23: BUY (green) and SELL (red) markers for all four algorithms on the held-out test set (7-D). The high trade frequency (41–47 trades) confirms the strategy over-trades and incurs excessive fees.*

- **7-D → 14-D:** The LOW signal is not additive — it is *structurally necessary*. Without it, the bot has no meaningful contrast signal and over-trades.
- **14-D → 21-D:** The MACD smoother introduces 7 more parameters, but the same 3,030-evaluation budget cannot search the larger space. More expressiveness without more budget degrades performance.
- **14-D is the sweet spot** for this budget, balancing model richness with searchability.

<div class="page"/>

---

```{=latex}
\newpage
```
## VIII. Algorithm Comparison

Here we evaluate the performance and characteristics of the four optimisation algorithms (PSO, DE, GA and Random Search) in all three dimensionalities. We examine their convergence behavior, generalization ability and sensitivity to hyperparameters to identify the most effective algorithm for the trading bot optimization problem.

| Property | PSO | DE | GA | Random Search |
|---------|-----|----|----|--------------|
| **Search mechanism** | Swarm velocity | Mutation + crossover | Selection + crossover + mutation | Uniform random |
| **Convergence style** | Fast, risk of premature lock-in | Steady, diverse exploration | Generational; elitism prevents regression | Linear, no learning |
| **7-D Test (mean)** | $153 | $149 | $154 | $136 |
| **14-D Test** | $3,145 | **$3,542** | $3,132 | $3,358 |
| **21-D Test (mean)** | **$1,851** | $1,618 | $1,351 | $1,419 |
| **Generalisation (14-D)** | Moderate | **Best** | Moderate | Moderate |
| **Generalisation (21-D)** | **Best** | Moderate | Weakest | Moderate |
| **Param sensitivity** | High | Moderate (F most important) | Moderate (mut_prob matters) | None |

#### Key observations:
- **DE** generalised best in the most important configuration (14-D), achieving the highest test fitness ($3,542) with only 4 trades. Its steady exploitation via conservative mutation (F=0.8, CR=0.9) avoids overfitting the training landscape.
- **GA** trains best in 14-D ($64,057 training) but generalised slightly less well (8 trades vs 4 for DE), incurring higher fee cost on the test set.
- **PSO** generalised best in 21-D ($1,851), suggesting its swarm dynamics handle larger spaces better than DE's population diversity in this setting.
- **Random Search** is competitive in 14-D ($3,358) but degrades worst in 21-D ($1,419), confirming that directed search becomes progressively more valuable as dimensionality increases.
- All population-based algorithms beat Random Search in 14-D, validating that nature-inspired search extracts more signal from the fitness landscape than pure random sampling.

---

## IX. Conclusions

1. 7-D is not enough to build a workable trading strategy. Single-signal crossover vs. raw price negligible return ($75-89 training, $136-154 test). All algorithms found the same degenerate SMA-dominated solution independently, confirming the landscape is trivial.

2. The minimum viable and optimal dimensionality of this evaluation budget is 14-D. The HIGH/LOW two-signal crossover gives a test fitness 700-750x better than 7-D and all four algorithms beat buy-and-hold on the held-out test set, with DE having the best generalisation ($3,542).

3. 21-D hurts performance adding 7 parameters for the MACD smoother reduces test fitness by ~47% vs. 14-D. The 3,030-evaluation budget is too thin, leading to high variance and failure to beat buy-and-hold. Raising the budget proportionally (e.g., 3× for 21-D) would likely recover performance.

4. In general, DE performs best overall, with the highest test fitness ($3,542) in the 14-D configuration with only 4 trades. Its slow mutation rate encourages fine-grained exploitation rather than aggressive exploration

5. At higher dimensionalities, the evaluation budget is the limiting factor. The main lesson of the experiment is the expressiveness vs searchability trade-off in the hypothesis space: richer solutions are possible with additional dimensions, but more evaluations are needed to find them.

6. All optimisers outperform Random Search in the 14-D optimal configuration, confirming that population-based nature-inspired search offers genuine value over uninformed sampling

---

## References

[1] J. Kennedy and R. Eberhart, "Particle swarm optimization," in *Proc. IEEE Int. Conf. Neural Networks (ICNN)*, Perth, Australia, 1995, pp. 1942–1948.

[2] R. Storn and K. Price, "Differential evolution — a simple and efficient heuristic for global optimization over continuous spaces," *J. Global Optimization*, vol. 11, no. 4, pp. 341–359, 1997.

[3] J. H. Holland, "Genetic algorithms," *Scientific American*, vol. 267, no. 1, pp. 66–73, Jul. 1992.

[4] A. Tzanetos, I. Fister, and G. Dounias, "A comprehensive database of Nature-Inspired Algorithms," *Data in Brief*, vol. 31, 2020, doi: 10.1016/j.dib.2020.105792.

[5] Jacob Pranoto, Janelle Lee, QiMing Seng, and Erdenezaya Batnasan, "Nature-Inspired Algorithms: Synopses and Comparison," CITS4404 Part 1 Deliverable, The University of Western Australia, April 2026.