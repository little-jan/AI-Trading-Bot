"""
JACOB — Genetic Algorithm Tuning
==================================
Run this from the Part2/ directory:
    python jacob_ga.py

PREREQUISITE:
  - Jacob must have run jacob_data.py  (data/train.npy must exist)
  - You must have implemented GA in optimizers/ga.py  <-- START THERE

YOUR TASKS:
  1. Implement GA in optimizers/ga.py  <-- START HERE
       Three methods to write: _tournament(), _crossover(), _mutate()
       Then the main optimise() method.
       Follow the pseudocode in each docstring.
  2. Load data/train.npy as the price series
  3. Define a fitness function that calls bot.backtest.fitness(P, theta)
  4. Run GA with different combinations of pop_size, cx_prob, mut_prob
  5. Plot convergence curves for each setting
  6. Save results:
       results/ga_convergence.png
       results/ga_results.csv
       results/ga_best_theta.npy    <- Zaya will load this in main.ipynb

PARAMETERS TO EXPLORE:
    pop_size  (population size)     : try 20, 30, 50
    cx_prob   (crossover prob)      : try 0.7, 0.9
    mut_prob  (per-gene mutation)   : try 0.05, 0.1, 0.2

Keep N_GEN=100 and SEED=42 constant so results are comparable.
Equal eval budget to PSO/DE: pop_size * (n_gen + 1) = 30 * 101 = 3,030

REPORT NOTES:
  - Which setting converged fastest? Which reached the highest fitness?
  - Did GA beat buy-and-hold?
  - How does GA convergence compare to PSO and DE?
  - Did high mut_prob help or hurt? What about cx_prob?
"""

import os
import sys
import csv
import numpy as np
import matplotlib.pyplot as plt
from itertools import product

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from optimizers.ga import GA
from bot.signals   import BOUNDS, decode_theta
from bot.backtest  import fitness, buy_and_hold

os.makedirs('results', exist_ok=True)

N_GEN = 100
SEED  = 42

# ── Step 1: edit these to try different combinations ─────────────────────────
PARAM_GRID = {
    'pop_size': [20, 30, 50],       # population size     — try 20, 30, 50
    'cx_prob':  [0.7, 0.9],         # crossover prob      — try 0.7, 0.9
    'mut_prob': [0.05, 0.1, 0.2],   # per-gene mutation   — try 0.05, 0.1, 0.2
}
# ─────────────────────────────────────────────────────────────────────────────


# ── Step 2: load training data ───────────────────────────────────────────────
def load_data():
    path = 'data/train.npy'
    if not os.path.exists(path):
        print("ERROR: data/train.npy not found. Run jacob_data.py first.")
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


# ── Step 4: run GA for every combination in PARAM_GRID ──────────────────────
def run_grid(fit_fn):
    keys   = list(PARAM_GRID.keys())
    combos = list(product(*PARAM_GRID.values()))
    print(f"Running {len(combos)} GA configurations ({N_GEN} generations each)...\n")

    results = []
    for i, combo in enumerate(combos, 1):
        params = dict(zip(keys, combo))
        label  = (f"pop={params['pop_size']}  cx={params['cx_prob']}  "
                  f"mut={params['mut_prob']}")
        print(f"  [{i}/{len(combos)}]  {label} ...", end=' ', flush=True)

        ga = GA(
            fit_fn, BOUNDS,
            pop_size=params['pop_size'],
            n_gen=N_GEN,
            cx_prob=params['cx_prob'],
            mut_prob=params['mut_prob'],
            seed=SEED,
        )
        best_theta, best_fit, history = ga.optimise()
        print(f"${best_fit:,.2f}")

        results.append({
            'label':        label,
            'params':       params,
            'best_fitness': best_fit,
            'best_theta':   best_theta,
            'history':      history,
            'n_evals':      ga.n_evals,
        })
    return results


# ── Step 5: plot convergence curves ─────────────────────────────────────────
def plot_convergence(results, bah):
    fig, ax = plt.subplots(figsize=(11, 5))
    for r in sorted(results, key=lambda x: x['best_fitness'], reverse=True):
        evals = np.linspace(0, r['n_evals'], len(r['history']))
        ax.plot(evals, r['history'], linewidth=1.5,
                label=f"{r['label']}  (${r['best_fitness']:,.0f})")
    ax.axhline(bah, color='grey', linestyle='--', linewidth=1,
               label=f'Buy-and-hold (${bah:,.0f})')
    ax.set(title='GA — Convergence Curves (Training Data)',
           xlabel='Fitness Evaluations', ylabel='Best Fitness (USD)')
    ax.legend(fontsize=8, loc='lower right')
    ax.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig('results/ga_convergence.png', bbox_inches='tight')
    plt.close()
    print("\nSaved: results/ga_convergence.png")


