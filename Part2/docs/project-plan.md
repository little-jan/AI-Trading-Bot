# Part 2 — Project Plan & Task Ownership

**Deadline:** Sunday 25 May 2026, 11:59pm AWST
**Team:** Jacob · Janelle · QiMing · Zaya

---

## Task Ownership at a Glance

| Owner | File(s) to implement | Depends on |
|-------|----------------------|------------|
| **Jacob** | `jacob_data.py` | — (start first) |
| **Janelle** | `optimizers/de.py` + `janelle_de.py` | Jacob |
| **QiMing** | `optimizers/pso.py` + `qiming_pso.py` | Jacob |
| **Zaya** | `bot/filters.py` + `bot/signals.py` + `bot/backtest.py` + `main.ipynb` | Jacob, Janelle, QiMing |

**Dependency order:**
```
Jacob  ──>  Janelle  ──┐
       └──> QiMing   ──┤──> Zaya (main.ipynb)
```

---

## Jacob — Data Acquisition & Preprocessing

**Script:** `Part2/jacob_data.py`
**Run:** `python jacob_data.py` (from `Part2/`)

### Implement these functions

| Function | What it does |
|----------|-------------|
| `fetch_yfinance()` | Download BTC-USD daily history from Yahoo Finance via `yfinance` |
| `validate(df)` | Print row count, date range, price range, flag any NaN rows |
| `split_and_save(df)` | Split pre-/post-2020, save `data/train.npy` + `data/test.npy` |
| `plot_series(...)` | Two-panel price chart (linear + log scale), save to `results/` |

### Outputs the whole team needs

```
data/train.npy          pre-2020 close prices  (optimisers train on this)
data/test.npy           2020+   close prices   (held-out — final eval only)
data/train_dates.npy    aligned date strings
data/test_dates.npy     aligned date strings
results/price_series.png
```

### Setup
```bash
pip install yfinance pandas matplotlib numpy
```

### Tasks
- [ ] Implement all four functions in `jacob_data.py`
- [ ] Run the script and confirm output files are created
- [ ] Post in group chat: "data is ready" so Janelle and QiMing can start

---

## Janelle — Differential Evolution

**Algorithm file:** `Part2/optimizers/de.py`
**Tuning script:** `Part2/janelle_de.py`
**Run:** `python janelle_de.py` (from `Part2/`)

### Implement

**`DE.optimise()` in `optimizers/de.py`** — DE/rand/1/bin (Storn & Price 1997):

```
for each generation:
    for each target x_i:
        pick 3 distinct random members a, b, c  (none == i)
        mutant = clip(a + F*(b - c),  lb, ub)
        trial  = binomial crossover(mutant, x_i, CR)
        if fitness(trial) >= fitness(x_i):  replace x_i
```

Return `(best_theta, best_fitness, history)`.

### Tune in `janelle_de.py`

| Parameter | Values to try |
|-----------|--------------|
| `F` (mutation factor) | 0.4, 0.6, 0.8, 1.0 |
| `CR` (crossover rate) | 0.5, 0.7, 0.9 |
| `population_size` | 20, 30, 50 |

Keep `MAX_ITER=100`, `SEED=42` constant for fair comparison.

### Outputs Zaya needs

```
results/de_best_theta.npy      best 14-D parameter vector
results/de_best_fitness.txt    corresponding fitness value
results/de_convergence.png     convergence curves
results/de_results.csv         ranked meta-parameter table
```

### Tasks
- [ ] Implement `DE.optimise()` in `optimizers/de.py`
- [ ] Complete the tuning script `janelle_de.py`
- [ ] Run and confirm `results/de_best_theta.npy` is saved
- [ ] Note best meta-parameters and key findings for the report

---

## QiMing — Particle Swarm Optimisation

**Algorithm file:** `Part2/optimizers/pso.py`
**Tuning script:** `Part2/qiming_pso.py`
**Run:** `python qiming_pso.py` (from `Part2/`)

### Implement

**`PSO.optimise()` in `optimizers/pso.py`** — canonical PSO (Kennedy & Eberhart 1995):

```
initialise positions uniformly in [lb, ub]
initialise velocities = 0
for each iteration:
    v = w*v + c1*r1*(pbest - x) + c2*r2*(gbest - x)
    x = clip(x + v,  lb, ub)
    update personal best and global best
```

Return `(best_theta, best_fitness, history)`.

### Tune in `qiming_pso.py`

