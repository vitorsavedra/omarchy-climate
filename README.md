<div align="center">

# Climate

**Control your air conditioners from the [Omarchy](https://omarchy.org) bar.**

Power, temperature, mode, fan, airflow and every feature your unit has, one click away.

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Omarchy shell plugin](https://img.shields.io/badge/Omarchy-shell%20plugin-1e66f5)
![Python standard library](https://img.shields.io/badge/python-stdlib%20only-3776ab)
![Languages](https://img.shields.io/badge/i18n-en%20%C2%B7%20pt--BR%20%C2%B7%20es-8839ef)

**English** · [Português (Brasil)](docs/README.pt-BR.md) · [Español](docs/README.es.md)

</div>

---

## Contents

- [Features](#features)
- [Supported devices](#supported-devices)
- [Requirements](#requirements)
- [Installation](#installation)
- [Getting started](#getting-started)
- [Using the widget](#using-the-widget)
- [Settings](#settings)
- [Command line](#command-line)
- [Privacy and security](#privacy-and-security)
- [How it works](#how-it-works)
- [Troubleshooting](#troubleshooting)
- [Removal](#removal)
- [Contributing](#contributing)
- [Credits](#credits)
- [License](#license)

## Features

- **At a glance in the bar**: the room temperature and an icon for the current
  mode (cool, heat, dry, fan, auto) of the unit that is running.
- **Full control in one card**: power, target temperature, mode, fan speed
  (including quiet and turbo), vertical and horizontal airflow, and on/off
  features such as ECO, sleep, display, beep, ionizer, anti-mildew, soft breeze,
  8 °C heat and self-clean.
- **Only what your unit has**: each control appears only when the device
  reports it.
- **Several units, one place**: a tab per air conditioner. Devices you add in
  the manufacturer's app appear on their own.
- **Celsius or Fahrenheit**: switches the unit's own display setting, the same
  one as in the manufacturer's app.
- **Passwordless sign-in**: scan a QR code with the manufacturer's app. Your
  password is never asked for or stored.
- **Follows Omarchy**: your theme, and Omarchy's language or one you pick
  (English, Português, Español).
- **Light**: a single Python program on the standard library. Nothing to
  install beyond what Omarchy already ships.

## Supported devices

| Brand | App | Connection | Sign-in | Status |
|---|---|---|---|---|
| TCL | TCL Home | TCL's cloud | QR code | Supported |

Tested with TCL split air conditioners sold in Brazil. Window and portable units
use the same cloud and should work; reports are welcome. Accounts registered in
mainland China use a different service and are not supported yet.

TCL's Wi-Fi modules accept no local connections: they only talk to TCL's cloud.
Commands therefore go through the internet, as they do from the TCL Home app,
and take a few seconds to reach the unit.

More brands can be added as providers. See [Contributing](#contributing).

## Requirements

- [Omarchy](https://omarchy.org) with the Omarchy shell
- `python3`, `qrencode`, `zbar` and `imagemagick`, all installed with Omarchy
- An account in the manufacturer's app with your air conditioners already
  paired to it

## Installation

From git:

```bash
omarchy plugin add https://github.com/vitorsavedra/omarchy-climate --enable
omarchy bar put io.github.vitorsavedra.climate --section right
```

Or by hand:

```bash
git clone https://github.com/vitorsavedra/omarchy-climate \
  ~/.config/omarchy/plugins/io.github.vitorsavedra.climate
omarchy plugin enable io.github.vitorsavedra.climate
omarchy bar put io.github.vitorsavedra.climate --section right
```

## Getting started

1. Click the air conditioner icon in the bar.
2. Choose **Sign in with TCL Home**. A QR code appears in the card.
3. On your phone, open **TCL Home**, tap the scan icon and scan the code.
   Use the app's scanner, not the camera.
4. Approve the sign-in in the app. The card switches to your devices within a
   few seconds.

The session renews itself. You will only see the QR code again if you sign out
or TCL ends the session.

## Using the widget

| Action | Result |
|---|---|
| Click | Open or close the card |
| Scroll over the icon | Raise or lower the target temperature of a unit that is on |
| Middle-click | Refresh now |
| Hover | Device, mode, target and room temperature |

Changes made in a quick sequence, such as several presses of **+**, are sent as
a single command. The card shows a change at once and confirms it with the
cloud a few seconds later.

To pair a new air conditioner, add it in the manufacturer's app. It shows up in
the card by itself.

## Settings

Open the card and click the gear icon:

- **Unit**: °C or °F. This changes the unit's own display setting.
- **Language**: Automatic (follows Omarchy), Português, English or Español.

The language choice is kept in `~/.local/state/omarchy-climate/settings.json`.

### Refresh interval

The widget asks the cloud for your units' state every 60 seconds while it is on
the bar, and once more a few seconds after each change. To change the interval
(15 seconds at the least):

```bash
omarchy bar set io.github.vitorsavedra.climate pollSeconds 120
```

## Command line

The widget is driven by `backend/cli.py`, which can also be used on its own.
Every command prints JSON, except the interactive `login`.

```bash
cli=~/.config/omarchy/plugins/io.github.vitorsavedra.climate/backend/cli.py

python3 "$cli" login --country BR        # sign in with a QR code in the terminal
python3 "$cli" accounts                  # signed-in accounts
python3 "$cli" state                     # every air conditioner and its state
python3 "$cli" set <device-id> power=on mode=cool target=23 fan=auto
python3 "$cli" logout                    # sign out and forget the tokens
```

| Setting | Values |
|---|---|
| `power` | `on`, `off` |
| `mode` | `auto`, `cool`, `dry`, `fan`, `heat` |
| `target` | a temperature in °C, within the unit's range |
| `fan` | `auto`, `quiet`, `low`, `mid_low`, `medium`, `mid_high`, `high`, `turbo` |
| `swing_v` | `swing`, `swing_up`, `swing_down`, `top`, `upper`, `middle`, `lower`, `bottom` |
| `swing_h` | `swing`, `swing_left`, `swing_middle`, `swing_right`, `left`, `center_left`, `center`, `center_right`, `right` |
| `unit` | `C`, `F` |
| `eco`, `sleep`, `display`, `beep`, `health`, `antimold`, `soft_wind`, `heat8`, `self_clean` | `on`, `off` |

`state` lists the controls each device accepts under `controls`.

## Privacy and security

- **No password.** Sign-in is a QR code approved in the manufacturer's app.
- **Tokens stay on your computer**, in
  `~/.local/state/omarchy-climate/accounts.json`, readable only by your user
  (mode `0600`).
- **Only the manufacturer's servers are contacted.** For TCL these are
  `*.account.tcl.com` and `*-iot-api-prod.tcljd.com`, chosen by your account's
  country. Any other address, and any redirect, is refused.
- **No remote content is shown.** The sign-in QR code is read and drawn again
  locally. Device names are shown as plain text.
- **No shell commands are built from data.** The widget calls the engine with a
  fixed list of arguments.
- **Background traffic is limited** to one device list per account and one
  state request per online unit each refresh interval.

Plugins run inside the Omarchy shell without a sandbox. Read the code before
installing any plugin, this one included.

## How it works

```
Bar widget (QML)  ──>  backend/cli.py  ──>  provider  ──>  manufacturer's cloud  ──>  air conditioner
 BarWidget.qml          JSON over stdout     tcl_cloud.py     (HTTPS)
 ClimateCard.qml                             tcl_ac.py
 ClimateService.qml
```

- `ClimateService.qml` runs the engine, keeps the state, groups quick changes
  into one command, and polls.
- `backend/cli.py` speaks one shared vocabulary for every brand: `power`,
  `mode`, `target`, `fan`, `swing_v` and so on.
- Each provider translates that vocabulary to and from its brand's API. A
  control a model lacks is left out, never guessed.

## Troubleshooting

**The icon shows no temperature.** The unit may be offline in the
manufacturer's app, or the session may have ended. Open the card: it says which.

**The QR code is refused or expires.** Generate a new one from the card. Scan it
with the scanner inside TCL Home, not the phone's camera, and make sure the app
is signed in to the account that owns the units.

**A change takes a while to show.** The cloud takes a few seconds to report a
change back, sometimes up to a minute. The card already shows what you set.

**Anything else.** Run the engine yourself to see the full error:

```bash
python3 ~/.config/omarchy/plugins/io.github.vitorsavedra.climate/backend/cli.py state
```

## Removal

```bash
python3 ~/.config/omarchy/plugins/io.github.vitorsavedra.climate/backend/cli.py logout
omarchy plugin remove io.github.vitorsavedra.climate
rm -rf ~/.local/state/omarchy-climate
```

The last line deletes the saved tokens and settings. Removing the plugin never
changes anything on your air conditioners or in your manufacturer account.

## Contributing

Issues and pull requests are welcome, especially for new brands and models.

- **A new brand** is a new module in `backend/climate/providers/` that signs in,
  lists devices, and translates the shared settings to its API. Register it in
  `providers/__init__.py`.
- **A new language** is one more file in `i18n/`, named with Omarchy's
  language code. Untranslated strings fall back to English.
- **Commits** follow [Conventional Commits](https://www.conventionalcommits.org)
  in English.

To try a change on your own bar:

```bash
tools/dev-install.sh
omarchy restart shell
```

## Credits

TCL's endpoints follow TCL's open client,
[tcl-eaglelab/tcl-smart-home-homeassistant](https://github.com/tcl-eaglelab/tcl-smart-home-homeassistant)
(MIT). The meaning of the air conditioners' properties was cross-checked with
[nemesa/ha-tcl-home-unofficial-integration](https://github.com/nemesa/ha-tcl-home-unofficial-integration)
(MIT).

This project is not affiliated with, endorsed by, or sponsored by TCL. TCL and
TCL Home are trademarks of their respective owners.

## License

[MIT](LICENSE) © 2026 Vitor Savedra
