import QtQuick
import qs.Commons
import qs.Commons as Commons
import qs.Ui
import "Units.js" as Units

BarWidget {
  id: root
  moduleName: "io.github.vitorsavedra.climate"
  implicitWidth: button.implicitWidth
  implicitHeight: button.implicitHeight

  // The shape the bar's summon/hide/toggle routing looks for. The card closes
  // on its own when opened without a click (its outside-click grab finds no
  // pointer), so a hotkey needs a keyboard panel; that is still to come.
  property bool popupOpen: false
  readonly property bool opened: popupOpen
  function open() { popupOpen = true }
  function close() { popupOpen = false }

  ClimateStrings { id: tr; directory: Qt.resolvedUrl("i18n") }

  ClimateService {
    id: climate
    pollSeconds: Number(root.setting("pollSeconds", 60)) || 60
  }

  readonly property var device: climate.selected
  readonly property var dstate: device && device.state ? device.state : null

  function glyph() {
    if (!climate.signedIn || !dstate || !dstate.power) return "\u{F001B}" // air conditioner
    switch (dstate.mode) {
      case "cool": return "\u{F0717}" // snowflake
      case "heat": return "\u{F0238}" // fire
      case "dry": return "\u{F058C}"  // water
      case "fan": return "\u{F0210}"  // fan
      default: return "\u{F006A}"     // autorenew
    }
  }

  function degrees(celsius) {
    var value = Units.toDisplay(celsius, dstate ? dstate.unit : "C")
    if (value === null) return "–"
    var n = Number(value)
    return Commons.I18n.formatNumber(n, n % 1 === 0 ? 0 : 1) + "°"
  }

  function tooltip() {
    if (!climate.signedIn) return tr.t("tooltip.signin")
    if (!device) return tr.t("tooltip.none")
    var name = device.room || device.name
    if (!dstate) return tr.t("tooltip.offline").arg(name)
    if (!dstate.power) return tr.t("tooltip.off").arg(name).arg(degrees(dstate.current))
    return tr.t("tooltip.on").arg(name).arg(tr.t("mode." + dstate.mode)).arg(degrees(dstate.target)).arg(degrees(dstate.current))
  }

  BarIconButton {
    id: button
    anchors.fill: parent
    bar: root.bar
    text: root.glyph()
    labelText: !root.vertical && root.dstate && root.dstate.current !== null ? root.degrees(root.dstate.current) : ""
    dimmed: climate.signedIn && root.dstate !== null && !root.dstate.power
    tooltipText: root.popupOpen ? "" : root.tooltip()
    onPressed: function(mouseButton) {
      if (mouseButton === Qt.MiddleButton) climate.refresh()
      else root.popupOpen = !root.popupOpen
    }
    onWheelMoved: function(delta) {
      if (!root.dstate || !root.dstate.power || !root.dstate.controls.target) return
      var next = Units.stepTarget(root.dstate.target, delta > 0 ? 1 : -1, root.dstate.controls.target, root.dstate.unit)
      if (next !== Number(root.dstate.target)) climate.set(root.device.id, "target", next)
    }
  }

  PopupCard {
    id: popup
    anchorItem: root
    bar: root.bar
    owner: root
    open: root.popupOpen
    contentWidth: popup.fittedContentWidth(Style.space(380))
    contentHeight: popup.fittedContentHeight(card.implicitHeight)
    onOpenChanged: if (open) climate.refresh()

    ClimateCard {
      id: card
      width: parent.width
      service: climate
      strings: tr
      onCloseRequested: root.close()
    }
  }
}
