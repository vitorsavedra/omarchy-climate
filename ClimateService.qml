import QtQuick
import Quickshell.Io

Item {
  id: root
  visible: false

  readonly property string pluginDir: decodeURIComponent(String(Qt.resolvedUrl(".")).replace(/^file:\/\//, "")).replace(/\/$/, "")
  readonly property var engine: ["python3", "-I", "-B", pluginDir + "/backend/cli.py"]

  property int pollSeconds: 60

  property bool loaded: false
  property int accountCount: 0
  property var devices: []
  property string errorCode: ""
  property string errorMessage: ""
  property real updatedAt: 0
  property bool refreshing: stateProc.running

  property string selectedId: ""
  readonly property var selected: pick(devices, selectedId)

  property string loginPhase: ""
  property string loginCountry: ""
  function countryArgs() { return loginCountry !== "" ? ["--country", loginCountry] : [] }
  property string loginQr: ""
  property string loginApp: "TCL Home"
  property int loginQrVersion: 0
  property int _checkVersion: 0

  readonly property bool signedIn: accountCount > 0

  function pick(list, id) {
    if (!list || list.length === 0) return null
    for (var i = 0; i < list.length; i++)
      if (list[i].id === id) return list[i]
    for (var j = 0; j < list.length; j++)
      if (list[j].state && list[j].state.power) return list[j]
    return list[0]
  }

  function parse(text) {
    try {
      var value = JSON.parse(String(text || ""))
      return (value && typeof value === "object") ? value : null
    } catch (e) {
      return null
    }
  }

  function setError(code, message) {
    errorCode = String(code || "")
    errorMessage = String(message || "").slice(0, 200)
  }

  property bool _refreshAgain: false
  property int _generation: 0
  property int _stateGeneration: 0

  function refresh() {
    if (stateProc.running) { _refreshAgain = true; return }
    _stateGeneration = _generation
    stateProc.command = engine.concat(["state"])
    stateProc.running = true
  }

  function applyState(data) {
    if (!data) { setError("provider", "Invalid answer from the engine"); return }
    accountCount = Number(data.accounts) || 0
    var list = Array.isArray(data.devices) ? data.devices.slice(0, 32) : []
    devices = list.filter(function(d) { return d && typeof d.id === "string" && d.id !== "" })
    var problems = Array.isArray(data.problems) ? data.problems : []
    if (problems.length > 0) setError(problems[0].code, problems[0].message)
    else setError("", "")
    updatedAt = Date.now()
    loaded = true
  }

  Process {
    id: stateProc
    running: false
    stdout: StdioCollector { id: stateOut; waitForEnd: true }
    onExited: function(exitCode) {
      var data = root.parse(stateOut.text)
      if (root._stateGeneration !== root._generation) root._refreshAgain = true
      else if (exitCode === 0) root.applyState(data)
      else if (data && data.error) root.setError(data.error.code, data.error.message)
      else root.setError("provider", "The engine failed")
      root.loaded = true
      if (root._refreshAgain) { root._refreshAgain = false; root.refresh() }
    }
  }

  Timer {
    interval: Math.max(15, root.pollSeconds) * 1000
    running: root.loginPhase === ""
    repeat: true
    triggeredOnStart: true
    onTriggered: root.refresh()
  }

  property var _pending: ({})
  property string _pendingDevice: ""
  property bool _sentWhileBusy: false

  function patchLocal(deviceId, name, value) {
    var next = devices.map(function(d) {
      if (d.id !== deviceId || !d.state) return d
      var state = Object.assign({}, d.state)
      if (name === "power" || (state.controls && state.controls[name] === "switch"))
        state[name] = (value === "on")
      else if (name === "target")
        state.target = Number(value)
      else if (name === "self_clean")
        state.self_clean = (value === "on")
      else
        state[name] = value
      if (name === "self_clean" && value === "on") state.power = false
      return Object.assign({}, d, { state: state })
    })
    devices = next
  }

  function set(deviceId, name, value) {
    if (!deviceId) return
    value = String(value)
    if (_pendingDevice !== "" && _pendingDevice !== deviceId) flush()
    _pendingDevice = deviceId
    var pending = Object.assign({}, _pending)
    pending[name] = value
    _pending = pending
    patchLocal(deviceId, name, value)
    sendTimer.restart()
  }

  function flush() {
    sendTimer.stop()
    var names = Object.keys(_pending)
    if (names.length === 0 || _pendingDevice === "") return
    if (setProc.running) { _sentWhileBusy = true; return }
    var args = names.map(function(n) { return n + "=" + root._pending[n] })
    setProc.command = engine.concat(["set", _pendingDevice]).concat(args)
    _pending = ({})
    _pendingDevice = ""
    setProc.running = true
  }

  Timer {
    id: sendTimer
    interval: 450
    onTriggered: root.flush()
  }

  Timer {
    id: settleTimer
    interval: 8000
    onTriggered: root.refresh()
  }

  Process {
    id: setProc
    running: false
    stdout: StdioCollector { id: setOut; waitForEnd: true }
    onExited: function(exitCode) {
      var data = root.parse(setOut.text)
      if (exitCode !== 0) {
        root.setError(data && data.error ? data.error.code : "provider", data && data.error ? data.error.message : "")
        root.refresh()
      } else {
        root.setError("", "")
        settleTimer.restart()
      }
      if (root._sentWhileBusy) { root._sentWhileBusy = false; root.flush() }
    }
  }

  function startLogin() {
    if (loginProc.running) return
    loginPhase = "starting"
    loginProc.command = engine.concat(["login-start"]).concat(countryArgs())
    loginProc.running = true
  }

  function endLogin() {
    loginPhase = ""
    loginPoll.stop()
    loginDeadline.stop()
  }

  function cancelLogin() {
    var waiting = loginPhase !== ""
    endLogin()
    if (waiting) {
      cancelProc.command = engine.concat(["login-cancel"])
      cancelProc.running = true
    }
  }

  Process { id: cancelProc; running: false }

  Process {
    id: loginProc
    running: false
    stdout: StdioCollector { id: loginOut; waitForEnd: true }
    onExited: function(exitCode) {
      var data = root.parse(loginOut.text)
      if (root.loginPhase !== "starting") {
        cancelProc.command = root.engine.concat(["login-cancel"])
        cancelProc.running = true
        return
      }
      if (exitCode !== 0 || !data || typeof data.qr !== "string" || data.qr === "") {
        root.loginPhase = ""
        root.setError(data && data.error ? data.error.code : "provider", data && data.error ? data.error.message : "")
        return
      }
      if (typeof data.country === "string" && /^[A-Z]{2}$/.test(data.country)) root.loginCountry = data.country
      root.loginQr = String(data.qr || "")
      root.loginApp = String(data.app || "TCL Home").slice(0, 40)
      root.loginQrVersion++
      root.loginPhase = "waiting"
      loginDeadline.interval = Math.max(30, Number(data.expiresIn) || 300) * 1000
      loginDeadline.restart()
      loginPoll.restart()
    }
  }

  Timer {
    id: loginPoll
    interval: 3000
    repeat: true
    onTriggered: {
      if (root.loginPhase !== "waiting" || checkProc.running) return
      root._checkVersion = root.loginQrVersion
      checkProc.command = root.engine.concat(["login-check"])
      checkProc.running = true
    }
  }

  Timer {
    id: loginDeadline
    onTriggered: {
      loginPoll.stop()
      root.loginPhase = "expired"
      cancelProc.command = root.engine.concat(["login-cancel"])
      cancelProc.running = true
    }
  }

  Process {
    id: checkProc
    running: false
    stdout: StdioCollector { id: checkOut; waitForEnd: true }
    onExited: function(exitCode) {
      var data = root.parse(checkOut.text)
      if (!data || root._checkVersion !== root.loginQrVersion) return
      if (data.status === "done" && root.loginPhase === "expired") {
        root.endLogin()
        root.refresh()
        return
      }
      if (root.loginPhase !== "waiting") return
      if (data.status === "done") {
        root.endLogin()
        root.setError("", "")
        root.refresh()
      } else if (data.status === "cancelled") {
        root.endLogin()
      } else if (data.status === "expired") {
        loginPoll.stop()
        loginDeadline.stop()
        root.loginPhase = "expired"
      }
    }
  }

  function signOut() {
    if (devices.length === 0 && accountCount === 0) return
    var account = selected ? selected.account : ""
    _generation++
    logoutProc.command = account ? engine.concat(["logout", "--account", account]) : engine.concat(["logout"])
    logoutProc.running = true
  }

  Process {
    id: logoutProc
    running: false
    onExited: { root._generation++; root.devices = []; root.accountCount = 0; root.refresh() }
  }
}
