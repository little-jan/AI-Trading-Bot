"""
Multi-seed runner and convergence CI plotter  (Owner: Jacob)
=============================================================
Runs any optimizer N times with different seeds, then produces
convergence curves with mean ± std shaded confidence intervals.

Usage (from Part2/ directory):
    python utils/multi_seed.py
"""

import os
import sys
import numpy as np
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from optimizers.pso import PSO
from optimizers.de  import DE
from optimizers.ga  import GA
from optimizers.random_search import RandomSearch
from bot.signals  import BOUNDS_7, BOUNDS_14, BOUNDS_21
from bot.backtest import fitness, buy_and_hold

os.makedirs('results', exist_ok=True)

N_SEEDS  = 10   # number of independent runs per algorithm
MAX_ITER = 100
POP_SIZE = 30

ALL_DIMS = {7: BOUNDS_7, 14: BOUNDS_14, 21: BOUNDS_21}

# Best hyperparams from each tuning script
ALGO_CONFIGS = {
    'PSO': dict(cls=PSO, kwargs=dict(n_particles=POP_SIZE, max_iter=MAX_ITER, w=0.7,  c1=1.5, c2=2.0)),
    'DE':  dict(cls=DE,  kwargs=dict(population_size=POP_SIZE, max_iter=MAX_ITER, F=0.4, CR=0.9)),
    'GA':  dict(cls=GA,  kwargs=dict(pop_size=POP_SIZE, n_gen=MAX_ITER, cx_prob=0.9, mut_prob=0.1)),
    'RS':  dict(cls=RandomSearch, kwargs=dict(max_evals=POP_SIZE * (MAX_ITER + 1))),
}


def run_multi_seed(algo_name, cls, kwargs, fit_train, fit_test, bounds, n_seeds=N_SEEDS):
    """
    Run one algorithm n_seeds times with seeds 0..n_seeds-1.

    Returns dict with:
      histories    : (n_seeds, n_iters+1) array  — for convergence plot
      train_fits   : (n_seeds,) array
      test_fits    : (n_seeds,) array
      train_mean/std, test_mean/std, gap_mean/std
    """
    histories  = []
    train_fits = []
    test_fits  = []

    for seed in range(n_seeds):
        opt = cls(fit_train, bounds, seed=seed, **kwargs)
        theta, _, history = opt.optimise()

        histories.append(history)
        train_fits.append(fit_train(theta))
        test_fits.append(fit_test(theta))

        print(f"  {algo_name} seed={seed}  train=${train_fits[-1]:,.0f}  "
              f"test=${test_fits[-1]:,.0f}")

    histories  = np.array(histories)       # shape: (n_seeds, n_iters+1)
    train_fits = np.array(train_fits)
    test_fits  = np.array(test_fits)
    gaps       = train_fits - test_fits

    return {
        'histories':   histories,
        'train_mean':  train_fits.mean(), 'train_std': train_fits.std(),
        'test_mean':   test_fits.mean(),  'test_std':  test_fits.std(),
        'gap_mean':    gaps.mean(),       'gap_std':   gaps.std(),
    }


def plot_convergence_ci(all_stats, bah, dim):
    """
    Plot mean convergence curve ± std shaded band for each algorithm.
    Saves to results/convergence_ci_{dim}D.png
    """
    colours = {'PSO': '#2196F3', 'DE': '#F44336', 'GA': '#4CAF50', 'RS': '#FF9800'}

    fig, ax = plt.subplots(figsize=(11, 5))

    for name, stats in all_stats.items():
        histories = stats['histories']             # (n_seeds, n_iters+1)
        mean      = histories.mean(axis=0)
        std       = histories.std(axis=0)
        iters     = np.arange(len(mean))
        col       = colours.get(name, None)

        ax.plot(iters, mean, label=f"{name}  (test ${stats['test_mean']:,.0f} ± ${stats['test_std']:,.0f})",
                color=col, linewidth=2)
        ax.fill_between(iters, mean - std, mean + std, alpha=0.2, color=col)

    ax.axhline(bah, color='grey', linestyle='--', linewidth=1,
               label=f'Buy-and-hold (${bah:,.0f})')
    ax.set(title=f'Convergence Curves — mean ± std over {N_SEEDS} seeds  ({dim}-D)',
           xlabel='Generation / Iteration', ylabel='Best Fitness (USD)')
    ax.legend(fontsize=9)
    ax.grid(alpha=0.3)
    plt.tight_layout()
    path = f'results/convergence_ci_{dim}D.png'
    plt.savefig(path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"Saved: {path}")


def print_summary_table(all_stats):
    """Print mean ± std results table for all algorithms."""
    print(f"\n{'Algorithm':<6} {'Train mean':>12} {'Train std':>10} "
          f"{'Test mean':>11} {'Test std':>9} {'Gap mean':>10}")
    print("-" * 65)
    for name, s in all_stats.items():
        print(f"{name:<6} ${s['train_mean']:>11,.0f} ${s['train_std']:>9,.0f} "
              f"${s['test_mean']:>10,.0f} ${s['test_std']:>8,.0f} "
              f"${s['gap_mean']:>9,.0f}")


def save_summary_csv(all_stats, dim):
    import csv
    path = f'results/multiseed_summary_{dim}D.csv'
    with open(path, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['algorithm', 'dim', 'n_seeds',
                    'train_mean', 'train_std',
                    'test_mean',  'test_std',
                    'gap_mean',   'gap_std'])
        for name, s in all_stats.items():
            w.writerow([name, dim, N_SEEDS,
                        f"{s['train_mean']:.2f}", f"{s['train_std']:.2f}",
                        f"{s['test_mean']:.2f}",  f"{s['test_std']:.2f}",
                        f"{s['gap_mean']:.2f}",   f"{s['gap_std']:.2f}"])
    print(f"Saved: {path}")


if __name__ == '__main__':
    P_train = np.load('data/train.npy')
    P_test  = np.load('data/test.npy')
    bah     = buy_and_hold(P_train)

    fit_train = lambda theta: fitness(P_train, theta)
    fit_test  = lambda theta: fitness(P_test,  theta)

    for dim, bounds in ALL_DIMS.items():
        print(f"\n{'='*50}")
        print(f"  DIM = {dim}-D")
        print(f"{'='*50}")

        all_stats = {}
        for name, cfg in ALGO_CONFIGS.items():
            print(f"\n--- {name} ({N_SEEDS} seeds, {dim}-D) ---")
            all_stats[name] = run_multi_seed(
                name, cfg['cls'], cfg['kwargs'], fit_train, fit_test, bounds
            )

        plot_convergence_ci(all_stats, bah, dim)
        print_summary_table(all_stats)
        save_summary_csv(all_stats, dim)
