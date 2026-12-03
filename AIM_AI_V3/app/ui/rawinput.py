"""Raw mouse input on Windows for the 3D arenas.

Registers AIM.AI's own window for the Windows Raw Input API (usage page 1, usage 2 =
mouse) and reads relative mouse counts from WM_INPUT messages sent to that window.
Counts are the mouse's own units, so Windows pointer speed and "Enhance pointer
precision" no longer affect the result. Only input delivered to AIM.AI's window is read
(no RIDEV_INPUTSINK, so nothing is received while another app is in the foreground).
Nothing is sent to, or read from, any other program. On other systems this module is
inert and the arena falls back to cursor re-centring.
"""
from __future__ import annotations

import ctypes
import logging
import sys
from ctypes import POINTER, Structure, byref, c_int32, c_size_t, c_ssize_t, c_uint, c_uint32, c_ushort, c_void_p, sizeof

from PySide6.QtCore import QAbstractNativeEventFilter

log = logging.getLogger(__name__)

WM_INPUT = 0x00FF
RID_INPUT = 0x10000003
RIM_TYPEMOUSE = 0
MOUSE_MOVE_ABSOLUTE = 0x01
RIDEV_REMOVE = 0x00000001


class RAWINPUTHEADER(Structure):
    _fields_ = [("dwType", c_uint32), ("dwSize", c_uint32), ("hDevice", c_void_p), ("wParam", c_size_t)]


class RAWMOUSE(Structure):
    # usFlags, then a 4-byte union (ulButtons / button flags+data): ctypes inserts the padding
    _fields_ = [("usFlags", c_ushort), ("ulButtons", c_uint32), ("ulRawButtons", c_uint32),
                ("lLastX", c_int32), ("lLastY", c_int32), ("ulExtraInformation", c_uint32)]


class RAWINPUTDEVICE(Structure):
    _fields_ = [("usUsagePage", c_ushort), ("usUsage", c_ushort), ("dwFlags", c_uint32),
                ("hwndTarget", c_void_p)]


class MSG(Structure):
    _fields_ = [("hwnd", c_void_p), ("message", c_uint32), ("wParam", c_size_t), ("lParam", c_ssize_t),
                ("time", c_uint32), ("pt_x", c_int32), ("pt_y", c_int32), ("lPrivate", c_uint32)]


def decode(buf: bytes) -> tuple[int, int] | None:
    """Relative (dx, dy) counts from a RAWINPUT buffer, or None for non-mouse/absolute input."""
    hdr_size = sizeof(RAWINPUTHEADER)
    if len(buf) < hdr_size + sizeof(RAWMOUSE):
        return None
    hdr = RAWINPUTHEADER.from_buffer_copy(buf)
    if hdr.dwType != RIM_TYPEMOUSE:
        return None
    m = RAWMOUSE.from_buffer_copy(buf, hdr_size)
    if m.usFlags & MOUSE_MOVE_ABSOLUTE:  # tablets / remote desktop: not relative counts
        return None
    return m.lLastX, m.lLastY


class RawMouse(QAbstractNativeEventFilter):
    """Application-wide native filter; the active arena sets `listener(dx, dy)`."""

    def __init__(self):
        super().__init__()
        self.listener = None
        self.registered = False
        self.received = 0
        self.available = sys.platform == "win32"
        self._user32 = None
        if self.available:
            try:
                self._user32 = ctypes.windll.user32
                self._user32.GetRawInputData.argtypes = [c_void_p, c_uint, c_void_p, POINTER(c_uint), c_uint]
                self._user32.GetRawInputData.restype = c_uint
            except (AttributeError, OSError):
                self.available = False

    def register(self, hwnd: int) -> bool:
        if not self.available:
            return False
        dev = RAWINPUTDEVICE(1, 2, 0, c_void_p(hwnd))
        self.registered = bool(self._user32.RegisterRawInputDevices(byref(dev), 1, sizeof(dev)))
        if not self.registered:
            log.warning("raw input registration failed; using cursor re-centring")
        return self.registered

    def unregister(self) -> None:
        if self.available and self.registered:
            dev = RAWINPUTDEVICE(1, 2, RIDEV_REMOVE, None)
            self._user32.RegisterRawInputDevices(byref(dev), 1, sizeof(dev))
        self.registered = False
        self.listener = None

    def read(self, lparam: int) -> tuple[int, int] | None:
        size = c_uint(0)
        hdr = sizeof(RAWINPUTHEADER)
        if self._user32.GetRawInputData(c_void_p(lparam), RID_INPUT, None, byref(size), hdr) != 0 or not size.value:
            return None
        buf = ctypes.create_string_buffer(size.value)
        if self._user32.GetRawInputData(c_void_p(lparam), RID_INPUT, buf, byref(size), hdr) != size.value:
            return None
        return decode(buf.raw)

    def handle(self, message: int, lparam: int) -> None:
        """Dispatch one WM_INPUT message (split out so it can be tested without Windows)."""
        if message != WM_INPUT or not self.listener:
            return
        d = self.read(lparam)
        if d and (d[0] or d[1]):
            self.received += 1
            self.listener(*d)

    def nativeEventFilter(self, event_type, message):
        if self.registered and self.listener and bytes(event_type) == b"windows_generic_MSG":
            msg = MSG.from_address(int(message))
            self.handle(msg.message, msg.lParam)
        return False, 0  # always let Windows/Qt finish processing the message


_instance: RawMouse | None = None


def raw_mouse() -> RawMouse:
    """The shared filter, installed on the application the first time it is needed."""
    global _instance
    if _instance is None:
        from PySide6.QtCore import QCoreApplication
        _instance = RawMouse()
        app = QCoreApplication.instance()
        if app is not None and _instance.available:
            app.installNativeEventFilter(_instance)
    return _instance
