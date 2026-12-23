#!/usr/bin/env bash
# Draw the README's screenshots of the card, with sample devices, in the
# current Omarchy theme: docs/images/<scene>-<lang>.png, plus preview.png.
#
#   tools/screenshots.sh            every scene in every language
#   tools/screenshots.sh cool en    one of them
set -euo pipefail

root="$(cd "$(dirname "$0")/.." && pwd)"
out="$root/docs/images"
mkdir -p "$out"

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
mkdir -p "$work/config"
for item in "$OMARCHY_PATH"/shell/*; do
  [[ $(basename "$item") == "shell.qml" ]] || ln -s "$item" "$work/config/$(basename "$item")"
done

shoot() {
  local scene=$1 lang=$2 target="$out/$1-$2.png"
  local url
  url=$(jq -Rn --arg path "$root/tools/screenshots/Preview.qml" '"file://" + ($path | split("/") | map(@uri) | join("/"))')
  cat > "$work/config/shell.qml" <<QML
import QtQuick
import Quickshell
import qs.Commons

ShellRoot {
  id: shell
  property var preview
  property int step: 0
  FloatingWindow {
    id: win
    implicitWidth: 520
    implicitHeight: 1200
    color: "transparent"
    Item { id: host; anchors.fill: parent }
  }
  Timer {
    interval: 600
    repeat: true
    running: true
    onTriggered: {
      if (shell.step === 0) {
        var component = Qt.createComponent($url)
        if (component.status !== Component.Ready) { console.log("SHOT_ERROR " + component.errorString()); Qt.quit(); return }
        shell.preview = component.createObject(host, { scene: "$scene", lang: "$lang" })
        if (!shell.preview) { console.log("SHOT_ERROR " + component.errorString()); Qt.quit(); return }
      } else if (shell.step === 3) {
        var p = shell.preview
        p.grabToImage(function(result) {
          result.saveToFile("$work/shot.png")
          console.log("SHOT_SAVED")
          Qt.quit()
        }, Qt.size(p.width * 2, p.height * 2))
      }
      shell.step++
    }
  }
}
QML
  rm -f "$work/shot.png" "$work/log"
  QT_QPA_PLATFORM=offscreen QT_QPA_PLATFORMTHEME= QT_STYLE_OVERRIDE= \
    timeout 30 quickshell -p "$work/config" --no-color >"$work/log" 2>&1 </dev/null || true
  if [[ ! -s $work/shot.png ]]; then
    echo "$scene/$lang did not render:" >&2
    grep -E "SHOT_ERROR|ERROR|WARN" "$work/log" | grep -v "outside of the config" | head -20 >&2
    return 1
  fi
  magick "$work/shot.png" -strip "$target"
  echo "$target"
}

if (( $# == 2 )); then
  shoot "$1" "$2"
else
  for lang in en pt-BR es; do
    for scene in cool heat settings signin; do
      shoot "$scene" "$lang"
    done
  done
  cp "$out/cool-en.png" "$root/preview.png"
  echo "$root/preview.png"
fi
