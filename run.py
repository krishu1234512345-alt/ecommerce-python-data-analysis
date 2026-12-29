"""Run the whole project with one command:  python run.py

It creates a private Python environment in .venv, installs what is needed and
runs every step. The first run needs internet and takes a few minutes.
"""
import os
import subprocess
import sys
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PY = ROOT / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
STEPS = ["src/analysis.py"]


def run(*args):
    print(">", " ".join(args), flush=True)
    subprocess.run([str(PY), *args], cwd=ROOT, check=True)


if __name__ == "__main__":
    if sys.version_info < (3, 10):
        sys.exit("Please install Python 3.10 or newer from python.org")
    if not PY.exists():
        venv.create(ROOT / ".venv", with_pip=True)
    run("-m", "pip", "install", "-q", "-r", "requirements.txt")
    for step in STEPS:
        run(*step.split())
    print("\nFinished. Open the charts folder. For the full story open notebooks/sales_analysis.ipynb on GitHub or in VS Code")
