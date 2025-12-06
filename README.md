
# Virtual Memory Simulator

This repository contains a simple batch-mode Virtual Memory / Page Replacement
simulator and helper scripts to generate inputs and plot results.

Files
- `input_generator.py` — interactive generator that creates `input_experiments.csv` (multiple experiments)
- `vm_simulator.py` — batch runner that reads a CSV of experiments and writes per-run CSV summaries under `results/`
- `plot_results.py` — aggregates CSVs in a results folder and produces charts of total page faults per algorithm
- `requirements.txt` — Python dependencies (`matplotlib`, `numpy`)

Typical workflow

1) Generate inputs (interactive)

```powershell
python input_generator.py
```

This will prompt for how many experiments to generate and will create `input_experiments.csv` in the project root.

2) Run the simulator on the generated CSV

```powershell
# uses 'input_experiments.csv' by default
python vm_simulator.py

# or specify an input file and optional output directory
python vm_simulator.py --input input_experiments.csv --output-dir results/my_run
```

For each experiment the simulator runs multiple algorithms (FIFO, LRU, Optimal, Random, Second-Chance)
and writes a summary CSV for the run into the chosen `results/` folder (defaults to `results/<timestamp>/`).

3) Plot aggregated results (optional)

```powershell
# By default plot_results picks the latest subfolder inside 'results/'
python plot_results.py

# or point it at a specific results folder
python plot_results.py --folder results/20250101_123456
```

This produces `summary_page_faults.png` and `summary_page_faults_bar.png` inside the results folder you selected.

Dependencies

Install requirements with:

```powershell
pip install -r requirements.txt
```

Notes
- `input_generator.py` writes `input_experiments.csv` with fields: `experiment_name,frame_count,reference_string`.
- `vm_simulator.py` expects the `reference_string` to be a space-separated list of page numbers (e.g. `1 2 3 2 1`).
- `plot_results.py` reads the CSVs that `vm_simulator.py` writes and will plot total faults per algorithm.
