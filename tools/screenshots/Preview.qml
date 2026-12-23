import QtQuick
import qs.Commons
import qs.Commons as Commons
import qs.Ui
import "../.."

// The card as the bar shows it, with sample devices instead of a cloud
// account, for the README's screenshots. tools/screenshots.sh draws it.
Item {
  id: root

  property string scene: "cool"
  property string lang: "en"

  implicitWidth: surface.width
  implicitHeight: surface.height

  function device(id, name, room, power, mode, target, current, fan, extra) {
    var state = {
      power: power, unit: "C", current: current, errors: [], mode: mode, target: target, fan: fan,
      swing_v: "swing", swing_h: "center", sleep: false, eco: false, display: true, beep: true,
      health: false, antimold: true, soft_wind: false, heat8: false, self_clean: false,
      controls: {
        unit: ["C", "F"], mode: ["auto", "cool", "dry", "fan", "heat"],
        target: { min: 16, max: 31, step: 1 },
        fan: ["auto", "quiet", "low", "mid_low", "medium", "mid_high", "high", "turbo"],
        swing_v: ["swing", "swing_up", "swing_down", "top", "upper", "middle", "lower", "bottom"],
        swing_h: ["swing", "swing_left", "swing_middle", "swing_right", "left", "center_left", "center", "center_right", "right"],
        sleep: "switch", eco: "switch", display: "switch", beep: "switch", health: "switch",
        antimold: "switch", soft_wind: "switch", heat8: "switch", self_clean: "action"
      }
    }
    for (var k in extra) state[k] = extra[k]
    return { id: id, name: name, room: room, online: true, account: "sample", state: state }
  }

  QtObject {
    id: sample
    property bool loaded: true
    property int accountCount: root.scene === "signin" ? 0 : 1
    readonly property bool signedIn: accountCount > 0
    property var devices: signedIn ? [
      root.device("a", "Office", root.lang === "en" ? "Office" : root.lang === "es" ? "Oficina" : "Escritório", true, "cool", 23, 26, "medium", {}),
      root.device("b", "Living room", root.lang === "en" ? "Living room" : root.lang === "es" ? "Sala" : "Sala", false, "cool", 24, 29, "auto", {}),
      root.device("c", "Bedroom", root.lang === "en" ? "Bedroom" : root.lang === "es" ? "Dormitorio" : "Quarto", true, "heat", 22, 19, "quiet", { sleep: true })
    ] : []
    property string selectedId: root.scene === "heat" ? "c" : "a"
    readonly property var selected: {
      for (var i = 0; i < devices.length; i++) if (devices[i].id === selectedId) return devices[i]
      return devices.length ? devices[0] : null
    }
    property string errorCode: ""
    property string errorMessage: ""
    property real updatedAt: new Date(2026, 11, 23, 9, 41).getTime()
    property string loginPhase: root.scene === "signin" ? "waiting" : ""
    property string loginApp: "TCL Home"
    property string loginQr: Qt.resolvedUrl("sample-qr.svg").toString().replace(/^file:\/\//, "")
    property int loginQrVersion: 1
    function set(id, name, value) {}
    function refresh() {}
    function signOut() {}
    function startLogin() {}
    function cancelLogin() {}
  }

  ClimateStrings {
    id: strings
    directory: Qt.resolvedUrl("../../i18n")
    persist: false
    choice: root.lang
  }

  BorderSurface {
    id: surface
    width: Style.space(380) + Style.spacing.popupPadding * 2
    height: card.implicitHeight + Style.spacing.popupPadding * 2
    color: Commons.Color.popups.background
    borderSpec: Border.localOrSurfaceSpec("popups", "border", Commons.Color.popups.border, Commons.Color.popups.border, Math.max(1, Style.space(2)))
    padding: Style.spacing.popupPadding
    radius: Style.cornerRadius

    ClimateCard {
      id: card
      x: Style.spacing.popupPadding
      y: Style.spacing.popupPadding
      width: Style.space(380)
      service: sample
      strings: strings
      showSettings: root.scene === "settings"
    }
  }
}
