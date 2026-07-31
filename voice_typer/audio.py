"""Microphone capture and voice-activity trimming."""

import collections
import queue

import numpy as np
import sounddevice as sd
import webrtcvad


class Recorder:
    """Captures mic audio into memory while `start()`/`stop()` bracket a session.

    Audio is captured at 16kHz mono int16, which is what both webrtcvad and
    faster-whisper expect.
    """

    def __init__(self, sample_rate: int = 16000, vad_aggressiveness: int = 2):
        self.sample_rate = sample_rate
        self.vad = webrtcvad.Vad(vad_aggressiveness)
        self._frame_ms = 30  # webrtcvad requires 10/20/30ms frames
        self._frame_len = int(sample_rate * self._frame_ms / 1000)
        self._q: "queue.Queue[np.ndarray]" = queue.Queue()
        self._stream: sd.InputStream | None = None

    def _callback(self, indata, frames, time_info, status):
        self._q.put(indata.copy())

    def start(self):
        self._q = queue.Queue()
        self._stream = sd.InputStream(
            samplerate=self.sample_rate,
            channels=1,
            dtype="int16",
            blocksize=self._frame_len,
            callback=self._callback,
        )
        self._stream.start()

    def stop(self) -> np.ndarray:
        """Stops capture and returns the recorded audio as float32 in [-1, 1]."""
        if self._stream is not None:
            self._stream.stop()
            self._stream.close()
            self._stream = None

        chunks = []
        while not self._q.empty():
            chunks.append(self._q.get_nowait())

        if not chunks:
            return np.zeros(0, dtype=np.float32)

        pcm = np.concatenate(chunks, axis=0).reshape(-1)
        trimmed = self._trim_silence(pcm)
        return trimmed.astype(np.float32) / 32768.0

    def _trim_silence(self, pcm: np.ndarray) -> np.ndarray:
        """Drops leading/trailing frames the VAD classifies as non-speech."""
        n_frames = len(pcm) // self._frame_len
        if n_frames == 0:
            return pcm

        speech_flags = collections.deque()
        for i in range(n_frames):
            frame = pcm[i * self._frame_len : (i + 1) * self._frame_len]
            is_speech = self.vad.is_speech(frame.tobytes(), self.sample_rate)
            speech_flags.append(is_speech)

        first = next((i for i, v in enumerate(speech_flags) if v), None)
        if first is None:
            return pcm  # no speech detected; let the caller decide what to do

        last = len(speech_flags) - 1 - next(
            i for i, v in enumerate(reversed(speech_flags)) if v
        )
        start = first * self._frame_len
        end = (last + 1) * self._frame_len
        return pcm[start:end]
