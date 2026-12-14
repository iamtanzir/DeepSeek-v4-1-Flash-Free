"""Protect small secrets at rest.

On Windows the API key is encrypted with DPAPI (per-user, per-machine), so a
copied settings.json cannot be read on another account or PC. Elsewhere it is
stored with a clear ``plain:`` prefix rather than pretending to be encrypted.

Stored form: ``dpapi:<base64>`` or ``plain:<text>``.
"""

from __future__ import annotations

import base64
import ctypes
import sys
from ctypes import wintypes

DPAPI_PREFIX = "dpapi:"
PLAIN_PREFIX = "plain:"


class _DataBlob(ctypes.Structure):
    _fields_ = [
        ("cbData", wintypes.DWORD),
        ("pbData", ctypes.POINTER(ctypes.c_char)),
    ]


def _blob(data: bytes) -> tuple[_DataBlob, ctypes.Array]:
    buffer = ctypes.create_string_buffer(data, len(data))
    return _DataBlob(len(data), ctypes.cast(buffer, ctypes.POINTER(ctypes.c_char))), buffer


def _crypt(protect: bool, data: bytes) -> bytes:
    crypt32 = ctypes.windll.crypt32
    kernel32 = ctypes.windll.kernel32
    blob_in, _keep = _blob(data)
    blob_out = _DataBlob()
    if protect:
        ok = crypt32.CryptProtectData(
            ctypes.byref(blob_in), None, None, None, None, 0, ctypes.byref(blob_out)
        )
    else:
        ok = crypt32.CryptUnprotectData(
            ctypes.byref(blob_in), None, None, None, None, 0, ctypes.byref(blob_out)
        )
    if not ok:
        raise OSError("DPAPI call failed")
    try:
        return ctypes.string_at(blob_out.pbData, blob_out.cbData)
    finally:
        kernel32.LocalFree(blob_out.pbData)


def protect(text: str) -> str:
    """Encrypt for this user; returns the string to store in JSON."""
    if not text:
        return ""
    if sys.platform == "win32":
        try:
            return DPAPI_PREFIX + base64.b64encode(_crypt(True, text.encode("utf-8"))).decode("ascii")
        except OSError:
            pass
    return PLAIN_PREFIX + text


def unprotect(stored: str) -> str:
    """Decrypt a stored value; tolerates old unprefixed plaintext."""
    stored = str(stored or "")
    if not stored:
        return ""
    if stored.startswith(DPAPI_PREFIX):
        if sys.platform != "win32":
            return ""
        try:
            raw = base64.b64decode(stored[len(DPAPI_PREFIX):])
            return _crypt(False, raw).decode("utf-8", "replace")
        except (OSError, ValueError):
            return ""
    if stored.startswith(PLAIN_PREFIX):
        return stored[len(PLAIN_PREFIX):]
    return stored  # legacy value written before protection existed
