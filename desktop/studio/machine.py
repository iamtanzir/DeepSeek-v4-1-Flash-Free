"""Machine facts read with the standard library only."""

from __future__ import annotations

import ctypes
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

GB = 1024**3


def models_dir() -> Path:
    """Where downloaded weights go. Override with TANZIR_MODELS_DIR."""
    env = os.environ.get("TANZIR_MODELS_DIR")
    if env:
        return Path(env).expanduser().resolve()
    return (Path.home() / "AI Models" / "Tanzir Studio").resolve()


def data_dir() -> Path:
    """Where chats, skills and settings live. Override with TANZIR_STUDIO_DATA."""
    env = os.environ.get("TANZIR_STUDIO_DATA")
    if env:
        path = Path(env).expanduser().resolve()
    else:
        base = os.environ.get("LOCALAPPDATA") or str(Path.home() / ".cache")
        path = (Path(base) / "TanzirAIStudio" / "data").resolve()
    path.mkdir(parents=True, exist_ok=True)
    return path


class _MemoryStatusEx(ctypes.Structure):
    _fields_ = [
        ("dwLength", ctypes.c_ulong),
        ("dwMemoryLoad", ctypes.c_ulong),
        ("ullTotalPhys", ctypes.c_ulonglong),
        ("ullAvailPhys", ctypes.c_ulonglong),
        ("ullTotalPageFile", ctypes.c_ulonglong),
        ("ullAvailPageFile", ctypes.c_ulonglong),
        ("ullTotalVirtual", ctypes.c_ulonglong),
        ("ullAvailVirtual", ctypes.c_ulonglong),
        ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
    ]


def ram_gb() -> tuple[float, float]:
    """(total, available) physical RAM in GiB."""
    if sys.platform == "win32":
        stat = _MemoryStatusEx()
        stat.dwLength = ctypes.sizeof(_MemoryStatusEx)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat)):
            return (
                round(stat.ullTotalPhys / GB, 1),
                round(stat.ullAvailPhys / GB, 1),
            )
    try:
        pages = os.sysconf("SC_PHYS_PAGES")
        page = os.sysconf("SC_PAGE_SIZE")
        total = pages * page / GB
        return (round(total, 1), round(total, 1))
    except (AttributeError, ValueError, OSError):
        return (0.0, 0.0)


def disk_free_gb(path: Path) -> tuple[float, float]:
    """(free, total) GiB on the volume that holds ``path``."""
    probe = path
    while not probe.exists() and probe.parent != probe:
        probe = probe.parent
    try:
        usage = shutil.disk_usage(probe)
    except OSError:
        return (0.0, 0.0)
    return (round(usage.free / GB, 1), round(usage.total / GB, 1))


def cpu_name() -> str:
    name = platform.processor() or ""
    if sys.platform == "win32":
        try:
            import winreg

            key = winreg.OpenKey(
                winreg.HKEY_LOCAL_MACHINE,
                r"HARDWARE\DESCRIPTION\System\CentralProcessor\0",
            )
            value, _ = winreg.QueryValueEx(key, "ProcessorNameString")
            name = str(value).strip()
        except OSError:
            pass
    return name or "Unknown CPU"


def _first_line(command: list[str], timeout: float = 2.0) -> str:
    try:
        done = subprocess.run(
            command, capture_output=True, text=True, timeout=timeout, check=False
        )
    except (OSError, subprocess.SubprocessError):
        return ""
    for line in (done.stdout or done.stderr or "").splitlines():
        if line.strip():
            return line.strip()
    return ""


def _webview2_version() -> str:
    if sys.platform != "win32":
        return ""
    try:
        import winreg
    except ImportError:
        return ""
    client = r"SOFTWARE\WOW6432Node\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}"
    for hive in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
        try:
            key = winreg.OpenKey(hive, client)
            value, _ = winreg.QueryValueEx(key, "pv")
            return str(value).strip()
        except OSError:
            continue
    return ""


