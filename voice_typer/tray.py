"""System tray icon showing idle/recording/transcribing status, with a quit menu."""

import threading

from PIL import Image, ImageDraw
import pystray

_COLORS = {
    "idle": (120, 120, 120),
    "recording": (220, 50, 50),
    "transcribing": (240, 180, 40),
}


def _make_icon(color) -> Image.Image:
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.ellipse((8, 8, 56, 56), fill=color)
    return img


class TrayApp:
    def __init__(self, on_quit):
        self._on_quit = on_quit
        self.icon = pystray.Icon(
            "voice_typer",
            _make_icon(_COLORS["idle"]),
            "Voice Typer (idle)",
            menu=pystray.Menu(pystray.MenuItem("Quit", self._quit)),
        )

    def _quit(self, icon, item):
        icon.stop()
        self._on_quit()

    def set_status(self, status: str):
        self.icon.icon = _make_icon(_COLORS[status])
        self.icon.title = f"Voice Typer ({status})"

    def run_in_background(self):
        thread = threading.Thread(target=self.icon.run, daemon=True)
        thread.start()
        return thread
