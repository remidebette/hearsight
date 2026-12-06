#!/usr/bin/env bash
# SheetSage2 in WSL Ubuntu, for band mode's corrector (`live.py --corrector --corrector-wsl`): under Linux PyTorch
# takes FlashAttention for the encoder, a live step 0.42 -> 0.36 s at the same accuracy (PLAN.md).
# The environment lives in ~/ss2work (WSL's own disk is much faster than /mnt/c): this folder's uv.lock synced into
# ~/ss2work/venv. The model files are copied from the Windows Hugging Face cache (accept the terms and run SheetSage2
# once on Windows first), so nothing is downloaded for them. No sudo needed.
# Run inside WSL from the repo: bash models/sheetsage2/setup_wsl.sh
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
WORK="$HOME/ss2work"
mkdir -p "$WORK"

UV="$(command -v uv || true)"
[ -x "$WORK/uvenv/bin/uv" ] && UV="$WORK/uvenv/bin/uv"
if [ -z "$UV" ]; then
  echo "uv is needed in WSL: curl -LsSf https://astral.sh/uv/install.sh | sh" >&2
  exit 1
fi
cd "$HERE"
UV_PROJECT_ENVIRONMENT="$WORK/venv" "$UV" sync --frozen

# the model files from the Windows cache
WIN_HOME="$(wslpath "$(cmd.exe /c 'echo %USERPROFILE%' 2>/dev/null | tr -d '\r')")"
mkdir -p "$HOME/.cache/huggingface/hub"
for repo in models--m-a-p--SheetSage2 models--m-a-p--MERT-v2-FullSong; do
  if [ ! -d "$HOME/.cache/huggingface/hub/$repo" ]; then
    cp -r "$WIN_HOME/.cache/huggingface/hub/$repo" "$HOME/.cache/huggingface/hub/"
  fi
done

"$WORK/venv/bin/python" -c "import torch; print('torch', torch.__version__, 'CUDA', torch.cuda.is_available(), \
'flash', torch.backends.cuda.is_flash_attention_available())"
