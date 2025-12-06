#!/usr/bin/env python3
"""
Aggregates all experiment CSV files from 'results/' and
creates graphs of total page faults per algorithm across experiments.

This supports any algorithms written to `vm_simulator.py` (e.g. FIFO, LRU,
Optimal, Random, Second-Chance) and will plot them automatically.

Outputs:
    results/summary_page_faults.png          -> combined line chart
    results/summary_page_faults_bar.png      -> combined grouped bar chart
"""

import os
import glob
import csv
from typing import Dict, List

import matplotlib.pyplot as plt  # ensure matplotlib is installed: pip install matplotlib


def load_results_from_folder(folder: str = "results") -> Dict[str, Dict[str, int]]:
    """
    Reads all CSV files in the folder and returns a nested dict:

    {
        "ExperimentName1": {"FIFO": faults, "LRU": faults, "Optimal": faults},
        "ExperimentName2": {...},
        ...
    }

    Uses 'experiment_name' and 'algorithm' columns from the CSVs generated
    by `vm_simulator.py`.
    """
    if not os.path.exists(folder):
        print(f"Folder '{folder}' does not exist. No CSVs to load.")
        return {}

    pattern = os.path.join(folder, "*.csv")
    files = glob.glob(pattern)

    if not files:
        print(f"No CSV files found in folder '{folder}'.")
        return {}

    results: Dict[str, Dict[str, int]] = {}

    for filepath in files:
        with open(filepath, mode="r", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                exp_name = row.get("experiment_name", "Unknown Experiment").strip() or "Unknown Experiment"
                algo = row.get("algorithm", "Unknown Algorithm").strip() or "Unknown Algorithm"
                faults_str = row.get("total_faults", "0").strip()

                try:
                    faults = int(faults_str)
                except ValueError:
                    faults = 0

                if exp_name not in results:
                    results[exp_name] = {}

                # If same algo appears multiple times for same experiment (shouldn't normally),
                # last one will overwrite the previous.
                results[exp_name][algo] = faults

    return results


def plot_faults_line(results: Dict[str, Dict[str, int]], output_path: str) -> None:
    """
    Creates a line chart of page faults per algorithm across experiments
    and saves it to 'output_path'.
    """

    if not results:
        print("No results to plot (line chart).")
        return

    # Sort experiments for consistent order
    experiment_names: List[str] = sorted(results.keys())

    # Collect all algorithm names across experiments
    algorithms = set()
    for exp_data in results.values():
        algorithms.update(exp_data.keys())
    algorithms = sorted(algorithms)

    x_positions = list(range(len(experiment_names)))

    plt.figure()
    for algo in algorithms:
        y_values = []
        for exp in experiment_names:
            faults = results[exp].get(algo, 0)
            y_values.append(faults)

        # Do NOT specify colors so matplotlib chooses defaults
        plt.plot(x_positions, y_values, marker="o", label=algo)

    plt.title("Total Page Faults per Algorithm Across Experiments (Line Chart)")
    plt.xlabel("Experiments")
    plt.ylabel("Total Page Faults")
    plt.xticks(x_positions, experiment_names, rotation=45, ha="right")
    plt.legend()
    plt.tight_layout()
    plt.savefig(output_path)

    print(f"Line chart saved to: {output_path}")


def plot_faults_bar(results: Dict[str, Dict[str, int]], output_path: str) -> None:
    """
    Creates a grouped bar chart of page faults per algorithm across experiments
    and saves it to 'output_path'.
    """

    if not results:
        print("No results to plot (bar chart).")
        return

    experiment_names: List[str] = sorted(results.keys())

    algorithms = set()
    for exp_data in results.values():
        algorithms.update(exp_data.keys())
    algorithms = sorted(algorithms)

    num_experiments = len(experiment_names)
    num_algos = len(algorithms)

    import numpy as np  # local import to avoid bothering if we don't use this function

    x = np.arange(num_experiments)  # experiment indices
    bar_width = 0.8 / max(num_algos, 1)  # split total width among algorithms

    plt.figure()

    for idx, algo in enumerate(algorithms):
        y_values = []
        for exp in experiment_names:
            faults = results[exp].get(algo, 0)
            y_values.append(faults)

        # Each algorithm's bars are shifted on the x-axis
        bar_positions = x + (idx - (num_algos - 1) / 2) * bar_width

        # Do NOT specify colors, let matplotlib handle
        plt.bar(bar_positions, y_values, width=bar_width, label=algo)

    plt.title("Total Page Faults per Algorithm Across Experiments (Bar Chart)")
    plt.xlabel("Experiments")
    plt.ylabel("Total Page Faults")
    plt.xticks(x, experiment_names, rotation=45, ha="right")
    plt.legend()
    plt.tight_layout()
    plt.savefig(output_path)

    print(f"Bar chart saved to: {output_path}")


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Plot aggregated results from a results folder.")
    parser.add_argument("--folder", "-f", default=None, help="Results folder to read CSV files from. If omitted, the latest subfolder under 'results/' is used if present.")
    args = parser.parse_args()

    # Determine folder: use provided, else pick latest subfolder in 'results' if any, else use 'results'
    if args.folder:
        folder = args.folder
    else:
        base = "results"
        if not os.path.exists(base):
            print(f"Folder '{base}' does not exist. Run vm_simulator.py first.")
            return

        # find subdirectories inside results
        subdirs = [os.path.join(base, d) for d in os.listdir(base) if os.path.isdir(os.path.join(base, d))]
        if subdirs:
            # choose latest by name (timestamped) or by modification time
            try:
                folder = sorted(subdirs)[-1]
            except Exception:
                folder = max(subdirs, key=os.path.getmtime)
        else:
            folder = base

    print(f"Loading result CSV files from folder: {folder}")
    results = load_results_from_folder(folder)

    if not results:
        return

    # Ensure output folder exists
    os.makedirs(folder, exist_ok=True)

    line_chart_path = os.path.join(folder, "summary_page_faults.png")
    bar_chart_path = os.path.join(folder, "summary_page_faults_bar.png")

    print("Generating line chart...")
    plot_faults_line(results, line_chart_path)

    print("Generating bar chart...")
    plot_faults_bar(results, bar_chart_path)


if __name__ == "__main__":
    main()