def _long_paths_enabled() -> bool | None:
    if sys.platform != "win32":
        return None
    try:
        import winreg

        key = winreg.OpenKey(
            winreg.HKEY_LOCAL_MACHINE,
            r"SYSTEM\CurrentControlSet\Control\FileSystem",
        )
        value, _ = winreg.QueryValueEx(key, "LongPathsEnabled")
        return bool(int(value))
    except (OSError, ValueError, TypeError):
        return None


def _check(key: str, label: str, state: str, detail: str) -> dict:
    return {"key": key, "label": label, "state": state, "detail": detail}


def setup_checks(quick: bool = False) -> dict:
    """Prerequisite diagnostics for this PC, read live (stdlib only).

    ``quick`` skips subprocess version probes (used by tests). Every row is
    measured here; nothing is assumed from the catalog or the environment
    of another machine.
    """
    checks: list[dict] = []

    checks.append(
        _check(
            "python",
            "Python runtime",
            "ok",
            f"Python {platform.python_version()} · {platform.machine()}",
        )
    )

    webview2 = _webview2_version()
    if webview2:
        checks.append(_check("webview2", "WebView2 runtime", "ok", f"Version {webview2}"))
    elif sys.platform == "win32":
        checks.append(
            _check(
                "webview2",
                "WebView2 runtime",
                "warn",
                "Not found — the studio falls back to your default browser",
            )
        )
    else:
        checks.append(_check("webview2", "WebView2 runtime", "ok", "Not applicable on this OS"))

    git_path = shutil.which("git")
    if git_path:
        detail = git_path if quick else (_first_line([git_path, "--version"]) or git_path)
        checks.append(_check("git", "Git", "ok", detail))
    else:
        checks.append(
            _check("git", "Git", "warn", "Not found — only needed for git-hosted skill pulls")
        )

    long_paths = _long_paths_enabled()
    if long_paths is True:
        checks.append(_check("long_paths", "Windows long paths", "ok", "Enabled"))
    elif long_paths is False:
        checks.append(_check("long_paths", "Windows long paths", "warn", "Disabled — deep model paths may fail"))
    else:
        checks.append(_check("long_paths", "Windows long paths", "ok", "Not applicable or unreadable here"))

    free_disk, total_disk = disk_free_gb(models_dir())
    checks.append(
        _check(
            "disk",
            "Disk at model folder",
            "ok" if free_disk >= 20 else "warn",
            f"{free_disk} GB free of {total_disk} GB",
        )
    )

    try:
        data = data_dir()
        writable = os.access(data, os.W_OK)
    except OSError:
        writable = False
    checks.append(
        _check(
            "data_dir",
            "Studio data folder",
            "ok" if writable else "warn",
            "Writable on this PC" if writable else "Not writable — chats and skills cannot be saved",
        )
    )

    nvidia = shutil.which("nvidia-smi")
    if nvidia and not quick:
        detail = _first_line(
            [nvidia, "--query-gpu=name,memory.total", "--format=csv,noheader"]
        )
        checks.append(
            _check("gpu", "NVIDIA GPU", "ok", detail or "nvidia-smi answered but sent no GPU line")
        )
    elif nvidia:
        checks.append(_check("gpu", "NVIDIA GPU", "ok", nvidia))
    else:
        checks.append(_check("gpu", "GPU", "warn", "No NVIDIA GPU tool found — CPU/chat mode"))

    ready = sum(1 for item in checks if item["state"] == "ok")
    return {"checks": checks, "ready": ready, "total": len(checks)}


def snapshot() -> dict:
    total_ram, free_ram = ram_gb()
    target = models_dir()
    free_disk, total_disk = disk_free_gb(target)
    return {
        "os": f"{platform.system()} {platform.release()}",
        "platform": platform.platform(),
        "arch": platform.machine(),
        "cpu": cpu_name(),
        "cores": os.cpu_count() or 0,
        "python": platform.python_version(),
        "ram_total_gb": total_ram,
        "ram_free_gb": free_ram,
        "disk_free_gb": free_disk,
        "disk_total_gb": total_disk,
        "models_dir": str(target),
    }
