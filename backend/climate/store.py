"""Climate's private files.

Everything lives in $XDG_STATE_HOME/omarchy-climate/, a directory that must be
a real directory owned by the user (a link there is refused) and is kept 0700:

- accounts.json   each signed-in account's tokens
- login.json      the sign-in waiting for its QR code to be scanned
- login-qr.svg    that sign-in's QR code, for the card to show
- settings.json   the language chosen in the card

Files are created 0600 under a temporary name and renamed into place, so a
write never follows a link and never leaves a readable file behind. Files are
opened relative to the verified directory, and one that is not a regular file
of the user's with a single link is refused before it is read. Every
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
import secrets
import stat
import time
from pathlib import Path
from typing import Any, Callable, Iterator

from .errors import AuthError, ClimateError

ACCOUNTS = "accounts.json"
LOGIN = "login.json"
LOGIN_QR = "login-qr.svg"
SETTINGS = "settings.json"
LOCK = ".lock"
LOGIN_TIMEOUT = 300
MAX_FILE = 1024 * 1024

_lock_depth = 0
_lock_fd = -1


def _state_path() -> Path:
    base = os.environ.get("XDG_STATE_HOME") or os.path.expanduser("~/.local/state")
    return Path(base) / "omarchy-climate"


@contextlib.contextmanager
def _state_dir() -> Iterator[int]:
    """The verified state directory, as a descriptor to open its files from."""
    path = _state_path()
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    try:
        os.mkdir(path, 0o700)
    except FileExistsError:
        pass
    try:
        fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC)
    except OSError as err:
        if err.errno in (errno.ELOOP, errno.ENOTDIR):
            raise ClimateError(f"{path} must be a directory, not a link or a file", code="state") from err
        raise
    try:
        info = os.fstat(fd)
        if info.st_uid != os.getuid():
            raise ClimateError(f"{path} must be a directory owned by you", code="state")
        if stat.S_IMODE(info.st_mode) != 0o700:
            os.fchmod(fd, 0o700)
        yield fd
    finally:
        os.close(fd)


def _require_private(name: str, info: os.stat_result) -> None:
    if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or info.st_nlink != 1:
        raise ClimateError(
            f"{_state_path() / name} must be a regular file owned by you, with no other links; remove it and sign in again",
            code="state",
        )


def _open_private(dir_fd: int, name: str, flags: int) -> int:
    """Open an existing state file once it is known to be safe.

    The type is checked before opening, so a pipe or a device is never
    opened, and again on the descriptor in case the name was swapped in
    between; O_NONBLOCK keeps even that swap from blocking.
    """
    _require_private(name, os.stat(name, dir_fd=dir_fd, follow_symlinks=False))
    try:
        fd = os.open(name, flags | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC, dir_fd=dir_fd)
    except OSError as err:
        if err.errno in (errno.ELOOP, errno.ENXIO):
            raise ClimateError(f"{_state_path() / name} is not a regular file", code="state") from err
        raise
    try:
        info = os.fstat(fd)
        _require_private(name, info)
        if stat.S_IMODE(info.st_mode) != 0o600:
            os.fchmod(fd, 0o600)
    except BaseException:
        os.close(fd)
        raise
    return fd


@contextlib.contextmanager
def lock() -> Iterator[None]:
    """Hold Climate's state lock; nested use in one process is allowed."""
    global _lock_depth, _lock_fd
    if _lock_depth == 0:
        with _state_dir() as dir_fd:
            try:
                os.close(os.open(LOCK, os.O_RDWR | os.O_CREAT | os.O_EXCL | os.O_CLOEXEC, 0o600, dir_fd=dir_fd))
            except FileExistsError:
                pass
            fd = _open_private(dir_fd, LOCK, os.O_RDWR)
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
    with _state_dir() as dir_fd:
        try:
            fd = _open_private(dir_fd, name, os.O_RDONLY)
        except FileNotFoundError:
            return None
    with os.fdopen(fd, "rb") as handle:
        return handle.read(MAX_FILE).decode("utf-8", "replace")


def write_private(name: str, text: str) -> Path:
    """Write a 0600 file atomically: created under a fresh name, then renamed."""
    tmp = f".{name}.{secrets.token_hex(8)}"
    with _state_dir() as dir_fd:
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC, 0o600, dir_fd=dir_fd)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                os.fchmod(handle.fileno(), 0o600)
                handle.write(text)
            os.replace(tmp, name, src_dir_fd=dir_fd, dst_dir_fd=dir_fd)
        except BaseException:
            with contextlib.suppress(FileNotFoundError):
                os.unlink(tmp, dir_fd=dir_fd)
            raise
    return _state_path() / name


def remove_private(name: str) -> None:
    with _state_dir() as dir_fd, contextlib.suppress(FileNotFoundError):
        os.unlink(name, dir_fd=dir_fd)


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


def save_language(code: str) -> None:
    write_private(SETTINGS, json.dumps({"language": code}, indent=2) + "\n")


def login_expired(login: dict[str, Any]) -> bool:
    started = login.get("started")
    if not isinstance(started, (int, float)):
        return True
    return not 0 <= time.time() - started < LOGIN_TIMEOUT


def finish_login(code: str, account: dict[str, Any]) -> str:
    """Save the account only if this sign-in is still waiting and in time.

    Both are checked under the lock, just before saving, so an approval that
    was being checked when the deadline passed is dropped.
    """
    with lock():
        current = pending_login()
        if not current or current["code"] != code:
            return "cancelled"
        if login_expired(current):
            cancel_login()
            return "expired"
        put_account(account)
        cancel_login()
        return "done"


def cancel_login(code: str | None = None) -> None:
    """Drop the waiting sign-in; with `code`, only if it is still that one."""
    with lock():
        if code is not None:
            current = pending_login()
            if not current or current["code"] != code:
                return
        remove_private(LOGIN)
        remove_private(LOGIN_QR)
