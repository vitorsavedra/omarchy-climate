// Temperatures arrive and leave in Celsius, whatever unit the device shows;
// these convert for display when the device is set to Fahrenheit.
.pragma library

function toDisplay(celsius, unit) {
  if (celsius === null || celsius === undefined || isNaN(Number(celsius))) return null
  var c = Number(celsius)
  return unit === "F" ? Math.round(c * 9 / 5 + 32) : c
}

// A displayed value back to Celsius, to the half degree the units accept.
function toCelsius(value, unit) {
  var v = Number(value)
  var c = unit === "F" ? (v - 32) * 5 / 9 : v
  return Math.round(c * 2) / 2
}

// The target one step up or down in the device's unit, kept within range.
function stepTarget(celsius, by, spec, unit) {
  var shown = toDisplay(celsius, unit)
  var step = unit === "F" ? 1 : (spec.step || 1)
  var next = toCelsius(shown + by * step, unit)
  // Half-degree rounding can land back on the same Celsius value; push on.
  if (next === Number(celsius)) next = Number(celsius) + by * 0.5
  return Math.min(spec.max, Math.max(spec.min, next))
}
