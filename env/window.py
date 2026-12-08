import ctypes
import time
from ctypes import wintypes

GAME_TITLE = "Binding of Isaac"  # part of the window title
SW_RESTORE = 9  # Windows code: show the window again if it is minimized
VK_MENU = 0x12  # Windows code of the Alt key
KEYEVENTF_KEYUP = 0x0002  # flag: the key goes up


def _user32():
    """Load the Windows library that handles windows.

    We load it here and not at the top, so Linux (and the CI) can import this file.
    """
    user32 = ctypes.windll.user32
    user32.GetWindowTextLengthW.argtypes = [wintypes.HWND]
    user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
    user32.IsWindowVisible.argtypes = [wintypes.HWND]
    user32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
    user32.SetForegroundWindow.argtypes = [wintypes.HWND]
    user32.GetForegroundWindow.restype = wintypes.HWND
    return user32


def find_game_window() -> int | None:
    """Return the handle of the Isaac window, or None if the game is not open."""
    user32 = _user32()
    found = []

    # EnumWindows calls this function once for every window on the screen.
    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def check(hwnd, _):
        length = user32.GetWindowTextLengthW(hwnd)
        if length and user32.IsWindowVisible(hwnd):
            title = ctypes.create_unicode_buffer(length + 1)
            user32.GetWindowTextW(hwnd, title, length + 1)
            if GAME_TITLE in title.value:
                found.append(hwnd)
        return True  # True = go on with the next window

    user32.EnumWindows(check, 0)
    return found[0] if found else None


def is_game_in_front() -> bool:
    """True if the Isaac window has the focus, so it reads the pad."""
    hwnd = find_game_window()
    return hwnd is not None and _user32().GetForegroundWindow() == hwnd


def focus_game() -> bool:
    """Bring the Isaac window to the front. Return True if it worked."""
    hwnd = find_game_window()
    if hwnd is None:
        raise RuntimeError("Isaac window not found, is the game open?")
    user32 = _user32()
    user32.ShowWindow(hwnd, SW_RESTORE)

    # Windows lets a program change the front window only right after a key press.
    # So we press and release Alt, like the first half of Alt+Tab.
    user32.keybd_event(VK_MENU, 0, 0, 0)
    user32.SetForegroundWindow(hwnd)
    user32.keybd_event(VK_MENU, 0, KEYEVENTF_KEYUP, 0)

    # The switch is not instant: check a few times, for one second at most.
    for _ in range(10):
        if is_game_in_front():
            return True
        time.sleep(0.1)
    return False
