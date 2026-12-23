"""TCL air conditioners: their properties, in Climate's own words.

`describe` turns a device's raw status into the shared state every provider
reports, listing only the controls the device has. `translate` turns one
shared setting into the raw properties to send, the way the TCL Home app
sends them. Values follow TCL's split and window units; a control a model
lacks is left out rather than guessed.
"""

from __future__ import annotations

from typing import Any

from ..errors import ClimateError

MODES = {0: "auto", 1: "cool", 2: "dry", 3: "fan", 4: "heat"}
MODE_VALUES = {name: value for value, name in MODES.items()}

# Fan levels as TCL Home offers them. Quiet and turbo are levels in the app,
# sent as the lowest or highest speed with their switch on.
FANS = ["auto", "quiet", "low", "mid_low", "medium", "mid_high", "high", "turbo"]
FAN_SPEED = {"auto": 0, "quiet": 2, "low": 2, "mid_low": 3, "medium": 4, "mid_high": 5, "high": 6, "turbo": 6}
SPEED_FAN = {0: "auto", 2: "low", 3: "mid_low", 4: "medium", 5: "mid_high", 6: "high"}

# Louvre positions: swinging over a range, or held at one spot.
VERTICAL = {
    "swing": 1, "swing_up": 2, "swing_down": 3,
    "top": 9, "upper": 10, "middle": 11, "lower": 12, "bottom": 13,
}
HORIZONTAL = {
    "swing": 1, "swing_left": 2, "swing_middle": 3, "swing_right": 4,
    "left": 9, "center_left": 10, "center": 11, "center_right": 12, "right": 13,
}

# On/off switches, by shared name, and the property behind each.
SWITCHES = {
    "eco": "ECO",
    "display": "screen",
    "beep": "beepSwitch",
    "health": "healthy",
    "antimold": "antiMoldew",
    "soft_wind": "softWind",
    "heat8": "eightAddHot",
}

# capabilities[] codes that unlock a control.
CAP_HEAT8 = 21

DEFAULT_MIN, DEFAULT_MAX = 16, 31


def _int(value: Any, default: int = 0) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _num(value: Any) -> float | None:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if -100 <= number <= 150 else None


def _key(table: dict[str, int], value: Any) -> str | None:
    for name, raw in table.items():
        if raw == _int(value, -1):
            return name
    return None


def _caps(status: dict[str, Any]) -> set[int]:
    caps = status.get("capabilities")
    return {_int(c, -1) for c in caps} if isinstance(caps, list) else set()


def describe(status: dict[str, Any]) -> dict[str, Any]:
    """The shared state for one TCL air conditioner."""
    has = status.__contains__
    state: dict[str, Any] = {
        "power": _int(status.get("powerSwitch")) == 1,
        "unit": "F" if _int(status.get("temperatureType")) == 1 else "C",
        "current": _num(status.get("currentTemperature")),
        "errors": [str(e)[:20] for e in status.get("errorCode") or [] if e not in (None, "")][:10],
        "controls": {},
    }
    controls = state["controls"]

    if has("temperatureType"):
        controls["unit"] = ["C", "F"]

    if has("workMode"):
        state["mode"] = MODES.get(_int(status["workMode"]), "auto")
        controls["mode"] = list(MODES.values())

    if has("targetTemperature"):
        low = _num(status.get("lowerTemperatureLimit")) or DEFAULT_MIN
        high = _num(status.get("upperTemperatureLimit")) or DEFAULT_MAX
        state["target"] = _num(status["targetTemperature"])
        controls["target"] = {"min": low, "max": high, "step": 1}

    if has("windSpeed"):
        if _int(status.get("turbo")) == 1:
            fan = "turbo"
        elif _int(status.get("silenceSwitch")) == 1:
            fan = "quiet"
        else:
            fan = SPEED_FAN.get(_int(status["windSpeed"]), "auto")
        state["fan"] = fan
        levels = [f for f in FANS if (f != "turbo" or has("turbo")) and (f != "quiet" or has("silenceSwitch"))]
        controls["fan"] = levels

    if has("verticalDirection"):
        state["swing_v"] = _key(VERTICAL, status["verticalDirection"]) or "swing"
        controls["swing_v"] = list(VERTICAL)

    if has("horizontalDirection"):
        state["swing_h"] = _key(HORIZONTAL, status["horizontalDirection"]) or "swing"
        controls["swing_h"] = list(HORIZONTAL)

    if has("sleep"):
        state["sleep"] = _int(status["sleep"]) != 0
        controls["sleep"] = "switch"

    for name, prop in SWITCHES.items():
        if not has(prop):
            continue
        if name == "heat8" and CAP_HEAT8 not in _caps(status):
            continue
        state[name] = _int(status[prop]) == 1
        controls[name] = "switch"

    if has("selfClean"):
        state["self_clean"] = _int(status["selfClean"]) == 1
        controls["self_clean"] = "action"

    return state


