#!/usr/bin/env bash
# Band mode's models in WSL Ubuntu (`live.py --wsl`): BTC, Beat This!, YourMT3+ and the piano model in this folder's
# environment, SheetSage2 in its own (models/sheetsage2/setup_wsl.sh, run at the end). Audio capture stays on Windows.
# Why: with SheetSage2 in WSL and the rest on Windows, Windows programs wait for the GPU work WSL has queued and band
# mode's own steps came ~0.1 s later (models/sheetsage2/PLAN.md, "The corrector"); in one OS they share the GPU fairly.
# The environment lives in ~/bandwork (WSL's own disk is much faster than /mnt/c): this folder's uv.lock synced into
# ~/bandwork/venv. Model files: BTC's and YourMT3+'s are read from the repo, Beat This!'s checkpoint is copied from the
# Windows torch cache (run band mode once on Windows first), so nothing is downloaded for them. No sudo needed.
# Run inside WSL from the repo: bash models/band/setup_wsl.sh
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
WORK="$HOME/bandwork"
mkdir -p "$WORK"

UV="$(command -v uv || true)"
[ -x "$HOME/ss2work/uvenv/bin/uv" ] && UV="$HOME/ss2work/uvenv/bin/uv"
if [ -z "$UV" ]; then
  echo "uv is needed in WSL: curl -LsSf https://astral.sh/uv/install.sh | sh" >&2
  exit 1
fi
cd "$HERE"
UV_PROJECT_ENVIRONMENT="$WORK/venv" "$UV" sync --frozen

# Beat This!'s checkpoint from the Windows cache
CMD="$(command -v cmd.exe || echo /mnt/c/Windows/System32/cmd.exe)"
WIN_HOME="$(wslpath "$("$CMD" /c 'echo %USERPROFILE%' 2>/dev/null | tr -d '\r')")"
CKPT="$HOME/.cache/torch/hub/checkpoints"
mkdir -p "$CKPT"
[ -f "$CKPT/beat_this-final0.ckpt" ] || cp "$WIN_HOME/.cache/torch/hub/checkpoints/beat_this-final0.ckpt" "$CKPT/"

"$WORK/venv/bin/python" -c "import torch; print('band mode: torch', torch.__version__, 'CUDA', torch.cuda.is_available())"

# the corrector
bash "$HERE/../sheetsage2/setup_wsl.sh"
