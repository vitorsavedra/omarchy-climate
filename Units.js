.pragma library

function toDisplay(celsius, unit) {
  if (celsius === null || celsius === undefined || isNaN(Number(celsius))) return null
  var c = Number(celsius)
  return unit === "F" ? Math.round(c * 9 / 5 + 32) : c
}

function toCelsius(value, unit) {
  var v = Number(value)
  var c = unit === "F" ? (v - 32) * 5 / 9 : v
  return Math.round(c * 2) / 2
}

function stepTarget(celsius, by, spec, unit) {
  var shown = toDisplay(celsius, unit)
  var step = unit === "F" ? 1 : (spec.step || 1)
  var next = toCelsius(shown + by * step, unit)
  if (next === Number(celsius)) next = Number(celsius) + by * 0.5
  return Math.min(spec.max, Math.max(spec.min, next))
}
