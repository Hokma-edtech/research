"""Run the checks and reproduce all five raw records in a temporary directory."""
from pathlib import Path
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
ENV = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1",
           MKL_NUM_THREADS="1", PYTHONHASHSEED="0")


def run(directory, *args):
    subprocess.run([sys.executable, "-B", "-W", "error", *args],
                   cwd=directory, env=ENV, check=True)


def main():
    run(ROOT, "check_designs.py")
    run(ROOT, "-m", "unittest", "-v", "test_architecture")
    with tempfile.TemporaryDirectory() as tmp:
        for name in ("recover.py", "study.py"):
            shutil.copyfile(ROOT / name, Path(tmp) / name)
        run(tmp, "study.py")
        for n in (6, 12, 16, 32, 64):
            name = f"worlds{n}.json"
            if (ROOT / name).read_bytes() != (Path(tmp) / name).read_bytes():
                raise RuntimeError(f"Byte comparison failed for {name}")
            print(f"{name} reproduced byte for byte", flush=True)
    run(ROOT, "tables.py")


if __name__ == "__main__":
    main()
