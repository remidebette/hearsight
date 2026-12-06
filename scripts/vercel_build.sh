#!/bin/sh
# The public site as Vercel builds it (vercel.json's buildCommand), for production from main and for the preview of
# every other branch and pull request: the instrument samples (scripts/guide_sounds.py, fetched from the soundfont's
# site: Fluid R3 GM, CC BY 3.0), the single-file guides made public (scripts/build_guides.mjs --site, out/site/), then
# scripts/site_check.py on them: a finding fails the build, so nothing is deployed.
#
# The private folder is not there, so the check says it did not look for the private terms and song names: that is
# done on the maintainer's computer only, by the git hooks (scripts/commit_guard.py at each commit).
# The scripts need Python 3.10 or later: the first one found, else Amazon Linux's python3.11 is installed.
#
# Usage (from the repository's root; Vercel runs it after `npm ci`):
#   sh scripts/vercel_build.sh
set -eu
PY=""
for p in python3.14 python3.13 python3.12 python3.11 python3; do
  if command -v "$p" >/dev/null 2>&1 && "$p" -c 'import sys; sys.exit(sys.version_info < (3, 10))'; then
    PY="$p"
    break
  fi
done
if [ -z "$PY" ]; then
  dnf install -y python3.11 >/dev/null
  PY=python3.11
fi
echo "vercel_build: $($PY --version)"
"$PY" scripts/guide_sounds.py
node scripts/build_guides.mjs --site
"$PY" scripts/site_check.py out/site
