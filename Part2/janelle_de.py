"""
JANELLE — Differential Evolution Tuning
=========================================
Run this from the Part2/ directory:
    python janelle_de.py

PREREQUISITE:
  - Jacob must have run jacob_data.py  (data/train.npy must exist)
  - You must have implemented DE.optimise() in optimizers/de.py  <-- START THERE

YOUR TASKS:
  1. Implement DE.optimise() in optimizers/de.py  <-- START HERE
       The class and __init__ are already set up.
       You only need to write the optimise() method body.
       Follow the pseudocode in the docstring (DE/rand/1/bin).
  2. Load data/train.npy as the price series
  3. Define a fitness function that calls bot.backtest.fitness(P, theta)
  4. Run DE with different combinations of F, CR, and population_size
  5. Plot convergence curves for each setting
  6. Save results:
       results/de_convergence.png
       results/de_results.csv
       results/de_best_theta.npy    <- Zaya will load this in main.ipynb

PARAMETERS TO EXPLORE:
    F  (mutation factor)   : try 0.4, 0.6, 0.8, 1.0
    CR (crossover rate)    : try 0.5, 0.7, 0.9
    population_size        : try 20, 30, 50

Keep MAX_ITER=100 and SEED=42 constant so results are comparable.

REPORT NOTES:
  - Which setting converged fastest? Which reached the highest fitness?
  - Did any setting beat buy-and-hold?
  - What do the optimal filter weights tell us about which filter DE preferred?
"""

import os
import sys
import csv
import numpy as np
import matplotlib.pyplot as plt
from itertools import product

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from optimizers.de import DE
from bot.signals   import BOUNDS_7, decode_theta, DIM
from bot.backtest  import fitness, buy_and_hold

os.makedirs('results', exist_ok=True)

MAX_ITER = 100
SEED     = 42
# for experiment
DIM = 7
BOUNDS = BOUNDS_7
# ── Step 1: edit these to try different combinations ─────────────────────────
PARAM_GRID = {
    'F':               [0.4, 0.6, 0.8, 1.0],   # mutation factor     — try 0.4, 0.6, 0.8, 1.0
    'CR':              [0.5, 0.7, 0.9],         # crossover rate      — try 0.5, 0.7, 0.9
    'population_size': [20, 30, 50],            # population size     — try 20, 30, 50
}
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


# ── Step 4: run DE for every combination in PARAM_GRID ──────────────────────
def run_grid(fit_fn):
    keys   = list(PARAM_GRID.keys())
    combos = list(product(*PARAM_GRID.values()))
    print(f"Running {len(combos)} DE configurations ({MAX_ITER} generations each)...\n")

    results = []
    for i, combo in enumerate(combos, 1):
        params = dict(zip(keys, combo))
        label  = f"F={params['F']}  CR={params['CR']}  pop={params['population_size']}"
        print(f"  [{i}/{len(combos)}]  {label} ...", end=' ', flush=True)

        de = DE(
            fit_fn, BOUNDS,
            population_size=params['population_size'],
            max_iter=MAX_ITER,
            F=params['F'],
            CR=params['CR'],
            seed=SEED,
        )
        best_theta, best_fit, history = de.optimise()
        print(f"${best_fit:,.2f}")

        results.append({
            'label':        label,
            'params':       params,
            'best_fitness': best_fit,
            'best_theta':   best_theta,
            'history':      history,
            'n_evals':      de.n_evals,
        })
    return results


# ── Step 5: plot convergence curves ─────────────────────────────────────────
def plot_convergence(results, bah):
    fig, ax = plt.subplots(figsize=(11, 9))
    for r in sorted(results, key=lambda x: x['best_fitness'], reverse=True):
        evals = np.linspace(0, r['n_evals'], len(r['history']))
        ax.plot(evals, r['history'], linewidth=1.5,
                label=f"{r['label']}  (${r['best_fitness']:,.0f})")
    ax.axhline(bah, color='grey', linestyle='--', linewidth=1,
               label=f'Buy-and-hold (${bah:,.0f})')
    ax.set(title=f'DE — Convergence Curves (Training Data, {DIM}-D)',
           xlabel='Fitness Evaluations', ylabel='Best Fitness (USD)')
    plt.legend(bbox_to_anchor=(1.00625 , 0.5), loc='center left')
    ax.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(f'results/de_convergence_{DIM}D.png', bbox_inches='tight')
    plt.close()
    print(f"\nSaved: results/de_convergence_{DIM}D.png")


