"""The Frozen Wave's trim sheet is painted by tools/wave_tex.py; this calls it."""
import subprocess
import sys
from pathlib import Path

subprocess.run([sys.executable, str(Path(__file__).resolve().parents[1] / "wave_tex.py"), "trim"], check=True)
