"""Tanzir AI Studio — a local model console for Windows.

Publisher: Tanzir Ahmed.
The app is a thin local web server plus a native WebView2 window. It never
phones home; the only outbound requests are to the model host you explicitly
ask it to inspect or download from, and to the localhost ports it probes.
"""

APP_NAME = "Tanzir AI Studio"
APP_VERSION = "1.8.0"
PUBLISHER = "Tanzir Ahmed"
LICENSE = "MIT"
__all__ = ["APP_NAME", "APP_VERSION", "PUBLISHER", "LICENSE"]
