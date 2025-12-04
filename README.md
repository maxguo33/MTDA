# Mandarin-to-English Medicine Order App (Qwen + Vosk)

A small desktop app that records Mandarin speech, transcribes it offline with Vosk, and uses Qwen (via Ollama) to translate and compose a concise English request suitable for ordering medicine on DoorDash.

## Prerequisites

- Windows 10 or later / macOS 10.15+ (tested on Windows 10 and macOS Sequoia)
- Python 3.9+
- Microphone
- Ollama (`https://ollama.com`) installed and running
  - Pull a Qwen model (pick one):
    - `qwen2.5:3b`
    - `qwen2.5:1.5b`
  - Example:
    ```bash
    ollama pull qwen2.5:3b
    ollama serve
    ```
- Vosk Mandarin model (download once):
  - Recommended small model: `vosk-model-small-cn-0.22` from `https://alphacephei.com/vosk/models`
  - Extract it and note the folder path (e.g., `C:\Users\Max\Desktop\MTDA\models\vosk-model-small-cn-0.22`)

## Setup

### macOS Quick Setup

macOS users can use the automated setup script:

```bash
./setup_macos.sh
```

This will automatically:
- Install Python dependencies
- Download the Vosk Mandarin model
- Install Ollama (via Homebrew)
- Pull the Qwen AI model
- Configure everything

Then run the app with:
```bash
./run_macos.sh
```

See [README_MACOS.md](README_MACOS.md) for detailed macOS instructions.

### Windows Setup

1. Create a virtual environment (recommended):
   ```powershell
   py -3.10 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

2. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```

3. Configure environment variables (optional):
   - Create a `.env` file in the project root or set environment variables in your shell:
     - `VOSK_MODEL_PATH` = path to your extracted Mandarin model folder
     - `OLLAMA_HOST` = `http://127.0.0.1:11434` (default)
     - `OLLAMA_MODEL` = `qwen2.5:3b` (or your chosen Qwen model tag)

4. Run the app:
   ```powershell
   py app\main.py
   ```

## Usage

- Click "Record" to record Mandarin audio. Click again to stop.
- Click "Transcribe" to convert the recording to Mandarin text.
- Click "Translate + Compose" to get an English, DoorDash-ready message.
- Use "Copy English" to put the result on your clipboard.

## Notes

- If your audio device is not detected, set `INPUT_DEVICE_INDEX` in `app/stt.py` or use the file-load option in the UI to transcribe a `.wav` file.
- For best accuracy, consider larger Vosk CN models at the cost of performance.
- This app does not place DoorDash orders; it composes a concise, polite English request that you can paste into the app when chatting with support or merchant instructions.

## Troubleshooting

- Microphone issues on Windows: install appropriate audio drivers; try running PowerShell as Administrator the first time.
- If `sounddevice` has issues, you can install `pyaudio` instead and adapt the code, or use the "Load WAV" workflow.
- Ensure Ollama is running and the model is pulled; test with:
  ```powershell
  curl http://127.0.0.1:11434/api/tags
  ```

