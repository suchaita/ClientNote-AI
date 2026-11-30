"""Report Python, ML package, memory, disk, and visible NVIDIA GPU details."""

from __future__ import annotations

import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path


def format_gib(value: int | float) -> str:
    return f"{value / (1024**3):.2f} GiB"


def main() -> int:
    print(f"Python: {platform.python_version()} ({sys.executable})")
    print(f"OS: {platform.platform()}")
    print(f"CPU: {platform.processor() or 'not reported'}")
    print(f"Logical CPUs: {os.cpu_count() or 'not reported'}")

    if sys.version_info[:2] not in {(3, 11), (3, 12)}:
        print("WARNING: This project setup expects Python 3.11 or 3.12.")

    try:
        import psutil

        memory = psutil.virtual_memory()
        print(f"System RAM: {format_gib(memory.total)} total, {format_gib(memory.available)} available")
    except ImportError:
        print("System RAM: unavailable (psutil is not installed)")

    disk = shutil.disk_usage(Path.cwd())
    print(f"Disk at project path: {format_gib(disk.free)} free of {format_gib(disk.total)}")

    try:
        import torch

        print(f"PyTorch: {torch.__version__}")
        print(f"PyTorch CUDA build: {torch.version.cuda or 'CPU-only'}")
        print(f"CUDA available: {torch.cuda.is_available()}")
        if torch.cuda.is_available():
            for index in range(torch.cuda.device_count()):
                props = torch.cuda.get_device_properties(index)
                print(
                    f"GPU {index}: {props.name}; "
                    f"{format_gib(props.total_memory)} VRAM"
                )
    except ImportError:
        print("PyTorch: not installed")

    nvidia_smi = shutil.which("nvidia-smi")
    if nvidia_smi:
        result = subprocess.run(
            [
                nvidia_smi,
                "--query-gpu=name,memory.total,driver_version",
                "--format=csv,noheader",
            ],
            capture_output=True,
            text=True,
            check=False,
            timeout=10,
        )
        if result.returncode == 0 and result.stdout.strip():
            print("NVIDIA driver report:")
            print(result.stdout.strip())
        else:
            print("NVIDIA driver report: nvidia-smi exists but could not query a GPU")
    else:
        print("NVIDIA driver report: nvidia-smi not found")

    try:
        import transformers
        import accelerate

        print(f"Transformers: {transformers.__version__}")
        print(f"Accelerate: {accelerate.__version__}")
    except ImportError as error:
        print(f"Transformers/Accelerate import failed: {error}")
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
