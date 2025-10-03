import os
import threading
import tkinter as tk
from tkinter import filedialog, messagebox

from dotenv import load_dotenv

from .stt import Recorder
from .translator import QwenTranslator


class App:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Mandarin → English (Qwen + Vosk)")

        load_dotenv()

        self.recorder = Recorder(
            vosk_model_path=os.getenv("VOSK_MODEL_PATH", "models/vosk-model-small-cn-0.22"),
            input_device_index=None,
        )
        self.translator = QwenTranslator(
            ollama_host=os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434"),
            model=os.getenv("OLLAMA_MODEL", "qwen2.5:3b"),
        )

        self.audio_path: str | None = None

        self._build_ui()

    def _build_ui(self) -> None:
        frame = tk.Frame(self.root)
        frame.pack(padx=12, pady=12)

        self.btn_record = tk.Button(frame, text="Record", width=14, command=self.toggle_record)
        self.btn_record.grid(row=0, column=0, padx=6, pady=6)

        self.btn_load = tk.Button(frame, text="Load WAV", width=14, command=self.load_wav)
        self.btn_load.grid(row=0, column=1, padx=6, pady=6)

        self.btn_transcribe = tk.Button(frame, text="Transcribe", width=14, command=self.transcribe)
        self.btn_transcribe.grid(row=0, column=2, padx=6, pady=6)

        self.btn_translate = tk.Button(frame, text="Translate + Compose", width=18, command=self.translate)
        self.btn_translate.grid(row=0, column=3, padx=6, pady=6)

        lbl_mandarin = tk.Label(frame, text="Mandarin (ASR)")
        lbl_mandarin.grid(row=1, column=0, columnspan=2, sticky="w")
        self.txt_mandarin = tk.Text(frame, width=60, height=8, wrap="word")
        self.txt_mandarin.grid(row=2, column=0, columnspan=2, padx=6, pady=6)

        lbl_english = tk.Label(frame, text="English (Composed for DoorDash)")
        lbl_english.grid(row=1, column=2, columnspan=2, sticky="w")
        self.txt_english = tk.Text(frame, width=60, height=8, wrap="word")
        self.txt_english.grid(row=2, column=2, columnspan=2, padx=6, pady=6)

        self.btn_copy = tk.Button(frame, text="Copy English", width=14, command=self.copy_english)
        self.btn_copy.grid(row=3, column=3, sticky="e", padx=6, pady=6)

    def toggle_record(self) -> None:
        if not self.recorder.is_active:
            self.btn_record.config(text="Stop")
            threading.Thread(target=self._record_thread, daemon=True).start()
        else:
            self.btn_record.config(text="Record")
            self.recorder.stop()

    def _record_thread(self) -> None:
        try:
            self.audio_path = self.recorder.start()
        except Exception as exc:  # noqa: BLE001
            messagebox.showerror("Recording Error", str(exc))
        finally:
            self.btn_record.config(text="Record")

    def load_wav(self) -> None:
        path = filedialog.askopenfilename(filetypes=[("WAV files", "*.wav")])
        if path:
            self.audio_path = path
            messagebox.showinfo("Loaded", f"Loaded: {os.path.basename(path)}")

    def transcribe(self) -> None:
        if not self.audio_path:
            messagebox.showwarning("No Audio", "Record or load a WAV first.")
            return
        try:
            text = self.recorder.transcribe(self.audio_path)
            self.txt_mandarin.delete("1.0", tk.END)
            self.txt_mandarin.insert(tk.END, text)
        except Exception as exc:  # noqa: BLE001
            messagebox.showerror("Transcription Error", str(exc))

    def translate(self) -> None:
        mandarin = self.txt_mandarin.get("1.0", tk.END).strip()
        if not mandarin:
            messagebox.showwarning("No Mandarin Text", "Transcribe first.")
            return
        try:
            english = self.translator.translate_and_compose(mandarin)
            self.txt_english.delete("1.0", tk.END)
            self.txt_english.insert(tk.END, english)
        except Exception as exc:  # noqa: BLE001
            messagebox.showerror("Translation Error", str(exc))

    def copy_english(self) -> None:
        english = self.txt_english.get("1.0", tk.END)
        self.root.clipboard_clear()
        self.root.clipboard_append(english)
        messagebox.showinfo("Copied", "English text copied to clipboard.")


def main() -> None:
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()

