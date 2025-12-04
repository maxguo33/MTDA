# Mandarin-to-English Medicine Order App - macOS Setup Guide

A desktop app that records Mandarin speech, transcribes it offline with Vosk, and uses Qwen (via Ollama) to translate and compose a concise English request suitable for ordering medicine on DoorDash.

## ✅ macOS Setup Complete!

This application has been fully configured for macOS and is ready to use!

## What's Been Set Up

- ✅ Python dependencies installed (vosk, sounddevice, numpy, scipy, requests, etc.)
- ✅ Vosk Mandarin speech recognition model downloaded and configured
- ✅ Ollama installed (via Homebrew)
- ✅ Qwen 2.5 3B AI model downloaded (~1.9 GB)
- ✅ Environment configuration created (.env)
- ✅ Python 3.9 compatibility fixes applied

## Quick Start

### Option 1: Use the Run Script (Recommended)

```bash
./run_macos.sh
```

This script will:
- Check that all prerequisites are met
- Start Ollama server if needed
- Launch the application

### Option 2: Manual Start

```bash
# Make sure Ollama server is running
ollama serve &

# Run the application
python3 app/main.py
```

## How to Use the Application

1. **Record Audio**: Click "Record" to start recording Mandarin speech. Click again to stop.
2. **Transcribe**: Click "Transcribe" to convert your recording to Mandarin text.
3. **Translate**: Click "Translate + Compose" to get an English DoorDash-ready message.
4. **Copy**: Use "Copy English" to put the result on your clipboard.

Alternatively, you can use "Load WAV" to transcribe an existing audio file.

## macOS Permissions

On first run, macOS will ask for microphone permissions:
- Go to **System Settings > Privacy & Security > Microphone**
- Grant access to Terminal (or Python)
- Restart the application if needed

## System Requirements

- macOS 10.15 or later
- Python 3.9+ (you're running Python 3.9.6)
- ~2.5 GB disk space for models
- Microphone access
- Internet connection (for initial setup only)

## Configuration

All settings are in the `.env` file:

```
VOSK_MODEL_PATH=/Users/mguo4/school/MTMDA/models/vosk-model-small-cn-0.22
OLLAMA_HOST=http://127.0.0.1:11434
OLLAMA_MODEL=qwen2.5:3b
```

You can change these if needed:
- Use a different Vosk model for better accuracy (download from https://alphacephei.com/vosk/models)
- Use a different Qwen model (e.g., `qwen2.5:7b` for better quality, or `qwen2.5:1.5b` for faster performance)

## Troubleshooting

### Ollama Server Not Running

```bash
# Start Ollama server
ollama serve &

# Or use brew services
brew services start ollama
```

### Microphone Not Working

- Check System Settings > Privacy & Security > Microphone
- Try using "Load WAV" to test with an audio file first
- Check available audio devices:
  ```python
  import sounddevice as sd
  print(sd.query_devices())
  ```

### Model Not Found

```bash
# Re-download the Vosk model
cd models
curl -L -o vosk-model-small-cn-0.22.zip https://alphacephei.com/vosk/models/vosk-model-small-cn-0.22.zip
unzip vosk-model-small-cn-0.22.zip
```

### Ollama Connection Issues

```bash
# Check if Ollama is running
curl http://127.0.0.1:11434/api/tags

# Check if the model is available
ollama list
```

## Running Setup Again

If you need to re-run the setup:

```bash
./setup_macos.sh
```

This will:
- Reinstall dependencies
- Redownload models if missing
- Reconfigure Ollama

## Installed Components

### Python Packages
- `python-dotenv==1.0.1` - Environment configuration
- `sounddevice==0.4.6` - Audio recording
- `numpy==1.26.4` - Numerical processing
- `scipy==1.11.4` - Scientific computing
- `vosk==0.3.44` - Speech recognition
- `requests==2.32.3` - HTTP client for Ollama
- `pydub==0.25.1` - Audio manipulation
- `simpleaudio==1.0.4` - Audio playback

### Models
- **Vosk Chinese Model** (~42 MB) - Offline speech recognition
- **Qwen 2.5 3B** (~1.9 GB) - AI translation model

## Notes

- The app works entirely offline after initial setup (except for Ollama)
- Vosk provides decent accuracy for Mandarin; larger models available for better results
- This app composes requests but doesn't place actual DoorDash orders
- The urllib3 SSL warning is harmless and can be ignored

## Support

For issues specific to:
- **Vosk**: https://github.com/alphacep/vosk-api
- **Ollama**: https://github.com/ollama/ollama
- **Qwen**: https://github.com/QwenLM/Qwen

## License

See LICENSE file for details.