| Parameter | Values to try |
|-----------|--------------|
| `w` (inertia) | 0.4, 0.6, 0.7, 0.9 |
| `c1` (cognitive) | 1.0, 1.5, 2.0 |
| `c2` (social) | 1.0, 1.5, 2.0 |
| `n_particles` | 20, 30, 50 |

Keep `MAX_ITER=100`, `SEED=42` constant for fair comparison.

### Outputs Zaya needs

```
results/pso_best_theta.npy     best 14-D parameter vector
results/pso_best_fitness.txt   corresponding fitness value
results/pso_convergence.png    convergence curves
results/pso_results.csv        ranked meta-parameter table
```

### Tasks
- [ ] Implement `PSO.optimise()` in `optimizers/pso.py`
- [ ] Complete the tuning script `qiming_pso.py`
- [ ] Run and confirm `results/pso_best_theta.npy` is saved
- [ ] Note best meta-parameters and key findings for the report

---

## Zaya — Bot Core + Integration

**Bot modules:** `Part2/bot/filters.py`, `bot/signals.py`, `bot/backtest.py`
**Notebook:** `Part2/main.ipynb`

### Implement bot core (can start immediately — no dependency on Jacob)

**`bot/filters.py`** — spec Section 2.1, equations 2–5

| Function | Spec equation |
|----------|--------------|
| `pad(P, N)` | mirror-flip padding described in text |
| `wma(P, N, kernel)` | eq. 3 — `np.convolve(pad(P,N), kernel, 'valid')` |
| `sma_kernel(N)` | eq. 2 — flat boxcar |
| `lma_kernel(N)` | eq. 4 — triangular |
| `ema_kernel(N, alpha)` | eq. 5 — exponential decay, normalised |

**`bot/signals.py`** — spec Section 2.2–2.3, equations 6–7

| Function | Spec equation |
|----------|--------------|
| `decode_theta(theta)` | unpack 14-D vector into named dict |
| `composite_signal(...)` | eq. 7 — weighted sum of SMA/LMA/EMA |
| `crossover_signals(high, low)` | eq. 6 — K=[0.5,-0.5] causal difference |
| `build_signals(P, theta)` | full pipeline: theta -> signals |

**`bot/backtest.py`** — spec Section 3 "Evaluation of Bots"

| Function | Spec rule |
|----------|----------|
| `backtest(P, signals)` | $1000 start, 3% fee, force-sell at end |
| `fitness(P, theta)` | calls build_signals + backtest, returns final cash |
| `buy_and_hold(P)` | buy at P[0], sell at P[-1], 3% fee each side |

### Integrate in `main.ipynb` (after Jacob, Janelle, QiMing are done)

| Section | TODO |
|---------|------|
| §1 Load data | load `.npy` files, print stats |
| §2 Filter demo | plot SMA/LMA/EMA on training data |
| §3 Signal demo | demo bot with manual theta, plot trades |
| §4 Setup | fitness wrapper, eval budget |
| §5 PSO | load `results/pso_best_theta.npy` or re-run |
| §6 DE | load `results/de_best_theta.npy` or re-run |
| §7 Baseline | run `RandomSearch` (already implemented) |
| §8 Convergence | plot all three curves on same axes |
| §9 Inspect theta | decode and interpret best parameter vectors |
| §10 Test set | **run ONCE at the very end** |
| §11 Summary | print + save `results/summary.csv` |

### Tasks
- [ ] Implement `bot/filters.py` (start here — independent)
- [ ] Implement `bot/signals.py`
- [ ] Implement `bot/backtest.py`
- [ ] Test all three modules with a quick sanity check before integration
- [ ] Complete all TODO cells in `main.ipynb` once teammates are done
- [ ] Run §10 (test set) once — lock results
- [ ] Export all plots and `summary.csv` for the report

---

## Shared Timeline

| When | Milestone |
|------|-----------|
| ASAP | Jacob: data ready (`data/train.npy` exists) |
| ASAP | Zaya: `bot/filters.py` working (independent of data) |
| ~1 week before deadline | Janelle + QiMing: first full optimiser run on real data |
| ~3–4 days before deadline | All tuning done; Zaya integrates in `main.ipynb` |
| ~2 days before deadline | §10 test cell run once; results locked |
| ~1 day before deadline | Report written, video recorded |
| **25 May, 11:59pm AWST** | **Submission** |

---

## Ground Rules (from spec)

- All bot and optimiser code written by us — no external bot libraries
- No ML models in the strategy — WMA crossover signals only
- No external optimisation libraries — PSO and DE implemented by us
- `SEED=42`, `MAX_ITER=100` fixed across all algorithm runs for fair comparison
- Never use `data/test.npy` until the final `main.ipynb` §10 run
