"""TCL Home, through TCL's cloud.

The air conditioner's Wi-Fi module only talks to TCL's servers, so this is the
way in. Sign-in is a QR code approved in the TCL Home app: no password is
asked for or stored.

The endpoints follow TCL's own open client (github.com/tcl-eaglelab,
tcl-iot-cloud, MIT). Accounts in mainland China use a different API and are
not supported.
"""

from __future__ import annotations

import base64
import binascii
import json
import os
import secrets
import time
from pathlib import Path
from typing import Any
from urllib.parse import quote, urlencode, urljoin, urlsplit

from .. import http
from . import tcl_ac
from ..errors import AuthError, ProviderError

NAME = "tcl-cloud"
TITLE = "TCL Home"

CLIENT_ID = "52109545"
APP_VERSION = "7.4.2"
THOME_VERSION = "7.1.0"
PLATFORM = "ios"
DEVICE_NAME = "omarchy-climate"

# Refresh the token this long before it expires.
REFRESH_WINDOW_MS = 5 * 60 * 1000

REGIONS = {
    "BR": ("https://br.account.tcl.com", "https://br-iot-api-prod.tcljd.com"),
    "US": ("https://us.account.tcl.com", "https://us-iot-api-prod.tcljd.com"),
    "FR": ("https://pa.account.tcl.com", "https://eu-iot-api-prod.tcljd.com"),
    "SG": ("https://sg.account.tcl.com", "https://sgp-iot-api-prod.tcljd.com"),
}

# Countries served from TCL's European region; Brazil and the US have their own,
# and every other country outside mainland China is served from Singapore.
EUROPE = set(
    "AD AL AT AX BA BE BG BY CH CU CY CZ DE DK EE ES FI FO FR GB GG GI GR HR HU "
    "IE IM IR IS IT JE KP LI LT LU LV MC MD ME MK MT NL NO PL PT RO RS RU SE SI "
    "SJ SK SM SY UA VA XK".split()
)

ALLOWED_HOSTS = {urlsplit(url).hostname for pair in REGIONS.values() for url in pair}

# Business codes that mean the token is no longer accepted.
TOKEN_ERRORS = {401, "401", 10020, "10020", 10021, "10021"}


def region_for(country: str) -> str:
    country = country.strip().upper()
    if len(country) != 2 or not country.isalpha():
        raise ProviderError("The country must be a two-letter code, such as BR")
    if country == "CN":
        raise ProviderError("TCL accounts in mainland China are not supported yet")
    if country in ("BR", "US"):
        return country
    return "FR" if country in EUROPE else "SG"


def local_timezone() -> str:
    tz = os.environ.get("TZ", "").lstrip(":")
    if tz and "/" in tz:
        return tz
    try:
        target = Path("/etc/localtime").resolve()
        parts = target.parts
        if "zoneinfo" in parts:
            return "/".join(parts[parts.index("zoneinfo") + 1 :])
    except OSError:
        pass
    return "UTC"


def jwt_claims(token: str) -> dict[str, Any]:
    try:
        payload = token.split(".")[1]
        claims = json.loads(base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4)))
    except (IndexError, ValueError, TypeError, binascii.Error):
        return {}
    return claims if isinstance(claims, dict) else {}


def _token_expiry_ms(token: str) -> int:
    try:
        return int(jwt_claims(token)["exp"]) * 1000
    except (KeyError, TypeError, ValueError):
        return int(time.time() * 1000) + 60 * 60 * 1000


def _ok(response: dict[str, Any]) -> bool:
    return response.get("success") is True or response.get("code") in (1, "1", 200, "200")


def _message(response: dict[str, Any]) -> str:
    text = str(response.get("msg") or response.get("message") or "").strip()
    return text[:200]


# Sign-in ------------------------------------------------------------------


