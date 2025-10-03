import os
import queue
import tempfile
import threading
import wave
from dataclasses import dataclass

import numpy as np
import sounddevice as sd
from vosk import KaldiRecognizer, Model, SetLogLevel


SetLogLevel(-1)


@dataclass
class Recorder:
    vosk_model_path: str
    input_device_index: int | None = None
    channels: int = 1
    sample_rate: int = 16000
    dtype = "int16"

    def __post_init__(self) -> None:
        if not os.path.isdir(self.vosk_model_path):
            raise FileNotFoundError(
                f"Vosk model not found at: {self.vosk_model_path}. Set VOSK_MODEL_PATH or see README."
            )
        self._model = Model(self.vosk_model_path)
        self._stop_event = threading.Event()
        self._stream: sd.InputStream | None = None
        self._writer_thread: threading.Thread | None = None
        self._queue: queue.Queue[np.ndarray] = queue.Queue()
        self._wav_path: str | None = None

    @property
    def is_active(self) -> bool:
        return self._stream is not None and self._stream.active

    def _callback(self, indata, frames, time, status):  # noqa: ANN001
        if status:
            print(status)
        self._queue.put(indata.copy())

    def start(self) -> str:
        self._stop_event.clear()
        self._queue = queue.Queue()

        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
        self._wav_path = tmp.name
        tmp.close()

        self._stream = sd.InputStream(
            device=self.input_device_index,
            channels=self.channels,
            samplerate=self.sample_rate,
            dtype=self.dtype,
            callback=self._callback,
        )
        self._stream.start()

        def writer() -> None:
            assert self._wav_path is not None
            with wave.open(self._wav_path, "wb") as wf:
                wf.setnchannels(self.channels)
                wf.setsampwidth(2)
                wf.setframerate(self.sample_rate)
                while not self._stop_event.is_set() or not self._queue.empty():
                    try:
                        data = self._queue.get(timeout=0.1)
                        wf.writeframes(data.tobytes())
                    except queue.Empty:
                        continue

        self._writer_thread = threading.Thread(target=writer, daemon=True)
        self._writer_thread.start()
        return self._wav_path

    def stop(self) -> str | None:
        if self._stream is None:
            return self._wav_path
        self._stop_event.set()
        self._stream.stop()
        self._stream.close()
        self._stream = None
        if self._writer_thread is not None:
            self._writer_thread.join()
        return self._wav_path

    def transcribe(self, wav_path: str) -> str:
        recognizer = KaldiRecognizer(self._model, self.sample_rate)
        recognizer.SetWords(True)

        with wave.open(wav_path, "rb") as wf:
            if wf.getnchannels() != self.channels or wf.getframerate() != self.sample_rate:
                raise ValueError("Expect mono 16kHz WAV. Use an external tool to convert if needed.")
            while True:
                data = wf.readframes(4000)
                if len(data) == 0:
                    break
                recognizer.AcceptWaveform(data)
            final = recognizer.FinalResult()
            import json

            return json.loads(final).get("text", "").strip()

