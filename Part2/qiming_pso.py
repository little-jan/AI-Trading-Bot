"""
QIMING — Particle Swarm Optimisation Tuning
=============================================
Run this from the Part2/ directory:
    python qiming_pso.py

PREREQUISITE:
  - Jacob must have run jacob_data.py  (data/train.npy must exist)
  - You must have implemented PSO.optimise() in optimizers/pso.py  <-- START THERE

YOUR TASKS:
  1. Implement PSO.optimise() in optimizers/pso.py  <-- START HERE
       The class and __init__ are already set up.
       You only need to write the optimise() method body.
       Follow the pseudocode in the docstring (canonical PSO).
  2. Load data/train.npy as the price series
  3. Define a fitness function that calls bot.backtest.fitness(P, theta)
  4. Run PSO with different combinations of w, c1, c2, and n_particles
  5. Plot convergence curves for each setting
  6. Save results:
       results/pso_convergence.png
       results/pso_results.csv
       results/pso_best_theta.npy    <- Zaya will load this in main.ipynb

PARAMETERS TO EXPLORE:
    w  (inertia weight)        : try 0.4, 0.6, 0.7, 0.9
    c1 (cognitive coefficient) : try 1.0, 1.5, 2.0
    c2 (social coefficient)    : try 1.0, 1.5, 2.0
    n_particles                : try 20, 30, 50

Keep MAX_ITER=100 and SEED=42 constant so results are comparable.

REPORT NOTES:
  - Which setting converged fastest? Which reached the highest fitness?
  - Did any setting beat buy-and-hold?
  - How does PSO convergence behaviour differ from DE's?
  - What do the optimal filter weights tell us about which filter PSO preferred?
"""

import os
import sys
import csv
import numpy as np
import matplotlib.pyplot as plt
from itertools import product

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from optimizers.pso import PSO
from bot.signals    import BOUNDS, decode_theta
from bot.backtest   import fitness, buy_and_hold

os.makedirs('results', exist_ok=True)

MAX_ITER = 100
SEED     = 42

