'''
Algorithm Meta-Parameter Tuning
-------------------------------

Purpose
- Compare convergence when total fitness evaluations are kept roughly constant
  but population size vs. iteration count changes.

Budget
- Fitness evaluations are computed as:
    n_evals = population_size * (max_iter + 1)
- Budgets used in this script:
    10x300, 50x60, 100x30

'''

import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath('__file__')))

import numpy as np
import matplotlib.pyplot as plt
import csv

from bot.signals    import BOUNDS
from bot.backtest   import fitness, buy_and_hold
from optimizers.pso import PSO
from optimizers.de  import DE

SEED = 42

# ── Step 1: edit these to try different combinations ─────────────────────────
BUDGETS = [
    (10, 300),
    (50, 60),
    (100, 30),
]

PSO_W = [0.4, 0.6, 0.7, 0.9]
PSO_C1 = 1.5
PSO_C2 = 1.5

DE_FS = [0.4, 0.6, 0.8, 1.0]
DE_CR = 0.7
# ─────────────────────────────────────────────────────────────────────────────


# ── Step 2: load training data ───────────────────────────────────────────────
def load_data():
    path = 'data/train.npy'
    if not os.path.exists(path):
        print("ERROR: data/train.npy not found. Ask Jacob to run jacob_data.py first.")
        sys.exit(1)
    P = np.load(path)
    print(f"Loaded {len(P):,} training prices.")
    print(f"Buy-and-hold baseline: ${buy_and_hold(P):,.2f}\n")
    return P


# ── Step 3: define fitness function ─────────────────────────────────────────
def make_fitness(P):
    def fit(theta):
        return fitness(P, theta)
    return fit


# ── Step 4: run PSO with the different permutations ─────────────────────
def run_pso_budget(fit_fn, n_particles, max_iter):
    results = []
    for w in PSO_W:
        pso = PSO(fit_fn, BOUNDS, n_particles=n_particles, max_iter=max_iter,
                  w=w, c1=PSO_C1, c2=PSO_C2, seed=SEED)
        best_theta, best_fit, history = pso.optimise()
        results.append({
            "label": f"PSO w={w} n={n_particles} it={max_iter}",
            "w": w,
            "n_particles": n_particles,
            "max_iter": max_iter,
            "best_fitness": best_fit,
            "history": history,
            "n_evals": pso.n_evals,
        })
    return results


# ── Step 5: run PSO with the different permutations ─────────────────────
def run_de_budget(fit_fn, population_size, max_iter):
    results = []
    for F in DE_FS:
        de = DE(fit_fn, BOUNDS, population_size=population_size, max_iter=max_iter,
                F=F, CR=DE_CR, seed=SEED)
        best_theta, best_fit, history = de.optimise()
        results.append({
            "label": f"DE F={F} pop={population_size} gen={max_iter}",
            "F": F,
            "population_size": population_size,
            "max_iter": max_iter,
            "best_fitness": best_fit,
            "history": history,
            "n_evals": de.n_evals,
        })
    return results


# ── Step 5: plot convergence curves ─────────────────────────────────────────
def plot_curves(results, title, out_path, bah):
    fig, ax = plt.subplots(figsize=(11, 5))
    for r in sorted(results, key=lambda x: x["best_fitness"], reverse=True):
        evals = np.linspace(0, r["n_evals"], len(r["history"]))
        ax.plot(evals, r["history"], linewidth=1.4, label=r["label"])
    ax.axhline(bah, color="grey", linestyle="--", linewidth=1,
               label=f"Buy-and-hold (${bah:,.0f})")
    ax.set(title=title, xlabel="Fitness Evaluations", ylabel="Best Fitness (USD)")
    ax.legend(fontsize=7, loc="lower right")
    ax.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(out_path, bbox_inches="tight")
    plt.close()


if __name__ == '__main__':
    P = load_data()
    bah = buy_and_hold(P)
    fit_fn = make_fitness(P)

    all_pso = []
    all_de = []

    for n, iters in BUDGETS:
        all_pso += run_pso_budget(fit_fn, n_particles=n, max_iter=iters)
        all_de  += run_de_budget(fit_fn, population_size=n, max_iter=iters)

    plot_curves(all_pso, "PSO Budget-Matched Convergence", "results/pso_budget.png", bah)
    plot_curves(all_de,  "DE Budget-Matched Convergence",  "results/de_budget.png",  bah)

    with open("results/pso_budget.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["w", "n_particles", "max_iter", "best_fitness", "n_evals"])
        for r in all_pso:
            w.writerow([r["w"], r["n_particles"], r["max_iter"], f"{r['best_fitness']:.2f}", r["n_evals"]])

    with open("results/de_budget.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["F", "population_size", "max_iter", "best_fitness", "n_evals"])
        for r in all_de:
            w.writerow([r["F"], r["population_size"], r["max_iter"], f"{r['best_fitness']:.2f}", r["n_evals"]])