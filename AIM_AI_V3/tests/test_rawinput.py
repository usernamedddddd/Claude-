import struct
from ctypes import addressof, sizeof

from app.ui.rawinput import MSG, RAWINPUTHEADER, RAWMOUSE, WM_INPUT, RawMouse, decode


def raw_buffer(dtype=0, flags=0, dx=0, dy=0) -> bytes:
    hdr = RAWINPUTHEADER(dtype, sizeof(RAWINPUTHEADER) + sizeof(RAWMOUSE), None, 0)
    m = RAWMOUSE(flags, 0, 0, dx, dy, 0)
    return bytes(hdr) + bytes(m)


def test_struct_layout_matches_windows():
    assert sizeof(RAWMOUSE) == 24                     # usFlags + pad + 5 × 4-byte fields
    assert RAWMOUSE.lLastX.offset == 12 and RAWMOUSE.lLastY.offset == 16
    assert sizeof(RAWINPUTHEADER) == 8 + 2 * struct.calcsize("P")


def test_decode_relative_and_rejects_other_input():
    assert decode(raw_buffer(dx=7, dy=-3)) == (7, -3)
    assert decode(raw_buffer(flags=1, dx=500, dy=500)) is None   # absolute (tablet/RDP)
    assert decode(raw_buffer(dtype=1, dx=5)) is None               # keyboard
    assert decode(b"\x00" * 4) is None


def test_dispatch_only_wm_input_to_listener():
    rm = RawMouse()
    got = []
    rm.listener = lambda dx, dy: got.append((dx, dy))
    rm.read = lambda lparam: (lparam, 2)               # stand-in for GetRawInputData
    rm.handle(0x0200, 5)                               # WM_MOUSEMOVE: ignored
    rm.handle(WM_INPUT, 5)
    rm.handle(WM_INPUT, 0)                             # (0, 2) still moves
    assert got == [(5, 2), (0, 2)] and rm.received == 2
    msg = MSG(None, WM_INPUT, 0, 9, 0, 0, 0, 0)
    rm.registered = True
    assert rm.nativeEventFilter(b"windows_generic_MSG", addressof(msg)) == (False, 0)
    assert got[-1] == (9, 2)
    rm.listener = None
    assert rm.nativeEventFilter(b"windows_generic_MSG", addressof(msg)) == (False, 0)
