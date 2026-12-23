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

from climate import __version__, providers, qr, store
from climate.errors import ClimateError

LOGIN_POLL = 3
LANGUAGES = ("auto", "pt-BR", "en", "es")


def default_country() -> str:
    """The account's likely country: the system timezone's (America/Sao_Paulo
    -> BR), else the locale's (es_MX.UTF-8 -> MX), else US."""
    import os
    import re

    from climate.providers.tcl_cloud import local_timezone

    zone = local_timezone()
    try:
        with open("/usr/share/zoneinfo/zone.tab", encoding="utf-8") as table:
            for line in table:
                fields = line.split("\t")
                if len(fields) >= 3 and not line.startswith("#") and fields[2].strip() == zone:
                    return fields[0].strip().upper()
    except OSError:
        pass
    for var in ("LC_ALL", "LC_MESSAGES", "LANG"):
        match = re.match(r"^[a-z]{2,3}_([A-Z]{2})\b", os.environ.get(var, ""))
        if match:
            return match.group(1)
    return "US"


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


def cmd_login(args) -> None:
    provider = providers.get(args.provider)
    login = provider.start_login(args.country)
    text = qr.decode_image(provider.fetch_qr_image(login["image_url"]))
    print(qr.render(text), file=sys.stderr)
    print(f"Open {provider.TITLE} on your phone and scan this code.", file=sys.stderr)
    deadline = time.monotonic() + store.LOGIN_TIMEOUT
    while time.monotonic() < deadline:
        time.sleep(LOGIN_POLL)
        account = provider.check_login(args.country, login["code"])
        if account and time.monotonic() < deadline:
            store.put_account(account)
            print(f"Signed in as {account['label']}.", file=sys.stderr)
            emit({"account": {"id": account["id"], "label": account["label"], "provider": account["provider"]}})
            return
    raise ClimateError("The QR code was not scanned in time", code="qr_expired")


def cmd_login_start(args) -> None:
    """Start a sign-in for the bar.

    The sign-in code stays in Climate's private login.json and its QR code is
    drawn to a private SVG; neither is printed or passed on a command line.
    """
    provider = providers.get(args.provider)
    login = provider.start_login(args.country)
    text = qr.decode_image(provider.fetch_qr_image(login["image_url"]))
    country = args.country.strip().upper()
    pending = {"provider": args.provider, "country": country, "code": login["code"], "started": int(time.time())}
    target = store.start_login(pending, qr.render(text, "SVG"))
    emit({"provider": args.provider, "country": country, "qr": str(target), "expiresIn": store.LOGIN_TIMEOUT, "app": provider.TITLE})


def cmd_login_check(args) -> None:
    """Check the waiting sign-in: pending, expired, cancelled or done."""
    pending = store.pending_login()
    if not pending or pending.get("provider") not in providers.PROVIDERS:
        emit({"status": "cancelled"})
        return
    if store.login_expired(pending):
        store.cancel_login(pending["code"])
        emit({"status": "expired"})
        return
    provider = providers.get(pending["provider"])
    try:
        account = provider.check_login(str(pending.get("country") or "US"), pending["code"])
    except ClimateError as err:
        if err.code == "qr_expired":
            store.cancel_login(pending["code"])
            emit({"status": "expired"})
            return
        raise
    if not account:
        emit({"status": "pending"})
        return
    status = store.finish_login(pending["code"], account)
    if status != "done":
        emit({"status": status})
        return
    emit({"status": "done", "account": {"id": account["id"], "label": account["label"], "provider": account["provider"]}})


def cmd_login_cancel(args) -> None:
    store.cancel_login()
    emit({"status": "cancelled"})


def cmd_language(args) -> None:
    store.save_language(args.language)
    emit({"language": args.language})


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
    emit({"devices": client.devices_raw() if args.raw else client.devices()})


def cmd_status(args) -> None:
    client = client_for(args.account)
    emit({"status": client.status(args.device)})


def cmd_model(args) -> None:
    client = client_for(args.account)
    emit({"model": client.model(args.product_key)})


def cmd_state(args) -> None:
    """Every signed-in account's air conditioners, in the shared format."""
    accounts = store.load_accounts()
    devices, problems = [], []
    for account in accounts:
        client = providers.get(account["provider"]).Client(account)
        try:
            for device in client.climate_devices():
                devices.append({**device, "account": account["id"], "provider": account["provider"]})
        except ClimateError as err:
            problems.append({"account": account["id"], "code": err.code, "message": str(err)})
    emit({"accounts": len(accounts), "devices": devices, "problems": problems, "time": int(time.time())})


def parse_settings(pairs: list[str]) -> list[tuple[str, str]]:
    settings = []
    for pair in pairs:
        name, sep, value = pair.partition("=")
        if not sep or not name or not value:
            raise ClimateError(f"Expected name=value, got {pair!r}", code="usage")
        settings.append((name.strip(), value.strip()))
    return settings


def cmd_set(args) -> None:
    settings = parse_settings(args.settings)
    client = client_for(args.account)
    emit({"device": args.device, "state": client.apply(args.device, settings)})


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="climate", description="Control air conditioners from Omarchy.")
    p.add_argument("--version", action="version", version=f"climate {__version__}")
    sub = p.add_subparsers(dest="command", required=True)

    login = sub.add_parser("login", help="sign in by scanning a QR code with the brand's app")
    login.add_argument("--provider", default=providers.DEFAULT, choices=sorted(providers.PROVIDERS))
    login.add_argument("--country", default=None, help="the account's country, e.g. BR (default: from the system locale)")
    login.set_defaults(func=cmd_login)

    start = sub.add_parser("login-start", help="start a sign-in and draw its QR code to a file (for the bar)")
    start.add_argument("--provider", default=providers.DEFAULT, choices=sorted(providers.PROVIDERS))
    start.add_argument("--country", default=None)
    start.set_defaults(func=cmd_login_start)
    sub.add_parser("login-check", help="check whether the sign-in was approved (for the bar)").set_defaults(func=cmd_login_check)
    sub.add_parser("login-cancel", help="drop the sign-in waiting to be scanned").set_defaults(func=cmd_login_cancel)

    language = sub.add_parser("language", help="save the card's language (for the bar)")
    language.add_argument("language", choices=LANGUAGES)
    language.set_defaults(func=cmd_language)

    sub.add_parser("accounts", help="list signed-in accounts").set_defaults(func=cmd_accounts)
    sub.add_parser("state", help="every air conditioner and its state, for the bar").set_defaults(func=cmd_state)

    for name, func, help_text in (
        ("logout", cmd_logout, "sign out and forget the account's tokens"),
        ("devices", cmd_devices, "list the account's devices"),
        ("status", cmd_status, "show a device's current state"),
        ("model", cmd_model, "show what a product supports"),
        ("set", cmd_set, "change settings, e.g. power=on mode=cool target=23 fan=auto"),
    ):
        cmd = sub.add_parser(name, help=help_text)
        cmd.add_argument("--account", help="account id (default: the first one)")
        cmd.set_defaults(func=func)
        if name == "devices":
            cmd.add_argument("--raw", action="store_true", help="show the provider's fields as they come")
        if name == "status":
            cmd.add_argument("device", help="device id, from `climate devices`")
        if name == "set":
            cmd.add_argument("device", help="device id, from `climate state`")
            cmd.add_argument("settings", nargs="+", metavar="name=value")
        if name == "model":
            cmd.add_argument("product_key", help="productKey, from `climate devices`")
    return p


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    if getattr(args, "country", "") is None:
        args.country = default_country()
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
