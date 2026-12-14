"""Machine facts read with the standard library only."""

from __future__ import annotations

import ctypes
import os
import platform
import shutil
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
