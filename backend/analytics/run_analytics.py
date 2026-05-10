from __future__ import annotations

import subprocess
from pathlib import Path


def run_r_analytics(dataset_path: str | None = None, output_dir: str | None = None) -> None:
    script_path = Path(__file__).with_name("analytics.R")
    command = ["Rscript", str(script_path)]

    if dataset_path:
        command.append(dataset_path)

    if output_dir:
        command.append(output_dir)

    subprocess.run(command, check=True)


if __name__ == "__main__":
    run_r_analytics()
