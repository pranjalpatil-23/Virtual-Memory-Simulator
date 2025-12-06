#!/usr/bin/env python3
"""
Virtual Memory & Page Replacement Simulator (Batch Mode)

- Reads experiments from a CSV file (default: input_experiments.csv)
- For each experiment:
    - Runs FIFO, LRU,Second Chance , Random Replacement, Optimal page replacement simulations
    - Saves summary to a CSV file in 'results/' folder
"""

from dataclasses import dataclass
from typing import List, Optional, Dict
import csv
import os
import sys
import random
from datetime import datetime


# -----------------------------
# Data Structures
# -----------------------------

@dataclass
class Step:
    step_index: int
    current_page: int
    frames: List[Optional[int]]
    is_hit: bool


@dataclass
class SimulationResult:
    algorithm_name: str
    steps: List[Step]
    total_faults: int
    total_hits: int

    @property
    def hit_ratio(self) -> float:
        total_requests = self.total_hits + self.total_faults
        return self.total_hits / total_requests if total_requests > 0 else 0.0

    @property
    def fault_ratio(self) -> float:
        total_requests = self.total_hits + self.total_faults
        return self.total_faults / total_requests if total_requests > 0 else 0.0


# -----------------------------
# Simulation Engine
# -----------------------------


def simulate_fifo(reference_string: List[int], frame_count: int) -> SimulationResult:
    frames: List[Optional[int]] = [None] * frame_count
    next_to_replace = 0
    steps: List[Step] = []
    faults = 0
    hits = 0

    for i, page in enumerate(reference_string):
        if page in frames:
            hits += 1
            is_hit = True
        else:
            faults += 1
            is_hit = False

            if None in frames:
                empty_index = frames.index(None)
                frames[empty_index] = page
            else:
                frames[next_to_replace] = page
                next_to_replace = (next_to_replace + 1) % frame_count

        steps.append(
            Step(
                step_index=i + 1,
                current_page=page,
                frames=list(frames),
                is_hit=is_hit,
            )
        )

    return SimulationResult(
        algorithm_name="FIFO",
        steps=steps,
        total_faults=faults,
        total_hits=hits,
    )


def simulate_lru(reference_string: List[int], frame_count: int) -> SimulationResult:
    frames: List[Optional[int]] = [None] * frame_count
    last_used: List[int] = [-1] * frame_count
    steps: List[Step] = []
    faults = 0
    hits = 0

    for i, page in enumerate(reference_string):
        if page in frames:
            idx = frames.index(page)
            hits += 1
            is_hit = True
            last_used[idx] = i
        else:
            faults += 1
            is_hit = False

            if None in frames:
                idx = frames.index(None)
            else:
                idx = min(range(frame_count), key=lambda k: last_used[k])

            frames[idx] = page
            last_used[idx] = i

        steps.append(
            Step(
                step_index=i + 1,
                current_page=page,
                frames=list(frames),
                is_hit=is_hit,
            )
        )

    return SimulationResult(
        algorithm_name="LRU",
        steps=steps,
        total_faults=faults,
        total_hits=hits,
    )


def simulate_optimal(reference_string: List[int], frame_count: int) -> SimulationResult:
    frames: List[Optional[int]] = [None] * frame_count
    steps: List[Step] = []
    faults = 0
    hits = 0
    n = len(reference_string)

    for i, page in enumerate(reference_string):
        if page in frames:
            hits += 1
            is_hit = True
        else:
            faults += 1
            is_hit = False

            if None in frames:
                idx = frames.index(None)
                frames[idx] = page
            else:
                future_use: Dict[int, int] = {}
                for frame_index, loaded_page in enumerate(frames):
                    next_use = None
                    for future_index in range(i + 1, n):
                        if reference_string[future_index] == loaded_page:
                            next_use = future_index
                            break
                    if next_use is None:
                        future_use[frame_index] = float("inf")
                    else:
                        future_use[frame_index] = next_use

                victim_frame_index = max(future_use, key=lambda k: future_use[k])
                frames[victim_frame_index] = page

        steps.append(
            Step(
                step_index=i + 1,
                current_page=page,
                frames=list(frames),
                is_hit=is_hit,
            )
        )

    return SimulationResult(
        algorithm_name="Optimal",
        steps=steps,
        total_faults=faults,
        total_hits=hits,
    )


