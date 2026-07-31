"""Local speech-to-text via faster-whisper (fully offline after model download)."""

import numpy as np
from faster_whisper import WhisperModel


class Transcriber:
    def __init__(
        self,
        model_size: str = "distil-large-v3",
        device: str = "cuda",
        compute_type: str = "int8_float16",
    ):
        self.model = WhisperModel(model_size, device=device, compute_type=compute_type)

    def transcribe(self, audio: np.ndarray) -> str:
        """audio: float32 mono PCM at 16kHz, range [-1, 1]."""
        if audio.size == 0:
            return ""

        segments, _info = self.model.transcribe(
            audio,
            language="en",
            vad_filter=False,  # VAD trimming already done in audio.py
            beam_size=5,
        )
        return "".join(seg.text for seg in segments).strip()