# ── Step 6: save results and best theta ─────────────────────────────────────
def save_results(results):
    ranked = sorted(results, key=lambda x: x['best_fitness'], reverse=True)

    with open('results/ga_results.csv', 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['rank', 'pop_size', 'cx_prob', 'mut_prob',
                         'best_fitness_usd', 'n_evals'])
        for rank, r in enumerate(ranked, 1):
            writer.writerow([rank,
                             r['params']['pop_size'], r['params']['cx_prob'],
                             r['params']['mut_prob'],
                             f"{r['best_fitness']:.2f}", r['n_evals']])
    print("Saved: results/ga_results.csv")

    best = ranked[0]
    np.save('results/ga_best_theta.npy', best['best_theta'])
    with open('results/ga_best_fitness.txt', 'w') as f:
        f.write(f"{best['best_fitness']:.4f}\n")
    print("Saved: results/ga_best_theta.npy")
    return best


def print_summary(results, best, bah):
    ranked = sorted(results, key=lambda x: x['best_fitness'], reverse=True)
    print("\n=== GA Results (ranked) ===")
    print(f"  {'Rank':<5} {'Pop':<6} {'cx_prob':<9} {'mut_prob':<10} {'Best Fitness':>14}")
    print("  " + "-" * 50)
    for rank, r in enumerate(ranked, 1):
        star = " <- BEST" if rank == 1 else ""
        print(f"  {rank:<5} {r['params']['pop_size']:<6} {r['params']['cx_prob']:<9} "
              f"{r['params']['mut_prob']:<10} ${r['best_fitness']:>13,.2f}{star}")
    print(f"\n  Buy-and-hold: ${bah:,.2f}")

    print("\n=== Best theta — filter weights ===")
    p = decode_theta(best['best_theta'])
    n = len(best['best_theta'])

    if n == 7:
        tw = p['w1'] + p['w2'] + p['w3']
        d1, d2, d3 = int(round(p['d1'])), int(round(p['d2'])), int(round(p['d3']))
        print(f"  HIGH: SMA({d1}) {p['w1']/tw:.2f}  "
              f"LMA({d2}) {p['w2']/tw:.2f}  "
              f"EMA({d3},a={p['alpha']:.2f}) {p['w3']/tw:.2f}")
        print("  (7-D: HIGH signal crossed against raw price)")

    elif n == 14:
        tw_h = p['w1'] + p['w2'] + p['w3']
        tw_l = p['w4'] + p['w5'] + p['w6']
        d1, d2, d3 = int(round(p['d1'])), int(round(p['d2'])), int(round(p['d3']))
        d4, d5, d6 = int(round(p['d4'])), int(round(p['d5'])), int(round(p['d6']))
        print(f"  HIGH: SMA({d1}) {p['w1']/tw_h:.2f}  "
              f"LMA({d2}) {p['w2']/tw_h:.2f}  "
              f"EMA({d3},a={p['alpha']:.2f}) {p['w3']/tw_h:.2f}")
        print(f"  LOW:  SMA({d4}) {p['w4']/tw_l:.2f}  "
              f"LMA({d5}) {p['w5']/tw_l:.2f}  "
              f"EMA({d6},b={p['beta']:.2f}) {p['w6']/tw_l:.2f}")

    elif n == 21:
        tw_h = p['w1'] + p['w2'] + p['w3']
        tw_l = p['w4'] + p['w5'] + p['w6']
        tw_s = p['w7'] + p['w8'] + p['w9']
        d1, d2, d3 = int(round(p['d1'])), int(round(p['d2'])), int(round(p['d3']))
        d4, d5, d6 = int(round(p['d4'])), int(round(p['d5'])), int(round(p['d6']))
        d7, d8, d9 = int(round(p['d7'])), int(round(p['d8'])), int(round(p['d9']))
        print(f"  HIGH:     SMA({d1}) {p['w1']/tw_h:.2f}  "
              f"LMA({d2}) {p['w2']/tw_h:.2f}  "
              f"EMA({d3},a={p['alpha']:.2f}) {p['w3']/tw_h:.2f}")
        print(f"  LOW:      SMA({d4}) {p['w4']/tw_l:.2f}  "
              f"LMA({d5}) {p['w5']/tw_l:.2f}  "
              f"EMA({d6},b={p['beta']:.2f}) {p['w6']/tw_l:.2f}")
        print(f"  SMOOTHER: SMA({d7}) {p['w7']/tw_s:.2f}  "
              f"LMA({d8}) {p['w8']/tw_s:.2f}  "
              f"EMA({d9},g={p['gamma']:.2f}) {p['w9']/tw_s:.2f}")

    print("\n  -> Copy these findings into your report section on GA.")


if __name__ == '__main__':
    P       = load_data()
    bah     = buy_and_hold(P)
    fit_fn  = make_fitness(P)
    results = run_grid(fit_fn)
    plot_convergence(results, bah)
    best    = save_results(results)
    print_summary(results, best, bah)