def simulate_random(reference_string: List[int], frame_count: int) -> SimulationResult:
    """Random replacement: choose a random occupied frame to evict on a fault."""
    frames: List[Optional[int]] = [None] * frame_count
    steps: List[Step] = []
    faults = 0
    hits = 0

    for i, page in enumerate(reference_string):
        if page in frames:
            hits += 1
            is_hit = True
        else:
            faults += 1
            is_hit = False

            if None in frames:
                idx = frames.index(None)
            else:
                idx = random.randrange(frame_count)

            frames[idx] = page

        steps.append(
            Step(
                step_index=i + 1,
                current_page=page,
                frames=list(frames),
                is_hit=is_hit,
            )
        )

    return SimulationResult(
        algorithm_name="Random",
        steps=steps,
        total_faults=faults,
        total_hits=hits,
    )


def simulate_clock(reference_string: List[int], frame_count: int) -> SimulationResult:
    """Second-Chance (Clock) algorithm.

    Uses a circular pointer and reference bits. On a hit set the ref bit to 1.
    On replacement, scan clearing ref bits until a 0 is found to evict.
    """
    frames: List[Optional[int]] = [None] * frame_count
    ref_bits: List[int] = [0] * frame_count
    pointer = 0
    steps: List[Step] = []
    faults = 0
    hits = 0

    for i, page in enumerate(reference_string):
        if page in frames:
            idx = frames.index(page)
            hits += 1
            is_hit = True
            ref_bits[idx] = 1
        else:
            faults += 1
            is_hit = False

            if None in frames:
                idx = frames.index(None)
                frames[idx] = page
                ref_bits[idx] = 1
            else:
                # find victim: advance pointer until ref_bits[pointer] == 0
                while True:
                    if ref_bits[pointer] == 0:
                        # evict here
                        frames[pointer] = page
                        ref_bits[pointer] = 1
                        idx = pointer
                        pointer = (pointer + 1) % frame_count
                        break
                    else:
                        # give second chance
                        ref_bits[pointer] = 0
                        pointer = (pointer + 1) % frame_count

        steps.append(
            Step(
                step_index=i + 1,
                current_page=page,
                frames=list(frames),
                is_hit=is_hit,
            )
        )

    return SimulationResult(
        algorithm_name="Second-Chance",
        steps=steps,
        total_faults=faults,
        total_hits=hits,
    )


# -----------------------------
# Helpers: Printing & File Saving
# -----------------------------


def print_simulation_summary(result: SimulationResult) -> None:
    print("=" * 50)
    print(f"Algorithm: {result.algorithm_name}")
    print(f"Total Requests : {len(result.steps)}")
    print(f"Total Hits     : {result.total_hits}")
    print(f"Total Faults   : {result.total_faults}")
    print(f"Hit Ratio      : {result.hit_ratio:.2f}")
    print(f"Fault Ratio    : {result.fault_ratio:.2f}")
    print("=" * 50)
    print()


