# Climate

Control your air conditioners from the [Omarchy](https://omarchy.org) bar.

> Work in progress. The engine can sign in to TCL Home and list devices; the
> bar widget comes next.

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
