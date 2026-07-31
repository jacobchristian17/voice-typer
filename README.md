# Voice Typer

A fully local, offline speech-to-text auto-typer (Wispr Flow-style): hold a hotkey,
speak, and the transcription is typed into whatever window has focus. No API keys,
no subscriptions, no cloud calls — everything runs on your GPU.

## Requirements

- Windows 11
- Python 3.10+ (tested on 3.13)
- NVIDIA GPU with CUDA support (tested on RTX 4060, 8GB VRAM) — CPU fallback works
  but is much slower
- Current NVIDIA driver (CUDA runtime libs come bundled via pip wheels, no separate
  CUDA toolkit install needed for `faster-whisper`)
- A working microphone

## Setup

```powershell
cd voice-typer
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

The first run of `python -m voice_typer.main` downloads the Whisper model weights
(one-time, from Hugging Face, a few hundred MB to ~1.5GB depending on `model_size`
in `config.yaml`) and caches them locally. After that, no network access is
required — you can disconnect and it keeps working.

## Configuration

Edit `config.yaml`:

- `model_size`: `distil-large-v3` (recommended: fast + accurate) or `medium.en`
  (smaller/faster, still good) or `large-v3` (best accuracy, more VRAM/time)
- `hotkey`: pynput key name, e.g. `ctrl_r`, `f9`, `alt_r`
- `mode`: `push_to_talk` (hold key while speaking) or `toggle` (press once to
  start, again to stop)
- `vad_aggressiveness`: 0-3, higher trims more non-speech from the ends of a
  recording

## Run

```powershell
python -m voice_typer.main
```

A tray icon appears (gray = idle, red = recording, yellow = transcribing). Hold/
press the configured hotkey, speak, release/press again — the transcribed text
types into the currently focused window.

## Notes & caveats

- Text injection uses the Win32 `SendInput` API. Some elevated/admin windows and
  certain games with anti-cheat/input-blocking will not accept simulated input
  unless Voice Typer is also run as Administrator.
- Everything — audio capture, VAD, transcription — runs on-device. No text or
  audio ever leaves your machine.
- To verify offline operation, disconnect from the network after the first model
  download and confirm transcription still works.