def _bool(value: str) -> int:
    lowered = value.strip().lower()
    if lowered in ("1", "on", "true", "yes"):
        return 1
    if lowered in ("0", "off", "false", "no"):
        return 0
    raise ClimateError(f"Expected on or off, got {value!r}", code="usage")


def _choice(name: str, value: str, options) -> str:
    if value not in options:
        raise ClimateError(f"{name} must be one of: {', '.join(options)}", code="usage")
    return value


def translate(name: str, value: str, status: dict[str, Any]) -> dict[str, Any]:
    """The raw properties that apply one shared setting."""
    controls = describe(status)["controls"]
    if name != "power" and name not in controls:
        raise ClimateError(f"This device has no {name} control", code="unsupported")

    if name == "power":
        return {"powerSwitch": _bool(value)}

    if name == "unit":
        # Only what the unit shows changes: TCL reports and takes Celsius.
        return {"temperatureType": 1 if _choice("unit", value.upper(), controls["unit"]) == "F" else 0}

    if name == "mode":
        mode = _choice("mode", value, controls["mode"])
        # As the app does: leaving a mode clears turbo, ECO and 8 °C heat, and
        # the fan starts on auto (dry runs on low).
        props: dict[str, Any] = {"workMode": MODE_VALUES[mode]}
        for prop in ("turbo", "ECO"):
            if prop in status:
                props[prop] = 0
        if "eightAddHot" in status:
            props["eightAddHot"] = 0
        if "windSpeed" in status:
            props["windSpeed"] = 2 if mode == "dry" else 0
            props["silenceSwitch"] = 0
        return props

    if name == "target":
        spec = controls["target"]
        try:
            target = float(value)
        except ValueError:
            raise ClimateError("target must be a number", code="usage") from None
        target = round(min(max(target, spec["min"]), spec["max"]) * 2) / 2
        props = {"targetTemperature": int(target) if target.is_integer() else target}
        if "targetFahrenheitTemp" in status:
            props["targetFahrenheitTemp"] = round(target * 9 / 5 + 32)
        return props

    if name == "fan":
        fan = _choice("fan", value, controls["fan"])
        props = {"windSpeed": FAN_SPEED[fan]}
        if "turbo" in status:
            props["turbo"] = 1 if fan == "turbo" else 0
        if "silenceSwitch" in status:
            props["silenceSwitch"] = 1 if fan == "quiet" else 0
        if "highTemperatureWind" in status:
            props["highTemperatureWind"] = 0
        return props

    if name == "swing_v":
        position = VERTICAL[_choice("swing_v", value, controls["swing_v"])]
        props = {"verticalDirection": position}
        if "verticalSwitch" in status:
            props["verticalSwitch"] = 1 if position < 8 else 0
        return props

    if name == "swing_h":
        position = HORIZONTAL[_choice("swing_h", value, controls["swing_h"])]
        props = {"horizontalDirection": position}
        if "horizontalSwitch" in status:
            props["horizontalSwitch"] = 1 if position < 8 else 0
        return props

    if name == "sleep":
        return {"sleep": _bool(value)}

    if name == "self_clean":
        # Self-cleaning runs with the unit off.
        on = _bool(value)
        return {"powerSwitch": 0, "selfClean": 1} if on else {"selfClean": 0}

    return {SWITCHES[name]: _bool(value)}
