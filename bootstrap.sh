#!/bin/sh
# Set up music-forge's .venv with ACE-Step 1.5 so `--music acestep` runs real
# score synthesis. Needs Python 3.12/3.13 (PyTorch has no 3.15 wheels).
#
# HARDWARE: the ACE-Step 3.5B model needs a CUDA GPU or a machine with well over
# 24 GB RAM. On a 24 GB Apple-Silicon Mac it loads (with cpu_offload) but spills
# ~32 GB to swap and generation is impractically slow. Prefer a GPU box, or keep
# --music mock. Without this venv, music-forge falls back to system python + mock.
set -e
DIR="$(cd "$(dirname "$0")" && pwd)"
PY=$(command -v python3.12 || command -v python3.13 || command -v python3)
"$PY" -m venv "$DIR/.venv"
"$DIR/.venv/bin/pip" install --quiet --upgrade pip
[ -d "$DIR/ACE-Step" ] || git clone --depth 1 https://github.com/ace-step/ACE-Step "$DIR/ACE-Step"
"$DIR/.venv/bin/pip" install --quiet -e "$DIR/ACE-Step" soundfile
echo "✓ music-forge/.venv ready (ACE-Step 1.5) — run with --music acestep"
echo "  (first run downloads the ~3.5 GB checkpoint; needs a GPU / >24 GB RAM)"
