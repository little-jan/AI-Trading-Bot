import json

def code_cell(src):
    return {"cell_type":"code","execution_count":None,"id":"","metadata":{},"outputs":[],"source":src}

def md_cell(text):
    return {"cell_type":"markdown","id":"","metadata":{},"source":[text]}

with open("main.ipynb","r",encoding="utf-8") as f:
    nb = json.load(f)

# 1. Add GA import
for i,cell in enumerate(nb["cells"]):
    src = "".join(cell.get("source",""))
    if "from optimizers.random_search" in src and "from optimizers.ga" not in src:
        nb["cells"][i]["source"] = [
            s.replace(
                "from optimizers.random_search import RandomSearch",
                "from optimizers.random_search import RandomSearch\nfrom optimizers.ga            import GA"
            ) for s in cell["source"]
        ]
        print("Added GA import")
        break

# 2. Insert GA cells after DE code cell
de_idx = None
for i,cell in enumerate(nb["cells"]):
    if cell["cell_type"]=="code" and "theta_de, fit_de" in "".join(cell.get("source","")):
        de_idx = i
        break

if de_idx:
    ga_md = md_cell("---\n## 7. Run GA\n*Jacob's algorithm.*")
    ga_code = code_cell([
        "ga = GA(fit, BOUNDS, pop_size=N_PARTICLES, n_gen=MAX_ITER,\n",
        "        cx_prob=0.9, mut_prob=0.1, seed=SEED)\n",
        "theta_ga, fit_ga, hist_ga = ga.optimise()\n",
        "np.save('results/ga_best_theta.npy', theta_ga)\n",
        "print(f'GA  best fitness: ${fit_ga:,.2f}')\n",
    ])
    nb["cells"].insert(de_idx+1, ga_code)
    nb["cells"].insert(de_idx+1, ga_md)
    print("Inserted GA cells after index", de_idx)

# 3. Renumber headings
renames = [
    ("## 7. Run Baseline", "## 8. Run Baseline"),
    ("## 8. Convergence",  "## 9. Convergence"),
    ("## 9. Inspect",      "## 10. Inspect"),
    ("## 10. Final",       "## 11. Final"),
    ("## 11. Summary",     "## 12. Summary"),
]
for i,cell in enumerate(nb["cells"]):
    src = "".join(cell.get("source",""))
    for old,new in renames:
        if old in src:
            nb["cells"][i]["source"] = [s.replace(old,new) for s in cell["source"]]
            print("Renamed:", old, "->", new)
            break

# 4. Update convergence plot to include GA
for i,cell in enumerate(nb["cells"]):
    src = "".join(cell.get("source",""))
    if "hist_pso" in src and "hist_ga" not in src and "savefig" in src:
        nb["cells"][i]["source"] = [
            "x_pso = np.arange(len(hist_pso)) * N_PARTICLES\n",
            "x_de  = np.arange(len(hist_de))  * N_PARTICLES\n",
            "x_ga  = np.arange(len(hist_ga))  * N_PARTICLES\n",
            "x_rs  = np.arange(len(hist_rs))\n",
            "\n",
            "fig, ax = plt.subplots(figsize=(11, 5))\n",
            "ax.plot(x_pso, hist_pso, linewidth=2,   label=f'PSO  (${fit_pso:,.0f})')\n",
            "ax.plot(x_de,  hist_de,  linewidth=2,   label=f'DE   (${fit_de:,.0f})')\n",
            "ax.plot(x_ga,  hist_ga,  linewidth=2,   label=f'GA   (${fit_ga:,.0f})')\n",
            "ax.plot(x_rs,  hist_rs,  linewidth=1.5, linestyle='--', label=f'RS   (${fit_rs:,.0f})')\n",
            "ax.axhline(bah_train, color='grey', linestyle=':', linewidth=1.5,\n",
            "           label=f'Buy & Hold (${bah_train:,.0f})')\n",
            "ax.set_xlabel('Fitness Evaluations')\n",
            "ax.set_ylabel('Best Fitness (USD)')\n",
            "ax.set_title(f'Convergence Comparison - Training Set ({DIM}-D)')\n",
            "ax.legend()\n",
            "plt.tight_layout()\n",
            "plt.savefig('results/convergence.png')\n",
            "plt.show()\n",
            "print('Saved -> results/convergence.png')\n",
        ]
        nb["cells"][i]["outputs"] = []
        nb["cells"][i]["execution_count"] = None
        print("Updated convergence plot cell")
        break