def start_login(country: str) -> dict[str, str]:
    """Ask TCL for a login code; returns the code and the QR image URL."""
    region = region_for(country)
    auth_url = REGIONS[region][0]
    query = urlencode(
        {
            "clientId": CLIENT_ID,
            "width": "400",
            "height": "400",
            "to": "qrlogin",
            "deviceName": DEVICE_NAME,
            "from": f"{DEVICE_NAME}_{int(time.time() * 1000)}",
        }
    )
    _, response = http.request_json(
        "GET", f"{auth_url}/common/getQRCodePic?{query}", allowed_hosts=ALLOWED_HOSTS
    )
    data = response.get("data") or {}
    code = str(data.get("code") or "") if isinstance(data, dict) else ""
    if response.get("status") not in (1, "1") or not code or len(code) > 256:
        raise ProviderError(_message(response) or "TCL did not hand out a login code")
    image_url = str(data.get("imageUrl") or "") or (
        f"{auth_url}/common/generateQRCodePic?" + urlencode({"code": code})
    )
    image_url = urljoin(auth_url, image_url)
    if urlsplit(image_url).hostname != urlsplit(auth_url).hostname:
        raise ProviderError("TCL's QR image is on an unexpected server")
    return {"code": code, "image_url": image_url, "region": region}


def fetch_qr_image(image_url: str) -> bytes:
    _, image = http.request_bytes(
        "GET", image_url, allowed_hosts=ALLOWED_HOSTS, headers={"Accept": "image/*"}, max_bytes=1024 * 1024
    )
    return image


def check_login(country: str, code: str) -> dict[str, Any] | None:
    """The new account once the QR code is approved, None while it is pending."""
    region = region_for(country)
    auth_url = REGIONS[region][0]
    _, response = http.request_json(
        "POST",
        f"{auth_url}/account/checkQRCodeAutor?" + urlencode({"clientId": CLIENT_ID}),
        allowed_hosts=ALLOWED_HOSTS,
        body={"code": code},
    )
    data = response.get("data") if isinstance(response.get("data"), dict) else {}
    token = data.get("token") or data.get("accessToken")
    if response.get("status") in (1, "1") and token:
        token = str(token)
        claims = jwt_claims(token)
        username = str(claims.get("username") or claims.get("sub") or "")
        return {
            "id": f"{NAME}:{username or secrets.token_hex(4)}",
            "provider": NAME,
            "country": country.strip().upper(),
            "label": str(claims.get("nickname") or username or TITLE)[:80],
            "accessToken": token,
            "refreshToken": str(data.get("refreshToken") or ""),
            "tokenExpires": _token_expiry_ms(token),
        }
    message = _message(response).lower()
    if any(word in message for word in ("expire", "invalid", "timeout")):
        raise AuthError("The QR code expired; generate a new one", code="qr_expired")
    return None


# Signed-in calls -----------------------------------------------------------


