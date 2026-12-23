import QtQuick
import Quickshell
import Quickshell.Io
import qs.Commons as Commons

QtObject {
  id: root

  property var directory: ""

  readonly property var languages: [
    { code: "auto", name: "" },
    { code: "pt-BR", name: "Português" },
    { code: "en", name: "English" },
    { code: "es", name: "Español" }
  ]

  property string choice: "auto"
  property bool persist: true
  readonly property string language: choice !== "auto" && choice !== "" ? choice : Commons.I18n.language
  readonly property string baseLanguage: language.split("-")[0]
  readonly property string directoryPath: String(directory).replace(/^file:\/\//, "").replace(/\/+$/, "")

  readonly property var englishStrings: parseCatalog(englishFile.text)
  readonly property var baseStrings: parseCatalog(baseFile.text)
  readonly property var languageStrings: parseCatalog(languageFile.text)
  readonly property var strings: {
    var merged = ({})
    var layers = [root.englishStrings, root.baseStrings, root.languageStrings]
    for (var i = 0; i < layers.length; i++)
      for (var key in layers[i])
        if (typeof layers[i][key] === "string") merged[key] = layers[i][key]
    return merged
  }

  function t(key, fallback) {
    var value = root.strings[key]
    if (typeof value === "string" && value.length > 0) return value
    return fallback !== undefined ? fallback : key
  }

  function setChoice(code) {
    var known = languages.some(function(l) { return l.code === code })
    if (!known) return
    choice = code
    if (persist) saveChoice()
  }

  function saveChoice() {
    if (saveProc.running) { _saveAgain = true; return }
    saveProc.command = ["python3", "-I", "-B", decodeURIComponent(directoryPath).replace(/\/[^\/]*$/, "") + "/backend/cli.py", "language", choice]
    saveProc.running = true
  }

  property bool _saveAgain: false
  property Process saveProc: Process {
    running: false
    onExited: {
      if (root._saveAgain) { root._saveAgain = false; root.saveChoice() }
      else settingsFile.reload()
    }
  }

  function parseCatalog(raw) {
    try {
      var parsed = JSON.parse(raw || "{}")
      return (parsed && typeof parsed === "object" && !Array.isArray(parsed)) ? parsed : ({})
    } catch (e) {
      return ({})
    }
  }

  function catalogPath(code) {
    if (directoryPath === "" || !/^[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})?$/.test(code)) return ""
    return directoryPath + "/" + code + ".json"
  }

  function settingsDir() {
    var state = Quickshell.env("XDG_STATE_HOME") || (Quickshell.env("HOME") + "/.local/state")
    return state + "/omarchy-climate"
  }

  property Commons.WatchedFile englishFile: Commons.WatchedFile { path: root.catalogPath("en") }
  property Commons.WatchedFile baseFile: Commons.WatchedFile {
    path: root.baseLanguage !== root.language && root.baseLanguage !== "en" ? root.catalogPath(root.baseLanguage) : ""
  }
  property Commons.WatchedFile languageFile: Commons.WatchedFile {
    path: root.language !== "en" ? root.catalogPath(root.language) : ""
  }

  property FileView settingsFile: FileView {
    path: root.persist ? root.settingsDir() + "/settings.json" : ""
    watchChanges: true
    printErrors: false
    onFileChanged: reload()
    onLoaded: {
      try {
        var parsed = JSON.parse(text())
        var code = parsed && typeof parsed.language === "string" ? parsed.language : "auto"
        if (root.languages.some(function(l) { return l.code === code })) root.choice = code
      } catch (e) {
        root.choice = "auto"
      }
    }
  }
}