def save_summary_to_csv(
    results: List[SimulationResult],
    reference: List[int],
    frame_count: int,
    experiment_name: str,
    output_dir: str,
) -> str:
    """
    Save summary of all algorithms for this run to a CSV file.
    Returns the file path.
    """
    os.makedirs(output_dir, exist_ok=True)

    safe_name = "".join(
        c if c.isalnum() or c in "-_ " else "_" for c in experiment_name
    ).strip().replace(" ", "_")

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{timestamp}_{safe_name or 'experiment'}.csv"
    filepath = os.path.join(output_dir, filename)

    fieldnames = [
        "experiment_name",
        "algorithm",
        "total_requests",
        "total_hits",
        "total_faults",
        "hit_ratio",
        "fault_ratio",
        "frame_count",
        "reference_string",
    ]

    with open(filepath, mode="w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

        ref_str = " ".join(str(x) for x in reference)

        for res in results:
            writer.writerow(
                {
                    "experiment_name": experiment_name,
                    "algorithm": res.algorithm_name,
                    "total_requests": len(res.steps),
                    "total_hits": res.total_hits,
                    "total_faults": res.total_faults,
                    "hit_ratio": f"{res.hit_ratio:.4f}",
                    "fault_ratio": f"{res.fault_ratio:.4f}",
                    "frame_count": frame_count,
                    "reference_string": ref_str,
                }
            )

    return filepath


def parse_reference_string(s: str) -> List[int]:
    parts = s.strip().split()
    if not parts:
        raise ValueError("Reference string cannot be empty.")
    return [int(x) for x in parts]


# -----------------------------
# Batch Runner
# -----------------------------


def run_batch(input_csv_path: str, output_dir: str) -> None:
    if not os.path.exists(input_csv_path):
        print(f"Input file '{input_csv_path}' not found.")
        return

    with open(input_csv_path, mode="r", newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    if not rows:
        print(f"No experiments found in '{input_csv_path}'.")
        return

    print(f"Found {len(rows)} experiment(s) in '{input_csv_path}'.\n")

    # Ensure output folder for this run exists
    os.makedirs(output_dir, exist_ok=True)

    for idx, row in enumerate(rows, start=1):
        exp_name = row.get("experiment_name", f"Experiment_{idx}").strip() or f"Experiment_{idx}"
        frame_str = row.get("frame_count", "").strip()
        ref_str = row.get("reference_string", "").strip()

        try:
            frame_count = int(frame_str)
        except ValueError:
            print(f"[SKIP] Invalid frame_count '{frame_str}' in row {idx}.")
            continue

        try:
            reference = parse_reference_string(ref_str)
        except ValueError as e:
            print(f"[SKIP] Invalid reference_string in row {idx}: {e}")
            continue

        print(f"--- Running {exp_name} ---")
        print(f"Frames        : {frame_count}")
        print(f"Ref. String   : {ref_str}")
        print()

        fifo_result = simulate_fifo(reference, frame_count)
        lru_result = simulate_lru(reference, frame_count)
        optimal_result = simulate_optimal(reference, frame_count)
        random_result = simulate_random(reference, frame_count)
        clock_result = simulate_clock(reference, frame_count)

        print_simulation_summary(fifo_result)
        print_simulation_summary(lru_result)
        print_simulation_summary(optimal_result)
        print_simulation_summary(random_result)
        print_simulation_summary(clock_result)

        filepath = save_summary_to_csv(
            [fifo_result, lru_result, optimal_result, random_result, clock_result],
            reference,
            frame_count,
            exp_name,
            output_dir,
        )
        print(f"Summary saved to: {filepath}\n")


# -----------------------------
# Main
# -----------------------------


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Run VM page-replacement simulations from a CSV file.")
    parser.add_argument("--input", "-i", default="input_experiments.csv", help="Input CSV file path")
    parser.add_argument("--output-dir", "-o", default=None, help="Output folder for this run (defaults to results/<timestamp>)")
    args = parser.parse_args()

    # choose input file
    input_file = args.input

    # choose output folder: if not provided, create a timestamped folder under results/
    if args.output_dir:
        output_dir = args.output_dir
    else:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_dir = os.path.join("results", timestamp)

    print("=== Virtual Memory & Page Replacement Simulator (Batch File Mode) ===")
    print(f"Reading experiments from: {input_file}")
    print(f"Writing results to: {output_dir}\n")

    run_batch(input_file, output_dir)


if __name__ == "__main__":
    main()
