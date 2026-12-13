"""The browser code's development tools, as one check: its types (TypeScript) and its Vitest tests.

The browser files listed in tsconfig.json are checked by TypeScript (`checkJs`, `strict`, nothing written), and the
views' modules in tsconfig.views.json the same way but not strictly (untyped parameters allowed): their types come
from JSDoc comments, so the files stay the JavaScript the pages and the Node tests run as they are. Then
Vitest runs scripts/*.test.mjs (vitest.config.mjs), among them the checks that the pages' copies of Lit
and smplr (hearsight/webui/vendor/) are those installed (scripts/vendor_lit.test.mjs, vendor_smplr.test.mjs). All come from npm, pinned in package.json
and package-lock.json and installed once by `npm ci` into node_modules/ (not in git); they run without the network
after that.

How it decides:
  - no Node on PATH: says so and passes, as the other checks of the browser code do;
  - Node, but the tools (or Lit) not installed, or not at the versions package.json pins (a pull that changed them): fails and
    says to run `npm ci`;
  - otherwise runs `tsc -p tsconfig.json`, `tsc -p tsconfig.views.json` and `vitest run` from node_modules/ (not through npm: no shell, no
    network) and fails when either does, with its last lines.

Usage:
  uv run scripts/npm_test.py
      exit code: 0 when all pass (or Node is missing), 1 otherwise
"""

import json
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODULES = ROOT / "node_modules"
# Each tool: its script under node_modules/ and its arguments
TOOLS = {"types": ("typescript/bin/tsc", ["-p", "tsconfig.json"]),
         "view types": ("typescript/bin/tsc", ["-p", "tsconfig.views.json"]),
         "vitest": ("vitest/vitest.mjs", ["run"])}
TAIL = 30  # lines of a failing tool's output shown


def missing():
    """The packages of package.json (its devDependencies and dependencies: Lit and smplr, whose copies the pages load) not installed
    at their pinned version, as "name (wanted, found)"."""
    meta_json = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
    wanted = {**meta_json.get("devDependencies", {}), **meta_json.get("dependencies", {})}
    out = []
    for name, version in wanted.items():
        meta = MODULES / name / "package.json"
        found = json.loads(meta.read_text(encoding="utf-8")).get("version") if meta.exists() else None
        if found != version:
            out.append(f"{name} ({version}, {'not installed' if found is None else found})")
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    node = shutil.which("node")
    if not node:
        print("Node is not installed (no node on PATH): the browser code's types and Vitest tests are not checked")
        return
    lacking = missing()
    if lacking:
        print("FAIL the development tools are not installed as package.json pins them: " + ", ".join(lacking))
        print("     run `npm ci` in the repository root (once, with the network), then this again")
        sys.exit(1)
    def run_tool(item):
        name, (script, args) = item
        done = subprocess.run([node, str(MODULES / script), *args], cwd=ROOT, capture_output=True, text=True,
                              encoding="utf-8", errors="replace")
        return name, done

    with ThreadPoolExecutor(max_workers=len(TOOLS)) as pool:
        results = list(pool.map(run_tool, TOOLS.items()))
    failed = 0
    for name, done in results:
        lines = [line for line in (done.stdout + done.stderr).splitlines() if line.strip()]
        if done.returncode:
            failed += 1
            print(f"FAIL {name} (code {done.returncode})")
            print("\n".join("     " + line for line in lines[-TAIL:]))
        else:
            tests = [line.strip() for line in lines if line.strip().startswith(("Tests ", "No test files"))]
            print(f"{name}: passes" + (f" ({tests[-1]})" if tests else ""))
    print(f"{len(TOOLS) - failed}/{len(TOOLS)} as expected")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
