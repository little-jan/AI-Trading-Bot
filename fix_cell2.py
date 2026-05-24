import json

with open('Part2/main-allD.ipynb') as f:
    nb = json.load(f)

nb['cells'][2]['source'] = [
    'This section sets up the notebook environment for the optimisation experiments.\n\n'
    '- Imports libraries for numerical computation (`numpy`), plotting (`matplotlib`), file I/O (`csv`, `os`), and all local trading bot modules (`bot/`, `optimizers/`)\n'
    '- Adds the project root to `sys.path` so local packages resolve correctly regardless of working directory\n'
    '- Configures Matplotlib display settings and creates the `results/` output folder\n'
    '- Defines the three experiment dimensions (`7D`, `14D`, `21D`) and maps each to its corresponding parameter search bounds from `signals.py`\n'
    '- Sets a fixed random seed (`SEED=42`) and shared evaluation budget (`N_PARTICLES x (MAX_ITER+1) = 3,030`) to ensure fair, reproducible comparisons across all algorithms'
]

with open('Part2/main-allD.ipynb', 'w') as f:
    json.dump(nb, f, indent=1)

print('Done. Cell 2:')
print(''.join(nb['cells'][2]['source']))