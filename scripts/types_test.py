"""The types check: the typed modules of pyproject.toml (`[tool.ty.src] include`), as strictly as `mypy --strict` was.

    uv run scripts/types_test.py

Two tools, both of which must pass:

  ty check     the types agree; with the rules pyproject.toml turns on beside ty's own: no value of unknown type
               returned as a typed one, no `list` for `list[int]`, no ignore comment that silences nothing
  ruff check   every argument and every return of the typed modules is annotated (ruff's ANN rules: ty has none
               for a missing annotation, and reads an unannotated function as returning anything)

A value an untyped library hands over (mido, numpy, json) gets its type where it is first held, `x: int = lib.value`:
ty's rule against that (`unsound-assignment`) is left off, as mypy allowed it.
"""
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.stdout.reconfigure(encoding="utf-8")


def main():
    typed = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["tool"]["ty"]["src"]["include"]
    failed = 0
    # --python: the packages of the Python running this, also in a copy with no .venv beside it (scripts/mutation_test.py)
    for name, tool in (("ty", ["ty", "check", "--python", sys.executable]), ("ruff", ["ruff", "check", "--quiet", *typed])):
        done = subprocess.run([sys.executable, "-m", *tool], cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
                              errors="replace")
        if done.returncode:
            failed += 1
            print((done.stdout + done.stderr).rstrip())
        print(f"{'FAIL' if done.returncode else 'ok  '} {name}")
    if failed:
        sys.exit(1)
    print(f"no issues in {len(typed)} typed modules (ty, ruff)")


if __name__ == "__main__":
    main()
