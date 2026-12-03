import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_hello_example():
    result = subprocess.run(
        [sys.executable, "-m", "bisaya", "run", "examples/hello.bis"],
        cwd=ROOT, capture_output=True, text=True, check=True,
    )
    assert result.stdout == "Maayong buntag, kalibutan!\n"