class Client:
    """One signed-in TCL account. `changed` is set when its tokens rotate."""

    def __init__(self, account: dict[str, Any]) -> None:
        self.account = account
        self.region = region_for(account.get("country", "BR"))
        self.auth_url, self.iot_url = REGIONS[self.region]
        self.timezone = local_timezone()
        self.changed = False

    # Tokens

    def _refresh(self) -> None:
        refresh_token = self.account.get("refreshToken")
        username = str(jwt_claims(self.account.get("accessToken", "")).get("username") or "")
        if not refresh_token or not username:
            raise AuthError("Sign in to TCL Home again")
        _, response = http.request_json(
            "POST",
            f"{self.auth_url}/account/refreshToken?" + urlencode({"clientId": CLIENT_ID}),
            allowed_hosts=ALLOWED_HOSTS,
            body={"refreshToken": refresh_token, "username": username},
        )
        token = response.get("token") or response.get("accessToken")
        if (response.get("status") not in (1, "1") and not _ok(response)) or not token:
            raise AuthError("Sign in to TCL Home again")
        self.account["accessToken"] = str(token)
        self.account["refreshToken"] = str(
            response.get("refreshtoken") or response.get("refreshToken") or refresh_token
        )
        self.account["tokenExpires"] = _token_expiry_ms(self.account["accessToken"])
        self.changed = True

    def _headers(self) -> dict[str, str]:
        token = self.account["accessToken"]
        return {
            "accessToken": token,
            "ssoToken": token,
            "timestamp": str(int(time.time() * 1000)),
            "nonce": secrets.token_hex(16),
            "appVersion": APP_VERSION,
            "THomeVersion": THOME_VERSION,
            "countryCode": self.account.get("country", "BR"),
            "Accept-Language": "en",
            "platform": PLATFORM,
            "timeZone": self.timezone,
        }

    def _call(self, method: str, path: str, body: Any = None, *, retry: bool = True) -> Any:
        if not self.account.get("accessToken"):
            raise AuthError("Sign in to TCL Home first")
        if int(self.account.get("tokenExpires") or 0) <= int(time.time() * 1000) + REFRESH_WINDOW_MS:
            self._refresh()
        status, response = http.request_json(
            method, self.iot_url + path, allowed_hosts=ALLOWED_HOSTS, headers=self._headers(), body=body
        )
        if status in (401, 403) or response.get("code") in TOKEN_ERRORS:
            if not retry:
                raise AuthError("Sign in to TCL Home again")
            self._refresh()
            return self._call(method, path, body, retry=False)
        if status >= 400 or not _ok(response):
            raise ProviderError(_message(response) or f"TCL refused the request (HTTP {status})")
        return response.get("data")

    # API

    def devices_raw(self) -> list[dict[str, Any]]:
        data = self._call("GET", "/v1/tclplus/user/user_devices/openclaw")
        if not isinstance(data, list):
            raise ProviderError("TCL returned an unexpected device list")
        return [d for d in data if isinstance(d, dict)]

    def devices(self) -> list[dict[str, Any]]:
        devices = []
        for d in self.devices_raw():
            device_id = str(d.get("deviceId") or "")
            if not device_id:
                continue
            online = d.get("isOnline", d.get("online"))
            devices.append(
                {
                    "id": device_id,
                    "name": str(d.get("nickName") or d.get("deviceName") or device_id)[:80],
                    "kind": str(d.get("deviceName") or "")[:80],
                    "category": str(d.get("category") or "")[:40],
                    "productKey": str(d.get("productKey") or "")[:80],
                    "room": str(d.get("locationName") or "")[:80],
                    "online": online in (1, "1", True),
                }
            )
        return devices

    def status(self, device_id: str) -> dict[str, Any]:
        data = self._call("POST", "/v1/thing/status/openclaw", {"deviceId": device_id})
        if isinstance(data, dict) and isinstance(data.get("status"), dict):
            return data["status"]
        return data if isinstance(data, dict) else {}

    def model(self, product_key: str) -> dict[str, Any]:
        data = self._call("GET", f"/tsl/{quote(product_key, safe='')}/tsl/openclaw")
        return data if isinstance(data, dict) else {}

    def control(self, device_id: str, properties: dict[str, Any]) -> None:
        self._call(
            "POST",
            f"/v1/control/property/{quote(device_id, safe='')}/openclaw",
            {"msgId": secrets.token_hex(16), "params": [properties], "version": "1.0"},
        )

    # Shared state ------------------------------------------------------------

    def climate_devices(self) -> list[dict[str, Any]]:
        """The account's air conditioners, each with its shared state."""
        result = []
        for device in self.devices():
            if device["category"] != "AC":
                continue
            entry = {
                "id": device["id"],
                "name": device["name"],
                "room": device["room"],
                "online": device["online"],
                "state": None,
            }
            if device["online"]:
                entry["state"] = tcl_ac.describe(self.status(device["id"]))
            result.append(entry)
        return result

    def apply(self, device_id: str, settings: list[tuple[str, str]]) -> dict[str, Any]:
        """Apply shared settings; returns the state they lead to."""
        status = self.status(device_id)
        props: dict[str, Any] = {}
        for name, value in settings:
            change = tcl_ac.translate(name, value, {**status, **props})
            props.update(change)
            status = {**status, **change}
        if props:
            self.control(device_id, props)
        return tcl_ac.describe(status)
