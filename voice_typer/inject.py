"""Types text into whatever window currently has focus, via the Win32 SendInput API.

SendInput is used instead of higher-level libs (pyautogui, etc.) because it
injects at a lower level and is honored by more applications, including many
that ignore simpler WM_CHAR-based simulation.
"""

import ctypes
import time
from ctypes import wintypes

user32 = ctypes.windll.user32

INPUT_KEYBOARD = 1
KEYEVENTF_UNICODE = 0x0004
KEYEVENTF_KEYUP = 0x0002

ULONG_PTR = wintypes.WPARAM  # unsigned, pointer-sized on both 32/64-bit


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [
        ("wVk", wintypes.WORD),
        ("wScan", wintypes.WORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ULONG_PTR),
    ]


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [
        ("dx", wintypes.LONG),
        ("dy", wintypes.LONG),
        ("mouseData", wintypes.DWORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ULONG_PTR),
    ]


class HARDWAREINPUT(ctypes.Structure):
    _fields_ = [
        ("uMsg", wintypes.DWORD),
        ("wParamL", wintypes.WORD),
        ("wParamH", wintypes.WORD),
    ]


class _INPUTunion(ctypes.Union):
    # Windows' real INPUT union sizes to its largest member (MOUSEINPUT). Omitting
    # mi/hi here would make ctypes.sizeof(INPUT) too small, causing SendInput to
    # silently reject every call (returns 0 injected, no exception).
    _fields_ = [("ki", KEYBDINPUT), ("mi", MOUSEINPUT), ("hi", HARDWAREINPUT)]


class INPUT(ctypes.Structure):
    _fields_ = [("type", wintypes.DWORD), ("union", _INPUTunion)]


def _send(ki: KEYBDINPUT):
    inp = INPUT(type=INPUT_KEYBOARD, union=_INPUTunion(ki=ki))
    sent = user32.SendInput(1, ctypes.byref(inp), ctypes.sizeof(INPUT))
    if sent != 1:
        err = ctypes.get_last_error()
        print(f"[inject] SendInput failed (sent={sent}, GetLastError={err})")


def _send_unicode_char(ch: str, keyup: bool):
    flags = KEYEVENTF_UNICODE | (KEYEVENTF_KEYUP if keyup else 0)
    _send(KEYBDINPUT(wVk=0, wScan=ord(ch), dwFlags=flags, time=0, dwExtraInfo=0))


def _send_vk(vk: int, keyup: bool):
    flags = KEYEVENTF_KEYUP if keyup else 0
    _send(KEYBDINPUT(wVk=vk, wScan=0, dwFlags=flags, time=0, dwExtraInfo=0))


def type_text(text: str, delay: float = 0.0):
    """Simulates keystrokes for `text` into the focused window."""
    print(f"[inject] sending {len(text)} chars: {[c for c in text]}")
    for ch in text:
        if ch == "\n":
            # Unicode SendInput can't send newline directly as VK; use Enter key.
            _send_vk(0x0D, keyup=False)
            _send_vk(0x0D, keyup=True)
            continue
        _send_unicode_char(ch, keyup=False)
        _send_unicode_char(ch, keyup=True)
        if delay:
            time.sleep(delay)
