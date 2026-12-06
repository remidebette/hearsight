#!/usr/bin/env bash
# Set up Google Magenta's MT3 (JAX / T5X) in WSL Ubuntu.
# Environment and checkpoints live in ~/mt3work (WSL's own filesystem is much faster than /mnt/c).
# Run as the normal WSL user, after: sudo apt-get install python3-venv python3-dev git build-essential libsndfile1
set -euo pipefail

WORK="$HOME/mt3work"
mkdir -p "$WORK"
cd "$WORK"

if [ ! -d mt3 ]; then
  git clone --depth 1 https://github.com/magenta/mt3.git
fi
if [ ! -d venv ]; then
  python3 -m venv venv
fi
# shellcheck disable=SC1091
. venv/bin/activate
pip install -q -U pip wheel
pip install -q "jax[cuda12]"
pip install -q -e ./mt3
python -c "import jax; print('jax', jax.__version__, jax.devices())"

# Checkpoints are in the public GCS bucket gs://mt3/checkpoints/{ismir2021,mt3}
mkdir -p checkpoints
python - <<'EOF'
import json, os, urllib.request
for name in ("mt3", "ismir2021"):
    url = f"https://storage.googleapis.com/storage/v1/b/mt3/o?prefix=checkpoints/{name}/"
    items = json.load(urllib.request.urlopen(url)).get("items", [])
    for it in items:
        dest = os.path.join(os.environ["HOME"], "mt3work", it["name"])
        if it["name"].endswith("/") or os.path.exists(dest):
            continue
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        urllib.request.urlretrieve(it["mediaLink"], dest)
    total = sum(int(i["size"]) for i in items)
    print(f"checkpoint {name}: {len(items)} files, {total / 1e6:.0f} MB")
EOF
