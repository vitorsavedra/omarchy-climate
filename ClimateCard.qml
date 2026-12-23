import QtQuick
import qs.Commons
import qs.Commons as Commons
import qs.Ui
import "Units.js" as Units

// The card under the bar icon: sign-in when there is no account, otherwise
// the chosen air conditioner's controls. Only controls the device reports are
// shown.
Column {
  id: root
  spacing: Style.space(10)

  required property var service
  required property var strings
  signal closeRequested()

  readonly property color fg: Commons.Color.popups.text
  readonly property var device: service.selected
  readonly property var dstate: device && device.state ? device.state : null
  readonly property var controls: dstate ? dstate.controls : ({})
  readonly property bool on: dstate !== null && dstate.power === true

  property bool showSettings: false

  function t(key) { return strings.t(key) }

  readonly property string unit: dstate && dstate.unit === "F" ? "F" : "C"

  function degrees(celsius) {
    var value = Units.toDisplay(celsius, unit)
    if (value === null) return "–"
    var n = Number(value)
    return Commons.I18n.formatNumber(n, n % 1 === 0 ? 0 : 1) + "°"
  }

  function step(list, current, by) {
    if (!list || list.length === 0) return current
    var i = list.indexOf(current)
    if (i < 0) i = 0
    return list[Math.min(list.length - 1, Math.max(0, i + by))]
  }

  function set(name, value) {
    if (device) service.set(device.id, name, value)
  }

  component Label: Text {
    textFormat: Text.PlainText
    color: root.fg
    font.family: Style.font.family
    font.pixelSize: Style.font.body
    elide: Text.ElideRight
  }

  component Stepper: Row {
    id: stepper
    property string label: ""
    property string value: ""
    property bool canDown: true
    property bool canUp: true
    property bool wrap: false
    signal down()
    signal up()
    width: root.width
    spacing: Style.space(6)
    Label {
      width: parent.width - minus.width - shown.width - plus.width - parent.spacing * 3
      anchors.verticalCenter: parent.verticalCenter
      text: stepper.label
      opacity: 0.75
    }
    Button {
      id: minus
      iconText: stepper.wrap ? (Commons.I18n.rightToLeft ? "\u{F0142}" : "\u{F0141}") : "\u{F0374}"
      enabled: stepper.canDown
      opacity: enabled ? 1 : 0.35
      onClicked: stepper.down()
    }
    Label {
      id: shown
      width: Style.space(110)
      anchors.verticalCenter: parent.verticalCenter
      horizontalAlignment: Text.AlignHCenter
      text: stepper.value
      font.bold: true
    }
    Button {
      id: plus
      iconText: stepper.wrap ? (Commons.I18n.rightToLeft ? "\u{F0141}" : "\u{F0142}") : "\u{F0415}"
      enabled: stepper.canUp
      opacity: enabled ? 1 : 0.35
      onClicked: stepper.up()
    }
  }

  // Sign-in ----------------------------------------------------------------

  Column {
    visible: root.service.loaded && !root.service.signedIn
    width: root.width
    spacing: Style.space(10)

    Label {
      width: parent.width
      text: root.t("signin.title")
      font.pixelSize: Style.font.subtitle
      font.bold: true
    }

    Label {
      visible: root.service.loginPhase === ""
      width: parent.width
      wrapMode: Text.WordWrap
      text: root.strings.t("signin.body").arg(root.service.loginApp)
      opacity: 0.8
    }

    Button {
      visible: root.service.loginPhase === ""
      text: root.strings.t("signin.button").arg(root.service.loginApp)
      iconText: "\u{F0432}"
      bordered: true
      onClicked: root.service.startLogin()
    }

    Label {
      visible: root.service.loginPhase === "starting"
      text: root.t("signin.starting")
      opacity: 0.8
    }

    Rectangle {
      visible: root.service.loginPhase === "waiting"
      anchors.horizontalCenter: parent.horizontalCenter
      width: Style.space(200)
      height: width
      color: "white"
      radius: Style.cornerRadius > 0 ? Style.space(6) : 0
      Image {
        anchors.fill: parent
        anchors.margins: Style.space(6)
        source: root.service.loginQr !== "" ? "file://" + root.service.loginQr + "?v=" + root.service.loginQrVersion : ""
        sourceSize.width: width * 2
        sourceSize.height: height * 2
        fillMode: Image.PreserveAspectFit
        smooth: false
        cache: false
        asynchronous: true
      }
    }

    Label {
      visible: root.service.loginPhase === "waiting"
      width: parent.width
      wrapMode: Text.WordWrap
      horizontalAlignment: Text.AlignHCenter
      text: root.strings.t("signin.scan").arg(root.service.loginApp) + "\n" + root.t("signin.waiting")
      opacity: 0.8
    }

    Label {
      visible: root.service.loginPhase === "expired"
      text: root.t("signin.expired")
    }

    Row {
      visible: root.service.loginPhase === "waiting" || root.service.loginPhase === "expired"
      spacing: Style.space(8)
      Button {
        visible: root.service.loginPhase === "expired"
        text: root.t("signin.again")
        bordered: true
        onClicked: root.service.startLogin()
      }
      Button {
        text: root.t("signin.cancel")
        onClicked: root.service.cancelLogin()
      }
    }
  }

  // Devices ----------------------------------------------------------------

  Label {
    visible: root.service.signedIn && root.service.devices.length === 0 && root.service.loaded
    width: root.width
    wrapMode: Text.WordWrap
    text: root.t("none")
  }

  ButtonGroup {
    visible: root.service.devices.length > 1
    options: root.service.devices.map(function(d) { return { value: d.id, label: d.room || d.name } })
    value: root.device ? root.device.id : ""
    onChanged: function(value) { root.service.selectedId = value }
  }

  // Hero: room temperature and power.
  Item {
    visible: root.device !== null
    width: root.width
    height: Math.max(hero.implicitHeight, power.implicitHeight)

    Column {
      id: hero
      anchors.left: parent.left
      anchors.verticalCenter: parent.verticalCenter
      Label {
        text: root.dstate ? root.degrees(root.dstate.current) : "–"
        font.pixelSize: Style.font.displayLarge
        font.bold: true
      }
      Label {
        text: root.device
          ? (root.dstate ? root.t("room") + " · " + (root.device.room || root.device.name) : root.strings.t("offline").arg(root.device.room || root.device.name))
          : ""
        opacity: 0.7
        font.pixelSize: Style.font.caption
      }
    }

    ToggleSwitch {
      id: power
      visible: root.dstate !== null
      anchors.right: parent.right
      anchors.verticalCenter: parent.verticalCenter
      checked: root.on
      onToggled: root.set("power", root.on ? "off" : "on")
    }
  }

  Column {
    visible: root.dstate !== null
    width: root.width
    spacing: Style.space(8)
    opacity: root.on ? 1 : 0.55

    Stepper {
      visible: !!root.controls.target
      label: root.t("target")
      value: root.dstate ? root.degrees(root.dstate.target) : ""
      canDown: !!root.controls.target && Number(root.dstate.target) > root.controls.target.min
      canUp: !!root.controls.target && Number(root.dstate.target) < root.controls.target.max
      onDown: root.set("target", Units.stepTarget(root.dstate.target, -1, root.controls.target, root.unit))
      onUp: root.set("target", Units.stepTarget(root.dstate.target, 1, root.controls.target, root.unit))
    }

    PanelSeparator { width: root.width; foreground: root.fg }

    PanelSectionHeader { visible: !!root.controls.mode; text: root.t("section.mode"); foreground: root.fg }
    ButtonGroup {
      visible: !!root.controls.mode
      options: (root.controls.mode || []).map(function(m) {
        var icons = { auto: "\u{F006A}", cool: "\u{F0717}", dry: "\u{F058C}", fan: "\u{F0210}", heat: "\u{F0238}" }
        return { value: m, label: "", icon: icons[m] || "", tooltip: root.t("mode." + m) }
      })
      value: root.dstate ? root.dstate.mode : ""
      onChanged: function(value) { root.set("mode", value) }
    }
    Label {
      visible: !!root.controls.mode
      text: root.dstate ? root.t("mode." + root.dstate.mode) : ""
      opacity: 0.7
      font.pixelSize: Style.font.caption
    }

    Stepper {
      visible: !!root.controls.fan
      label: root.t("section.fan")
      value: root.dstate && root.dstate.fan ? root.t("fan." + root.dstate.fan) : ""
      canDown: !!root.controls.fan && root.controls.fan.indexOf(root.dstate.fan) > 0
      canUp: !!root.controls.fan && root.controls.fan.indexOf(root.dstate.fan) < root.controls.fan.length - 1
      onDown: root.set("fan", root.step(root.controls.fan, root.dstate.fan, -1))
      onUp: root.set("fan", root.step(root.controls.fan, root.dstate.fan, 1))
    }

    PanelSeparator { width: root.width; foreground: root.fg; visible: !!root.controls.swing_v || !!root.controls.swing_h }
    PanelSectionHeader { visible: !!root.controls.swing_v || !!root.controls.swing_h; text: root.t("section.airflow"); foreground: root.fg }

    Stepper {
      visible: !!root.controls.swing_v
      wrap: true
      label: root.t("swing_v")
      value: root.dstate && root.dstate.swing_v ? root.t("swing_v." + root.dstate.swing_v) : ""
      onDown: root.set("swing_v", root.step(root.controls.swing_v, root.dstate.swing_v, -1))
      onUp: root.set("swing_v", root.step(root.controls.swing_v, root.dstate.swing_v, 1))
      canDown: !!root.controls.swing_v && root.controls.swing_v.indexOf(root.dstate.swing_v) > 0
      canUp: !!root.controls.swing_v && root.controls.swing_v.indexOf(root.dstate.swing_v) < root.controls.swing_v.length - 1
    }

    Stepper {
      visible: !!root.controls.swing_h
      wrap: true
      label: root.t("swing_h")
      value: root.dstate && root.dstate.swing_h ? root.t("swing_h." + root.dstate.swing_h) : ""
      onDown: root.set("swing_h", root.step(root.controls.swing_h, root.dstate.swing_h, -1))
      onUp: root.set("swing_h", root.step(root.controls.swing_h, root.dstate.swing_h, 1))
      canDown: !!root.controls.swing_h && root.controls.swing_h.indexOf(root.dstate.swing_h) > 0
      canUp: !!root.controls.swing_h && root.controls.swing_h.indexOf(root.dstate.swing_h) < root.controls.swing_h.length - 1
    }

    PanelSeparator { width: root.width; foreground: root.fg }
    PanelSectionHeader { text: root.t("section.features"); foreground: root.fg }

    Grid {
      id: features
      width: root.width
      columns: 2
      columnSpacing: Style.space(6)
      rowSpacing: Style.space(6)
      readonly property var names: ["eco", "sleep", "display", "beep", "health", "antimold", "soft_wind", "heat8"]
        .filter(function(n) { return root.controls[n] === "switch" })

      Repeater {
        model: features.names
        Toggle {
          required property string modelData
          width: (features.width - features.columnSpacing) / 2
          label: root.t("switch." + modelData)
          titleSize: Style.font.bodySmall
          checked: root.dstate ? root.dstate[modelData] === true : false
          foreground: root.fg
          onClicked: root.set(modelData, checked ? "off" : "on")
        }
      }
    }

    // Self-cleaning reads like the switches above, with what it does spelled
    // out beneath, since it turns the unit off.
    Toggle {
      visible: root.controls.self_clean === "action"
      width: root.width
      label: root.dstate && root.dstate.self_clean ? root.t("selfclean.running") : root.t("selfclean")
      description: root.t("selfclean.hint")
      titleSize: Style.font.bodySmall
      checked: root.dstate ? root.dstate.self_clean === true : false
      foreground: root.fg
      onClicked: root.set("self_clean", checked ? "off" : "on")
    }
  }

  // Settings ---------------------------------------------------------------

  Column {
    visible: root.showSettings || !root.service.signedIn
    width: root.width
    spacing: Style.space(8)

    PanelSeparator { width: root.width; foreground: root.fg }
    PanelSectionHeader { text: root.t("settings"); foreground: root.fg }

    Item {
      visible: !!root.controls.unit
      width: root.width
      height: unitGroup.implicitHeight
      Label {
        anchors.left: parent.left
        anchors.verticalCenter: parent.verticalCenter
        text: root.t("unit")
        opacity: 0.75
      }
      ButtonGroup {
        id: unitGroup
        anchors.right: parent.right
        options: [{ value: "C", label: "°C" }, { value: "F", label: "°F" }]
        value: root.unit
        onChanged: function(value) { if (value !== root.unit) root.set("unit", value) }
      }
    }

    Label {
      text: root.t("language")
      opacity: 0.75
    }
    ButtonGroup {
      options: root.strings.languages.map(function(l) {
        return { value: l.code, label: l.code === "auto" ? root.t("language.auto") : l.name }
      })
      value: root.strings.choice
      onChanged: function(value) { root.strings.setChoice(value) }
    }

    Label {
      visible: root.service.signedIn
      width: root.width
      wrapMode: Text.WordWrap
      elide: Text.ElideNone
      opacity: 0.5
      font.pixelSize: Style.font.caption
      text: root.strings.t("add.hint").arg(root.service.loginApp)
    }
  }

  // Footer -----------------------------------------------------------------

  Label {
    visible: root.service.errorCode !== ""
    width: root.width
    wrapMode: Text.WordWrap
    color: Commons.Color.urgent
    text: {
      var code = root.service.errorCode
      if (code === "connection" || code === "auth" || code === "rate_limited") return root.t("error." + code)
      return root.strings.t("error.generic").arg(root.service.errorMessage)
    }
  }

  PanelSeparator { width: root.width; foreground: root.fg; visible: root.service.signedIn && !root.showSettings }

  Item {
    visible: root.service.signedIn
    width: root.width
    height: footerRow.implicitHeight

    Label {
      anchors.left: parent.left
      anchors.right: footerRow.left
      anchors.verticalCenter: parent.verticalCenter
      opacity: 0.6
      font.pixelSize: Style.font.caption
      text: root.service.updatedAt > 0
        ? root.strings.t("updated").arg((function() {
            var locale = Qt.locale(Commons.I18n.formatLocale)
            return locale.toString(new Date(root.service.updatedAt), locale.timeFormat(Locale.ShortFormat))
          })())
        : ""
    }

    Row {
      id: footerRow
      anchors.right: parent.right
      spacing: Style.space(4)
      PanelActionButton {
        iconText: "\u{F0493}"
        tooltipText: root.t("settings")
        foreground: root.fg
        onClicked: root.showSettings = !root.showSettings
      }
      PanelActionButton {
        iconText: "\u{F0450}"
        tooltipText: root.t("refresh")
        foreground: root.fg
        onClicked: root.service.refresh()
      }
      PanelActionButton {
        iconText: "\u{F0343}"
        tooltipText: root.t("signout")
        foreground: root.fg
        onClicked: root.service.signOut()
      }
    }
  }
}