# 5. Update inspect theta to include GA
for i,cell in enumerate(nb["cells"]):
    src = "".join(cell.get("source",""))
    if "theta_pso" in src and "theta_ga" not in src and "decode_theta" in src:
        nb["cells"][i]["source"] = [
            s.replace(
                "[('PSO', theta_pso), ('DE', theta_de), ('RS', theta_rs)]",
                "[('PSO', theta_pso), ('DE', theta_de), ('GA', theta_ga), ('RS', theta_rs)]"
            ) for s in cell["source"]
        ]
        nb["cells"][i]["outputs"] = []
        print("Updated inspect theta cell")
        break

# 6. Update test set to include GA
for i,cell in enumerate(nb["cells"]):
    src = "".join(cell.get("source",""))
    if "results_test" in src and "theta_ga" not in src and "bah_test" in src:
        nb["cells"][i]["source"] = [
            s.replace(
                "[('PSO', theta_pso), ('DE', theta_de), ('RS', theta_rs)]",
                "[('PSO', theta_pso), ('DE', theta_de), ('GA', theta_ga), ('RS', theta_rs)]"
            ) for s in cell["source"]
        ]
        nb["cells"][i]["outputs"] = []
        print("Updated test set cell")
        break

# 7. Update summary table to include GA row
for i,cell in enumerate(nb["cells"]):
    src = "".join(cell.get("source",""))
    if "summary.csv" in src and "fit_ga" not in src:
        nb["cells"][i]["source"] = [
            "header = ['Algorithm', 'Train ($)', 'Test ($)', 'Test trades', 'Eval budget']\n",
            "rows = [\n",
            "    ['Buy-and-hold', f'{bah_train:.2f}', f'{bah_test:.2f}', '1', '-'],\n",
            "    ['PSO', f'{fit_pso:.2f}', f\"{results_test['PSO']['cash']:.2f}\", str(results_test['PSO']['n_trades']), str(EVAL_BUDGET)],\n",
            "    ['DE',  f'{fit_de:.2f}',  f\"{results_test['DE']['cash']:.2f}\",  str(results_test['DE']['n_trades']),  str(EVAL_BUDGET)],\n",
            "    ['GA',  f'{fit_ga:.2f}',  f\"{results_test['GA']['cash']:.2f}\",  str(results_test['GA']['n_trades']),  str(EVAL_BUDGET)],\n",
            "    ['RS',  f'{fit_rs:.2f}',  f\"{results_test['RS']['cash']:.2f}\",  str(results_test['RS']['n_trades']),  str(EVAL_BUDGET)],\n",
            "]\n",
            "col_w = [15, 12, 12, 13, 13]\n",
            "fmt   = ''.join(f'{chr(123):<{w}{chr(125)}' for w in col_w)\n",
            "print(fmt.format(*header))\n",
            "print('-' * sum(col_w))\n",
            "for row in rows:\n",
            "    print(fmt.format(*row))\n",
            "with open('results/summary.csv', 'w', newline='') as f:\n",
            "    writer = csv.writer(f)\n",
            "    writer.writerow(header)\n",
            "    writer.writerows(rows)\n",
            "print('\\nSaved -> results/summary.csv')\n",
        ]
        nb["cells"][i]["outputs"] = []
        print("Updated summary table cell")
        break

with open("main.ipynb","w",encoding="utf-8") as f:
    json.dump(nb, f, indent=1, ensure_ascii=False)
print("\nAll done — main.ipynb updated")