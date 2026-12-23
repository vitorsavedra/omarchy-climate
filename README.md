# Climate

**Your air conditioners, one click away in the [Omarchy](https://omarchy.org) bar.**
Power, temperature, mode, fan, airflow and every feature your unit has, without reaching for your phone.

![Omarchy](https://img.shields.io/badge/Omarchy-shell_plugin-1e66f5)
![QML](https://img.shields.io/badge/Qt_Quick-QML-41CD52?logo=qt&logoColor=white)
![Python](https://img.shields.io/badge/python-stdlib_only-3776AB?logo=python&logoColor=white)
![Languages](https://img.shields.io/badge/languages-en--US_%7C_pt--BR_%7C_es-8839ef)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

**English** · [Português (Brasil)](docs/README.pt-BR.md) · [Español](docs/README.es.md)

<p align="center">
  <img src="docs/images/cool-en.png" width="400" alt="The Climate card under the bar: the office unit cooling a 26° room to 23°, with mode, fan, airflow and feature controls">
</p>

## About

Climate puts your air conditioners in the Omarchy bar. The bar shows the room
temperature and what the unit is doing, and a click opens a card with every
control the unit offers, laid out like the rest of the Omarchy shell and drawn
in your theme.

It signs in to the manufacturer's cloud with a QR code you scan in the
manufacturer's app, so it never sees your password. Each brand is a small
provider behind one shared set of controls, so the card works the same for any
of them.

## Screenshots

| Heating the bedroom | Settings | Passwordless sign-in |
| :---: | :---: | :---: |
| <img src="docs/images/heat-en.png" width="260" alt="The bedroom unit heating a 19° room to 22° on the quiet fan"> | <img src="docs/images/settings-en.png" width="260" alt="The settings section with the unit and language choices"> | <img src="docs/images/signin-en.png" width="260" alt="The sign-in QR code waiting to be scanned in TCL Home"> |
| _One tab per unit, with its own mode and fan_ | _°C or °F, and the card's language_ | _Scan once in the manufacturer's app_ |

## Getting started

```sh
omarchy plugin add https://github.com/vitorsavedra/omarchy-climate --enable
omarchy bar put io.github.vitorsavedra.climate --section right
```

1. Click the air conditioner icon in the bar and choose **Sign in with TCL Home**.
2. In the TCL Home app, tap the scan icon and scan the QR code in the card.
3. Approve the sign-in on your phone. Your units appear within seconds.

The session renews itself. Units you pair in the manufacturer's app later show
up in the card on their own.

## Using it

| Action | Result |
| --- | --- |
| Click | Open or close the card |
| Scroll over the icon | Raise or lower the target temperature of a running unit |
| Middle-click | Refresh now |
| Hover | Unit, mode, target and room temperature |

Quick changes, such as several presses of **+**, go out as a single command.
The card shows each change at once and confirms it with the cloud a few seconds
later.

## Features

- **The bar at a glance.** Room temperature and an icon for the mode of the
  unit that is running: cool, heat, dry, fan or auto.
- **Every control in one card.** Power, target temperature, mode, fan speed
  from quiet to turbo, vertical and horizontal airflow, ECO, sleep, display,
  beep, ionizer, anti-mildew, soft breeze, 8 °C heat and self-clean.
- **Only what your unit has.** Each control appears when the unit reports it,
  so the card fits every model.
- **All your units.** One tab per air conditioner, across rooms and accounts.
- **Celsius or Fahrenheit.** Switches the unit's own display setting, the same
  one as in the manufacturer's app.
- **Passwordless sign-in.** A QR code approved in the manufacturer's app. Your
  password is never asked for or stored.
- **At home in Omarchy.** Your theme, Omarchy's language or English,
  Português or Español, and the shell's own controls and motion.
- **Nothing to install.** A Python engine on the standard library, plus
  `qrencode`, `zbar` and `imagemagick`, which ship with Omarchy.

## Supported brands

| Brand | App | Connection | Sign-in |
| --- | --- | --- | --- |
| TCL | TCL Home | TCL's cloud | QR code |

TCL's Wi-Fi modules only talk to TCL's cloud, so commands travel over the
internet, as they do from the TCL Home app. Accounts from mainland China use a
separate service that Climate does not connect to.

## Settings

The gear icon in the card holds the **unit** (°C or °F) and the **language**
(Automatic follows Omarchy). The card refreshes every 60 seconds while it is on
the bar; to change that:

```sh
omarchy bar set io.github.vitorsavedra.climate pollSeconds 120
```

## Command line

The card is driven by `backend/cli.py`, which also works on its own and answers
in JSON:

```sh
cli=~/.config/omarchy/plugins/io.github.vitorsavedra.climate/backend/cli.py
python3 "$cli" login                      # sign in with a QR code (country from your timezone, or --country XX)
python3 "$cli" state                      # every unit and its state
python3 "$cli" set <device-id> power=on mode=cool target=23 fan=auto
python3 "$cli" logout                     # sign out and forget the tokens
```

| Setting | Values |
| --- | --- |
| `power` | `on`, `off` |
| `mode` | `auto`, `cool`, `dry`, `fan`, `heat` |
| `target` | °C, within the unit's range |
| `fan` | `auto`, `quiet`, `low`, `mid_low`, `medium`, `mid_high`, `high`, `turbo` |
| `swing_v` | `swing`, `swing_up`, `swing_down`, `top`, `upper`, `middle`, `lower`, `bottom` |
| `swing_h` | `swing`, `swing_left`, `swing_middle`, `swing_right`, `left`, `center_left`, `center`, `center_right`, `right` |
| `unit` | `C`, `F` |
| `eco`, `sleep`, `display`, `beep`, `health`, `antimold`, `soft_wind`, `heat8`, `self_clean` | `on`, `off` |

## Privacy

- Tokens live in `~/.local/state/omarchy-climate/accounts.json`, readable only
  by you.
- Only the manufacturer's own servers are contacted. Any other address, and any
  redirect, is refused.
- Nothing remote is displayed: the sign-in QR code is redrawn locally and device
  names are shown as plain text.
- The card calls the engine with fixed arguments and never builds a shell
  command from data.
- Background traffic is one device list per account and one state request per
  online unit, every 60 seconds by default.

## Project structure

```text
manifest.json          Plugin manifest for the Omarchy shell
BarWidget.qml          The bar icon and the card around it
ClimateCard.qml        The card's controls
ClimateService.qml     Runs the engine, keeps state, batches changes, polls
ClimateStrings.qml     Translations with a language override
Units.js               Celsius and Fahrenheit conversions
i18n/                  en, pt-BR and es strings
backend/
  cli.py               The engine's command line
  climate/
    providers/         One module per brand (tcl_cloud.py, tcl_ac.py)
    http.py            HTTPS client with host allowlists and size limits
    qr.py              Reads the sign-in QR code and redraws it
    store.py           Private token storage
tools/                 Local install and README screenshots
docs/                  Translations of this README and its images
```

## Development

```sh
tools/dev-install.sh       # copy the plugin into ~/.config/omarchy/plugins
omarchy restart shell      # load the new code
tools/screenshots.sh       # redraw docs/images and preview.png in your theme
```

A new brand is a module in `backend/climate/providers/` that signs in, lists
devices and translates the shared settings, registered in
`providers/__init__.py`. A new language is one file in `i18n/` named with
Omarchy's language code. Commits follow
[Conventional Commits](https://www.conventionalcommits.org).

## Removal

```sh
python3 ~/.config/omarchy/plugins/io.github.vitorsavedra.climate/backend/cli.py logout
omarchy plugin remove io.github.vitorsavedra.climate
rm -rf ~/.local/state/omarchy-climate
```

Removing the plugin changes nothing on your units or in your manufacturer
account.

## Credits

Made by Vitor Savedra.

TCL's endpoints follow TCL's open client,
[tcl-eaglelab/tcl-smart-home-homeassistant](https://github.com/tcl-eaglelab/tcl-smart-home-homeassistant),
and the units' properties were cross-checked with
[nemesa/ha-tcl-home-unofficial-integration](https://github.com/nemesa/ha-tcl-home-unofficial-integration),
both MIT.

Climate is an independent project, not affiliated with, endorsed by or
sponsored by any air conditioner manufacturer. Brand and product names are
trademarks of their respective owners.

## License

[MIT](LICENSE)
