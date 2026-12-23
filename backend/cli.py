#!/usr/bin/env python3
"""climate: the engine behind the Climate plugin for Omarchy.

Every command prints JSON on stdout, except the interactive `login`.
Errors print {"error": {"code", "message"}} and exit with status 1.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from climate import __version__, providers, qr, store  # noqa: E402
from climate.errors import ClimateError  # noqa: E402

LOGIN_TIMEOUT = 300
LOGIN_POLL = 3


def emit(value) -> None:
    json.dump(value, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")


def find_account(account_id: str | None) -> dict:
    accounts = store.load_accounts()
    if account_id:
        accounts = [a for a in accounts if a["id"] == account_id]
    if not accounts:
        raise ClimateError("No account signed in; run: climate login", code="no_account")
    return accounts[0]


def client_for(account_id: str | None):
    account = find_account(account_id)
    return providers.get(account["provider"]).Client(account)


def persist(client) -> None:
    if client.changed:
        store.put_account(client.account)


def cmd_login(args) -> None:
    provider = providers.get(args.provider)
    login = provider.start_login(args.country)
    text = qr.decode_image(provider.fetch_qr_image(login["image_url"]))
    print(qr.render(text), file=sys.stderr)
    print(f"Open {provider.TITLE} on your phone and scan this code.", file=sys.stderr)
    deadline = time.monotonic() + LOGIN_TIMEOUT
    while time.monotonic() < deadline:
        time.sleep(LOGIN_POLL)
        account = provider.check_login(args.country, login["code"])
        if account:
            store.put_account(account)
            print(f"Signed in as {account['label']}.", file=sys.stderr)
            emit({"account": {"id": account["id"], "label": account["label"], "provider": account["provider"]}})
            return
    raise ClimateError("The QR code was not scanned in time", code="qr_expired")


def cmd_accounts(args) -> None:
    emit(
        {
            "accounts": [
                {"id": a["id"], "label": a.get("label", ""), "provider": a["provider"], "country": a.get("country", "")}
                for a in store.load_accounts()
            ]
        }
    )


def cmd_logout(args) -> None:
    account = find_account(args.account)
    store.remove_account(account["id"])
    emit({"removed": account["id"]})


def cmd_devices(args) -> None:
    client = client_for(args.account)
    try:
        emit({"devices": client.devices_raw() if args.raw else client.devices()})
    finally:
        persist(client)


def cmd_status(args) -> None:
    client = client_for(args.account)
    try:
        emit({"status": client.status(args.device)})
    finally:
        persist(client)


def cmd_model(args) -> None:
    client = client_for(args.account)
    try:
        emit({"model": client.model(args.product_key)})
    finally:
        persist(client)


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="climate", description="Control air conditioners from Omarchy.")
    p.add_argument("--version", action="version", version=f"climate {__version__}")
    sub = p.add_subparsers(dest="command", required=True)

    login = sub.add_parser("login", help="sign in by scanning a QR code with the brand's app")
    login.add_argument("--provider", default=providers.DEFAULT, choices=sorted(providers.PROVIDERS))
    login.add_argument("--country", default="BR", help="the account's country, e.g. BR (default)")
    login.set_defaults(func=cmd_login)

    sub.add_parser("accounts", help="list signed-in accounts").set_defaults(func=cmd_accounts)

    for name, func, help_text in (
        ("logout", cmd_logout, "sign out and forget the account's tokens"),
        ("devices", cmd_devices, "list the account's devices"),
        ("status", cmd_status, "show a device's current state"),
        ("model", cmd_model, "show what a product supports"),
    ):
        cmd = sub.add_parser(name, help=help_text)
        cmd.add_argument("--account", help="account id (default: the first one)")
        cmd.set_defaults(func=func)
        if name == "devices":
            cmd.add_argument("--raw", action="store_true", help="show the provider's fields as they come")
        if name == "status":
            cmd.add_argument("device", help="device id, from `climate devices`")
        if name == "model":
            cmd.add_argument("product_key", help="productKey, from `climate devices`")
    return p


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        args.func(args)
    except ClimateError as err:
        emit({"error": {"code": err.code, "message": str(err)}})
        return 1
    except KeyboardInterrupt:
        return 130
    return 0


if __name__ == "__main__":
    sys.exit(main())
