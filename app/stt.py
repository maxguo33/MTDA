import os
import queue
import tempfile
import threading
import wave
from dataclasses import dataclass
from typing import Optional

import numpy as np
import sounddevice as sd
from vosk import KaldiRecognizer, Model, SetLogLevel


SetLogLevel(-1)


@dataclass
class Recorder:
    vosk_model_path: str
    input_device_index: Optional[int] = None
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
        self._stream: Optional[sd.InputStream] = None
        self._writer_thread: Optional[threading.Thread] = None
        self._queue: queue.Queue[np.ndarray] = queue.Queue()
        self._wav_path: Optional[str] = None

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

    def stop(self) -> Optional[str]:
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
    
    def start_live_transcribe(self, callback):
        """Start live transcription with callback for real-time text updates"""
        self._stop_event.clear()
        self._live_recognizer = KaldiRecognizer(self._model, self.sample_rate)
        self._live_recognizer.SetWords(True)
        
        def audio_callback(indata, frames, time, status):
            if status:
                print(status)
            # Process audio in real-time
            if self._live_recognizer.AcceptWaveform(indata.tobytes()):
                # Final result for this segment
                import json
                result = json.loads(self._live_recognizer.Result())
                text = result.get("text", "")
                if text:
                    callback(text, final=True)
            else:
                # Partial result while speaking
                import json
                result = json.loads(self._live_recognizer.PartialResult())
                text = result.get("partial", "")
                if text:
                    callback(text, final=False)
        
        self._stream = sd.InputStream(
            device=self.input_device_index,
            channels=self.channels,
            samplerate=self.sample_rate,
            dtype=self.dtype,
            callback=audio_callback,
        )
        self._stream.start()
    
    def stop_live_transcribe(self) -> str:
        """Stop live transcription and return final result"""
        if self._stream is None:
            return ""
        
        import json
        final_result = json.loads(self._live_recognizer.FinalResult())
        final_text = final_result.get("text", "")
        
        self._stream.stop()
        self._stream.close()
        self._stream = None
        
        return final_text