# ── Step 1: edit these to try different combinations ─────────────────────────
PARAM_GRID = {
    'w':           [0.5, 0.7],   # inertia weight       — try 0.4, 0.6, 0.7, 0.9
    'c1':          [1.5, 2.0],   # cognitive coefficient — try 1.0, 1.5, 2.0
    'c2':          [1.5, 2.0],   # social coefficient    — try 1.0, 1.5, 2.0
    'n_particles': [20, 30],     # swarm size            — try 20, 30, 50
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


# ── Step 4: run PSO for every combination in PARAM_GRID ─────────────────────
def run_grid(fit_fn):
    keys   = list(PARAM_GRID.keys())
    combos = list(product(*PARAM_GRID.values()))
    print(f"Running {len(combos)} PSO configurations ({MAX_ITER} iterations each)...\n")

    results = []
    for i, combo in enumerate(combos, 1):
        params = dict(zip(keys, combo))
        label  = (f"w={params['w']}  c1={params['c1']}  "
                  f"c2={params['c2']}  n={params['n_particles']}")
        print(f"  [{i}/{len(combos)}]  {label} ...", end=' ', flush=True)

        pso = PSO(
            fit_fn, BOUNDS,
            n_particles=params['n_particles'],
            max_iter=MAX_ITER,
            w=params['w'],
            c1=params['c1'],
            c2=params['c2'],
            seed=SEED,
        )
        best_theta, best_fit, history = pso.optimise()
        print(f"${best_fit:,.2f}")

        results.append({
            'label':        label,
            'params':       params,
            'best_fitness': best_fit,
            'best_theta':   best_theta,
            'history':      history,
            'n_evals':      pso.n_evals,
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
    ax.set(title='PSO — Convergence Curves (Training Data)',
           xlabel='Fitness Evaluations', ylabel='Best Fitness (USD)')
    ax.legend(fontsize=7, loc='lower right')
    ax.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig('results/pso_convergence.png', bbox_inches='tight')
    plt.close()
    print("\nSaved: results/pso_convergence.png")


# ── Step 6: save results and best theta ─────────────────────────────────────
def save_results(results):
    ranked = sorted(results, key=lambda x: x['best_fitness'], reverse=True)

    with open('results/pso_results.csv', 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['rank', 'w', 'c1', 'c2', 'n_particles',
                         'best_fitness_usd', 'n_evals'])
        for rank, r in enumerate(ranked, 1):
            writer.writerow([rank,
                             r['params']['w'], r['params']['c1'],
                             r['params']['c2'], r['params']['n_particles'],
                             f"{r['best_fitness']:.2f}", r['n_evals']])
    print("Saved: results/pso_results.csv")

    best = ranked[0]
    np.save('results/pso_best_theta.npy', best['best_theta'])
    with open('results/pso_best_fitness.txt', 'w') as f:
        f.write(f"{best['best_fitness']:.4f}\n")
    print("Saved: results/pso_best_theta.npy")
    return best


def print_summary(results, best, bah):
    ranked = sorted(results, key=lambda x: x['best_fitness'], reverse=True)
    print("\n=== PSO Results (ranked) ===")
    print(f"  {'Rank':<5} {'w':<6} {'c1':<6} {'c2':<6} {'n':<5} {'Best Fitness':>14}")
    print("  " + "-" * 48)
    for rank, r in enumerate(ranked, 1):
        star = " <- BEST" if rank == 1 else ""
        print(f"  {rank:<5} {r['params']['w']:<6} {r['params']['c1']:<6} "
              f"{r['params']['c2']:<6} {r['params']['n_particles']:<5} "
              f"${r['best_fitness']:>13,.2f}{star}")
    print(f"\n  Buy-and-hold: ${bah:,.2f}")

    print("\n=== Best theta — filter weights ===")
    p = decode_theta(best['best_theta'])
    if 'alpha' in p:
        # 14-D
        tw_h = p['w1'] + p['w2'] + p['w3']
        tw_l = p['w4'] + p['w5'] + p['w6']
        d1,d2,d3 = int(round(p['d1'])), int(round(p['d2'])), int(round(p['d3']))
        d4,d5,d6 = int(round(p['d4'])), int(round(p['d5'])), int(round(p['d6']))
        print(f"  HIGH: SMA({d1}) {p['w1']/tw_h:.2f}  "
              f"LMA({d2}) {p['w2']/tw_h:.2f}  "
              f"EMA({d3},a={p['alpha']:.2f}) {p['w3']/tw_h:.2f}")
        print(f"  LOW:  SMA({d4}) {p['w4']/tw_l:.2f}  "
              f"LMA({d5}) {p['w5']/tw_l:.2f}  "
              f"EMA({d6},b={p['beta']:.2f}) {p['w6']/tw_l:.2f}")
    else:
        # 20-D
        tw_h = p['w1'] + p['w2'] + p['w3'] + p['w4']
        tw_l = p['w5'] + p['w6'] + p['w7'] + p['w8']
        d1,d2,d3,d4 = int(round(p['d1'])),int(round(p['d2'])),int(round(p['d3'])),int(round(p['d4']))
        d5,d6,d7,d8 = int(round(p['d5'])),int(round(p['d6'])),int(round(p['d7'])),int(round(p['d8']))
        print(f"  HIGH: SMA({d1}) {p['w1']/tw_h:.2f}  "
              f"LMA({d2}) {p['w2']/tw_h:.2f}  "
              f"EMA({d3},a1={p['alpha1']:.2f}) {p['w3']/tw_h:.2f}  "
              f"EMA({d4},a2={p['alpha2']:.2f}) {p['w4']/tw_h:.2f}")
        print(f"  LOW:  SMA({d5}) {p['w5']/tw_l:.2f}  "
              f"LMA({d6}) {p['w6']/tw_l:.2f}  "
              f"EMA({d7},b1={p['beta1']:.2f}) {p['w7']/tw_l:.2f}  "
              f"EMA({d8},b2={p['beta2']:.2f}) {p['w8']/tw_l:.2f}")
    print("\n  -> Copy these findings into your report section on PSO.")


if __name__ == '__main__':
    P       = load_data()
    bah     = buy_and_hold(P)
    fit_fn  = make_fitness(P)
    results = run_grid(fit_fn)
    plot_convergence(results, bah)
    best    = save_results(results)
    print_summary(results, best, bah)
