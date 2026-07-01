"""
run_pipeline.py
Runs the full daily pipeline in order:
  1. fetch_trends.py       -> trends_output.json
  2. generate_content.py   -> content_queue.json
  3. post_to_meta.py       -> publishes to Facebook, queues Instagram
  4. competitor_tracker.py -> competitor_report.md

Any single step failing will NOT crash the whole run — each is isolated
so a Google Trends hiccup, for example, never blocks Facebook posting.
"""

import subprocess
import sys
import os

SCRIPTS_DIR = os.path.dirname(__file__)
STEPS = ["fetch_trends.py", "generate_content.py", "post_to_meta.py", "competitor_tracker.py"]


def run_step(script_name):
    path = os.path.join(SCRIPTS_DIR, script_name)
    print(f"\n=== Running {script_name} ===")
    result = subprocess.run([sys.executable, path])
    if result.returncode != 0:
        print(f"[warn] {script_name} exited with code {result.returncode} — continuing to next step.")


def main():
    for step in STEPS:
        run_step(step)
    print("\n=== Pipeline complete ===")


if __name__ == "__main__":
    main()
