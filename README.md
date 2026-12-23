# Climate

Control your air conditioners from the [Omarchy](https://omarchy.org) bar.

> Work in progress.

## Using it

The bar shows the room temperature of your air conditioner that is on (or the
first one), with an icon for its mode. Click it for the card:

- power, target temperature, mode, fan speed, airflow direction
- ECO, sleep, display, beep, ionizer, anti-mildew, soft breeze, 8 °C heat and
  self-clean, on models that have them
- one tab per air conditioner when you have several

Scroll over the icon to change the target temperature of a unit that is on;
middle-click to refresh.
The card's language follows Omarchy's, or pick Português, English or Español
under the globe icon in the card.

The plugin asks TCL's cloud for the state of your units every 60 seconds while
it is on the bar (set `"pollSeconds"` on the widget in `shell.json` to change
it), and once more a few seconds after each change.

## Supported devices

| Brand | How | Sign-in |
|---|---|---|
| TCL (TCL Home app) | TCL's cloud | QR code scanned in TCL Home |

TCL's Wi-Fi modules accept no local connections, so commands go through TCL's
cloud, the same way the TCL Home app does. Accounts in mainland China are not
supported yet.

## Engine

The plugin drives `backend/cli.py`, a Python program that uses only the
standard library plus `qrencode`, `zbar` and `imagemagick`, which ship with
Omarchy.

```bash
python3 backend/cli.py login --country BR   # scan the QR code with TCL Home
python3 backend/cli.py devices
python3 backend/cli.py status <device-id>
python3 backend/cli.py logout
```

Tokens are stored in `~/.local/state/omarchy-climate/accounts.json`, readable
only by you. No password is ever asked for or stored.

## Credits

The TCL endpoints follow TCL's open client,
[tcl-eaglelab/tcl-smart-home-homeassistant](https://github.com/tcl-eaglelab/tcl-smart-home-homeassistant)
(MIT).

## License

[MIT](LICENSE)