# ── Step 6: save results and best theta ─────────────────────────────────────
def save_results(results):
    ranked = sorted(results, key=lambda x: x['best_fitness'], reverse=True)

    with open(f'results/de_results_{DIM}D.csv', 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['rank', 'F', 'CR', 'population_size',
                         'best_fitness_usd', 'n_evals'])
        for rank, r in enumerate(ranked, 1):
            writer.writerow([rank,
                             r['params']['F'], r['params']['CR'],
                             r['params']['population_size'],
                             f"{r['best_fitness']:.2f}", r['n_evals']])
    print(f"Saved: results/de_results_{DIM}D.csv")

    best = ranked[0]
    np.save(f'results/de_best_theta_{DIM}D.npy', best['best_theta'])
    with open(f'results/de_best_fitness_{DIM}D.txt', 'w') as f:
        f.write(f"{best['best_fitness']:.4f}\n")
    print(f"Saved: results/de_best_theta_{DIM}D.npy")
    return best


def _print_theta(theta):
    p   = decode_theta(theta)
    dim = len(theta)
    def row(label, w1, w2, w3, d1, d2, d3, alpha):
        tw = w1 + w2 + w3
        d1,d2,d3 = int(round(d1)), int(round(d2)), int(round(d3))
        print(f"  {label}: SMA({d1}) {w1/tw:.2f}  "
              f"LMA({d2}) {w2/tw:.2f}  "
              f"EMA({d3},a={alpha:.2f}) {w3/tw:.2f}")
    if dim == 7:
        row('HIGH', p['w1'],p['w2'],p['w3'], p['d1'],p['d2'],p['d3'], p['alpha'])
        print("  (HIGH crossed against raw price P)")
    elif dim == 14:
        row('HIGH', p['w1'],p['w2'],p['w3'], p['d1'],p['d2'],p['d3'], p['alpha'])
        row('LOW ', p['w4'],p['w5'],p['w6'], p['d4'],p['d5'],p['d6'], p['beta'])
    elif dim == 21:
        row('HIGH    ', p['w1'],p['w2'],p['w3'], p['d1'],p['d2'],p['d3'], p['alpha'])
        row('LOW     ', p['w4'],p['w5'],p['w6'], p['d4'],p['d5'],p['d6'], p['beta'])
        row('SMOOTHER', p['w7'],p['w8'],p['w9'], p['d7'],p['d8'],p['d9'], p['gamma'])
        print("  (MACD-style: D=HIGH-LOW crossed against SMOOTHER)")


def print_summary(results, best, bah):
    ranked = sorted(results, key=lambda x: x['best_fitness'], reverse=True)
    print("\n=== DE Results (ranked) ===")
    print(f"  {'Rank':<5} {'F':<6} {'CR':<6} {'Pop':<6} {'Best Fitness':>14}")
    print("  " + "-" * 42)
    for rank, r in enumerate(ranked, 1):
        star = " <- BEST" if rank == 1 else ""
        print(f"  {rank:<5} {r['params']['F']:<6} {r['params']['CR']:<6} "
              f"{r['params']['population_size']:<6} ${r['best_fitness']:>13,.2f}{star}")
    print(f"\n  Buy-and-hold: ${bah:,.2f}")

    print("\n=== Best theta — filter weights ===")
    _print_theta(best['best_theta'])
    print("\n  -> Copy these findings into your report section on DE.")


if __name__ == '__main__':
    P       = load_data()
    bah     = buy_and_hold(P)
    fit_fn  = make_fitness(P)
    results = run_grid(fit_fn)
    plot_convergence(results, bah)
    best    = save_results(results)
    print_summary(results, best, bah)
