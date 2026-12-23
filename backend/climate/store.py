"""Climate's private files.

Everything lives in $XDG_STATE_HOME/omarchy-climate/, a directory that must be
a real directory owned by the user (a link there is refused) and is kept 0700:

- accounts.json   each signed-in account's tokens
- login.json      the sign-in waiting for its QR code to be scanned
- login-qr.svg    that sign-in's QR code, for the card to show

Files are created 0600 under a temporary name and renamed into place, so a
write never follows a link and never leaves a readable file behind. Every
read-modify-write of accounts.json or login.json holds an exclusive lock, so
a sign-in, a token refresh and a sign-out running at once cannot undo one
another.
"""

from __future__ import annotations

import contextlib
import errno
import fcntl
import json
import os
import stat
import tempfile
from pathlib import Path
from typing import Any, Callable, Iterator

from .errors import AuthError, ClimateError

ACCOUNTS = "accounts.json"
LOGIN = "login.json"
LOGIN_QR = "login-qr.svg"
MAX_FILE = 1024 * 1024

_lock_depth = 0
_lock_fd = -1


def state_dir() -> Path:
    base = os.environ.get("XDG_STATE_HOME") or os.path.expanduser("~/.local/state")
    Path(base).mkdir(mode=0o700, parents=True, exist_ok=True)
    path = Path(base) / "omarchy-climate"
    try:
        os.mkdir(path, 0o700)
    except FileExistsError:
        pass
    try:
        fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    except OSError as err:
        if err.errno in (errno.ELOOP, errno.ENOTDIR):
            raise ClimateError(f"{path} must be a directory, not a link or a file", code="state") from err
        raise
    try:
        info = os.fstat(fd)
        if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid():
            raise ClimateError(f"{path} must be a directory owned by you", code="state")
        if stat.S_IMODE(info.st_mode) != 0o700:
            os.fchmod(fd, 0o700)
    finally:
        os.close(fd)
    return path


@contextlib.contextmanager
def lock() -> Iterator[None]:
    """Hold Climate's state lock; nested use in one process is allowed."""
    global _lock_depth, _lock_fd
    if _lock_depth == 0:
        fd = os.open(state_dir() / ".lock", os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW | os.O_CLOEXEC, 0o600)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
        except BaseException:
            os.close(fd)
            raise
        _lock_fd = fd
    _lock_depth += 1
    try:
        yield
    finally:
        _lock_depth -= 1
        if _lock_depth == 0:
            os.close(_lock_fd)
            _lock_fd = -1


def read_private(name: str) -> str | None:
    try:
        fd = os.open(state_dir() / name, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC)
    except FileNotFoundError:
        return None
    with os.fdopen(fd, "rb") as handle:
        if not stat.S_ISREG(os.fstat(handle.fileno()).st_mode):
            return None
        return handle.read(MAX_FILE).decode("utf-8", "replace")


def write_private(name: str, text: str) -> Path:
    """Write a 0600 file atomically: created under a fresh name, then renamed."""
    target = state_dir() / name
    fd, tmp = tempfile.mkstemp(dir=target.parent, prefix=f".{name}.")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            os.fchmod(handle.fileno(), 0o600)
            handle.write(text)
        os.replace(tmp, target)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise
    return target


def remove_private(name: str) -> None:
    (state_dir() / name).unlink(missing_ok=True)


def _read_json(name: str) -> Any:
    try:
        return json.loads(read_private(name) or "null")
    except ValueError:
        return None


def load_accounts() -> list[dict[str, Any]]:
    data = _read_json(ACCOUNTS)
    accounts = data.get("accounts") if isinstance(data, dict) else None
    return [a for a in accounts or [] if isinstance(a, dict) and a.get("id")]


def save_accounts(accounts: list[dict[str, Any]]) -> None:
    write_private(ACCOUNTS, json.dumps({"accounts": accounts}, indent=2))


def put_account(account: dict[str, Any]) -> None:
    """Add a newly signed-in account, replacing an older sign-in of it."""
    with lock():
        accounts = [a for a in load_accounts() if a["id"] != account["id"]]
        accounts.append(account)
        save_accounts(accounts)


def remove_account(account_id: str) -> bool:
    with lock():
        accounts = load_accounts()
        kept = [a for a in accounts if a["id"] != account_id]
        save_accounts(kept)
        return len(kept) != len(accounts)


def refresh_account(
    account: dict[str, Any], renew: Callable[[dict[str, Any]], dict[str, Any]]
) -> dict[str, Any]:
    """Renew an account's tokens without racing other processes.

    Under the lock the account is read again: if it was signed out meanwhile
    the renewal is refused, and if another process already renewed it its
    tokens are used as they are. Otherwise `renew` gets the stored account
    and returns it renewed, and that is saved.
    """
    with lock():
        stored = next((a for a in load_accounts() if a["id"] == account["id"]), None)
        if stored is None:
            raise AuthError("This account was signed out")
        if stored.get("accessToken") != account.get("accessToken"):
            return stored
        renewed = renew(dict(stored))
        accounts = [renewed if a["id"] == renewed["id"] else a for a in load_accounts()]
        save_accounts(accounts)
        return renewed


def start_login(login: dict[str, Any], qr_svg: str) -> Path:
    with lock():
        write_private(LOGIN, json.dumps(login))
        return write_private(LOGIN_QR, qr_svg)


def pending_login() -> dict[str, Any] | None:
    data = _read_json(LOGIN)
    if isinstance(data, dict) and isinstance(data.get("code"), str) and data["code"]:
        return data
    return None


def finish_login(code: str, account: dict[str, Any]) -> bool:
    """Save the account only if this sign-in is still the one waiting."""
    with lock():
        current = pending_login()
        if not current or current["code"] != code:
            return False
        put_account(account)
        cancel_login()
        return True


def cancel_login() -> None:
    with lock():
        remove_private(LOGIN)
        remove_private(LOGIN_QR)
