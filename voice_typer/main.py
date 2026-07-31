"""Entry point: wires hotkey -> recorder -> transcriber -> text injection."""

import os
import sys
import time
from pathlib import Path

# Pip-installed NVIDIA CUDA packages ship their DLLs inside site-packages, but
# Windows won't find cublas64_12.dll / cudnn64_9.dll on the default search path
# unless we register those directories first. Must happen before ctranslate2
# (imported via voice_typer.transcribe) loads.
if sys.platform == "win32":
    import nvidia.cublas as _cublas
    import nvidia.cudnn as _cudnn

    for _pkg in (_cublas, _cudnn):
        _pkg_dir = Path(next(iter(_pkg.__path__)))
        _bin_dir = _pkg_dir / "bin"
        if _bin_dir.is_dir():
            os.add_dll_directory(str(_bin_dir))

import yaml

from voice_typer.audio import Recorder
from voice_typer.hotkey import HotkeyListener
from voice_typer.inject import type_text
from voice_typer.transcribe import Transcriber
from voice_typer.tray import TrayApp

CONFIG_PATH = Path(__file__).resolve().parent.parent / "config.yaml"


def load_config() -> dict:
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def main():
    cfg = load_config()

    print("Loading Whisper model (first run downloads weights)...")
    transcriber = Transcriber(
        model_size=cfg["model_size"],
        device=cfg["device"],
        compute_type=cfg["compute_type"],
    )
    recorder = Recorder(
        sample_rate=cfg["sample_rate"],
        vad_aggressiveness=cfg["vad_aggressiveness"],
    )

    tray = TrayApp(on_quit=lambda: sys.exit(0))

    record_start = 0.0

    def on_start():
        nonlocal record_start
        tray.set_status("recording")
        record_start = time.monotonic()
        recorder.start()

    def on_stop():
        tray.set_status("transcribing")
        duration = time.monotonic() - record_start
        print(f"[record] duration: {duration:.2f}s")
        audio = recorder.stop()
        text = transcriber.transcribe(audio)
        print(f"[transcript] {text!r}")
        if text:
            type_text(text, delay=cfg.get("type_delay", 0.0))
        tray.set_status("idle")

    listener = HotkeyListener(
        hotkey=cfg["hotkey"], mode=cfg["mode"], on_start=on_start, on_stop=on_stop
    )
    listener.start()

    print(f"Voice Typer ready. Hotkey: {cfg['hotkey']} ({cfg['mode']}). Tray icon running.")
    tray.run_in_background()

    try:
        while True:
            time.sleep(1)
    except (KeyboardInterrupt, SystemExit):
        listener.stop()


if __name__ == "__main__":
    main()
