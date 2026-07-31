"""Global hotkey listener supporting push-to-talk or toggle activation."""

from pynput import keyboard


def _resolve_key(name: str):
    """Resolves a config string like 'ctrl_r' or 'f9' to a pynput Key/KeyCode."""
    special = getattr(keyboard.Key, name, None)
    if special is not None:
        return special
    return keyboard.KeyCode.from_char(name)


class HotkeyListener:
    """Calls on_start()/on_stop() based on the configured hotkey and mode.

    push_to_talk: on_start fires on key-down, on_stop fires on key-up.
    toggle: on_start/on_stop alternate on each key press.
    """

    def __init__(self, hotkey: str, mode: str, on_start, on_stop):
        self.key = _resolve_key(hotkey)
        self.mode = mode
        self.on_start = on_start
        self.on_stop = on_stop
        self._active = False
        self._listener = keyboard.Listener(on_press=self._on_press, on_release=self._on_release)

    def start(self):
        self._listener.start()

    def stop(self):
        self._listener.stop()

    def _on_press(self, key):
        if key != self.key:
            return

        if self.mode == "toggle":
            if not self._active:
                self._active = True
                self.on_start()
            else:
                self._active = False
                self.on_stop()
        else:  # push_to_talk
            if not self._active:
                self._active = True
                self.on_start()

    def _on_release(self, key):
        if key != self.key or self.mode != "push_to_talk":
            return
        if self._active:
            self._active = False
            self.on_stop()
