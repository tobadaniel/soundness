import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

# tests run from the project root so relative data paths resolve.
os.chdir(Path(__file__).resolve().parent.parent)
