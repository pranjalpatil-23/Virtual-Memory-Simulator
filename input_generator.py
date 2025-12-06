#!/usr/bin/env python3
"""
Generates a CSV file 'input_experiments.csv' containing
multiple experiments for the VM simulator.

Format:
    experiment_name,frame_count,reference_string
"""

import csv
import random


def generate_reference_string(length: int, min_page: int = 0, max_page: int = 9) -> str:
    """Generate a random page reference string of given length."""
    pages = [str(random.randint(min_page, max_page)) for _ in range(length)]
    return " ".join(pages)


def main():
    print("=== Input Experiments Generator ===")

    try:
        num_experiments = int(input("How many experiments to generate? (e.g. 5): ").strip())
        if num_experiments <= 0:
            print("Number of experiments must be positive.")
            return
    except ValueError:
        print("Invalid number. Exiting.")
        return

    # You can customise these ranges if you want
    min_length = 10
    max_length = 20
    possible_frames = [2, 3, 4, 5]

    output_file = "input_experiments.csv"

    with open(output_file, mode="w", newline="") as f:
        fieldnames = ["experiment_name", "frame_count", "reference_string"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

        for i in range(1, num_experiments + 1):
            length = random.randint(min_length, max_length)
            frame_count = random.choice(possible_frames)
            ref_str = generate_reference_string(length)
            exp_name = f"AutoExp_{i}_{frame_count}F"

            writer.writerow(
                {
                    "experiment_name": exp_name,
                    "frame_count": frame_count,
                    "reference_string": ref_str,
                }
            )

    print(f"\nGenerated {num_experiments} experiments in '{output_file}'.")
    print("Now run: python vm_simulator.py")


if __name__ == "__main__":
    main()
