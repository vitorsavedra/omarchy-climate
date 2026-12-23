#!/usr/bin/env bash
# Copy the plugin into Omarchy's plugin folder for testing. A symlink is not
# enough: the shell caches QML that lives outside ~/.config and never re-reads it.
set -euo pipefail
src="$(cd "$(dirname "$0")/.." && pwd)"
dest="${XDG_CONFIG_HOME:-$HOME/.config}/omarchy/plugins/io.github.vitorsavedra.climate"
[[ -L "$dest" ]] && rm "$dest"
mkdir -p "$dest"
tar -C "$src" --exclude=.git --exclude=tools --exclude='__pycache__' --exclude=tests --exclude=docs -cf - . | tar -C "$dest" -xf -
echo "installed to $dest"
