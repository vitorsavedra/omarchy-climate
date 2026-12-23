"""Accounts on disk, readable only by the user.

$XDG_STATE_HOME/omarchy-climate/accounts.json holds each signed-in account's
tokens. The directory is 0700 and the file 0600; it is written atomically.
"""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Any


def state_dir() -> Path:
    base = os.environ.get("XDG_STATE_HOME") or os.path.expanduser("~/.local/state")
    path = Path(base) / "omarchy-climate"
    path.mkdir(mode=0o700, parents=True, exist_ok=True)
    os.chmod(path, 0o700)
    return path


def _accounts_file() -> Path:
    return state_dir() / "accounts.json"


def load_accounts() -> list[dict[str, Any]]:
    try:
        data = json.loads(_accounts_file().read_text())
    except FileNotFoundError:
        return []
    except (OSError, ValueError):
        return []
    accounts = data.get("accounts") if isinstance(data, dict) else None
    return [a for a in accounts or [] if isinstance(a, dict) and a.get("id")]


def save_accounts(accounts: list[dict[str, Any]]) -> None:
    target = _accounts_file()
    fd, tmp = tempfile.mkstemp(dir=target.parent, prefix=".accounts.")
    try:
        with os.fdopen(fd, "w") as handle:
            os.fchmod(handle.fileno(), 0o600)
            json.dump({"accounts": accounts}, handle, indent=2)
        os.replace(tmp, target)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def put_account(account: dict[str, Any]) -> None:
    accounts = [a for a in load_accounts() if a["id"] != account["id"]]
    accounts.append(account)
    save_accounts(accounts)


def remove_account(account_id: str) -> bool:
    accounts = load_accounts()
    kept = [a for a in accounts if a["id"] != account_id]
    save_accounts(kept)
    return len(kept) != len(accounts)
