#!/usr/bin/env bash
set -euo pipefail
src="$(cd "$(dirname "$0")/.." && pwd)"
dest="${XDG_CONFIG_HOME:-$HOME/.config}/omarchy/plugins/io.github.vitorsavedra.climate"
[[ -L "$dest" ]] && rm "$dest"
mkdir -p "$dest"
tar -C "$src" --exclude=.git --exclude=tools --exclude='__pycache__' --exclude=tests --exclude=docs -cf - . | tar -C "$dest" -xf -
echo "installed to $dest"
