"""QR codes: read the provider's image, draw it again locally.

The provider sends a QR image; only the text inside it is kept (read with
zbarimg) so nothing remote is ever shown. qrencode draws it again for the
terminal or as an SVG for the bar. ImageMagick, zbar and qrencode all ship
with Omarchy.
"""

from __future__ import annotations

import shutil
import struct
import subprocess
import tempfile

from .errors import ClimateError

MAX_TEXT = 2048
MAX_SIDE = 4096


def _need(tool: str, package: str) -> str:
    path = shutil.which(tool)
    if not path:
        raise ClimateError(f"{tool} is missing; install the {package} package", code="dependency")
    return path


def _png_size(image: bytes) -> tuple[int, int]:
    if image[:8] != b"\x89PNG\r\n\x1a\n" or image[12:16] != b"IHDR":
        raise ClimateError("The login QR code is not a PNG image", code="qr")
    width, height = struct.unpack(">II", image[16:24])
    if not (0 < width <= MAX_SIDE and 0 < height <= MAX_SIDE):
        raise ClimateError("The login QR code has an unexpected size", code="qr")
    return width, height


def _run(args: list[str], **kwargs) -> subprocess.CompletedProcess:
    return subprocess.run(args, capture_output=True, timeout=15, check=False, **kwargs)


def _zbar(path: str) -> str | None:
    result = _run([_need("zbarimg", "zbar"), "--quiet", "--raw", path])
    lines = result.stdout.decode("utf-8", "replace").strip().splitlines()
    if result.returncode != 0 or not lines or len(lines[0]) > MAX_TEXT:
        return None
    return lines[0]


def decode_image(image: bytes) -> str:
    """The text in a QR image.

    A brand logo over the middle keeps zbar from reading it, so when the
    first read fails the middle fifth is blanked; the code's error
    correction covers what that removes.
    """
    width, height = _png_size(image)
    magick = _need("magick", "imagemagick")
    with tempfile.TemporaryDirectory(prefix="climate-qr-") as tmp:
        plain, masked = f"{tmp}/plain.png", f"{tmp}/masked.png"
        if _run([magick, "png:-", "-strip", f"png:{plain}"], input=image).returncode != 0:
            raise ClimateError("The login QR code is not a valid image", code="qr")
        text = _zbar(plain)
        if text is None:
            box = f"rectangle {width * 2 // 5},{height * 2 // 5} {width * 3 // 5},{height * 3 // 5}"
            _run([magick, plain, "-fill", "white", "-draw", box, f"png:{masked}"])
            text = _zbar(masked)
    if text is None:
        raise ClimateError("Could not read the login QR code", code="qr")
    return text


def render(text: str, kind: str = "UTF8") -> str:
    """Draw `text` as a QR code: UTF8 for a terminal, SVG for the bar.

    The text holds the sign-in code, so it goes in on stdin, never in the
    command line where other processes could list it.
    """
    qrencode = _need("qrencode", "qrencode")
    result = _run([qrencode, "-t", kind, "-m", "2", "-o", "-"], input=text.encode())
    if result.returncode != 0:
        raise ClimateError("Could not draw the QR code", code="qr")
    return result.stdout.decode()
