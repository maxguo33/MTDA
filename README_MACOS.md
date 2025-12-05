# Mandarin-to-English Medicine Order App - macOS Setup Guide

A beautiful desktop app with **live transcription** that records Mandarin speech, transcribes it in real-time with Vosk, and uses Qwen (via Ollama) to translate and compose professional English requests for ordering medicine on DoorDash.

## ✨ Key Features

### 🎤 Live Transcription
- See Mandarin text appear **in real-time** as you speak
- No waiting for processing - instant feedback
- Most efficient workflow

### 🎨 Modern, Colorful UI
- Beautiful card-based layout with shadows
- Colorful, intuitive buttons with hover effects
- Real-time status bar updates
- Professional color scheme (purple, green, red, blue)

### 📜 Translation History
- Left sidebar showing last 20 translations
- Click any item to reload previous orders
- Auto-saves between sessions
- Useful for repeat orders

### 💾 Save & Export Features
- **Save to File**: Export to timestamped text files (`doordash_order_2025-12-04_3-30pm.txt`)
- **Open DoorDash**: One-click browser open + auto-copy text
- **Copy**: Quick clipboard copy
- Ready to paste anywhere

### 🌐 Formal, Professional Translation
- 3-5 sentence detailed requests
- Includes symptoms and medicine details
- Polite greetings and professional closings
- Perfect for DoorDash chat or special instructions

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

### 🚀 Quick Start (Live Transcription - Recommended)

1. Click **🎤 Live Transcribe** (pink button)
2. **Speak in Mandarin** - Watch text appear in real-time!
3. Click **⏹️ Stop Live** when done
4. Click **🌐 Translate to English** (green button)
5. Click **🚪 Open DoorDash** (red button)
   - Browser opens to DoorDash.com
   - Your order text is auto-copied
6. **Paste (Cmd+V)** in DoorDash chat or special instructions!

### 📼 Traditional Workflow

1. Click **🎙️ Record Only** to start recording
2. Speak in Mandarin
3. Click **⏹️ Stop Recording**
4. Click **🔤 Transcribe Recording**
5. Click **🌐 Translate to English**
6. Click **💾 Save to File** or **📋 Copy**

### 📁 Using Audio Files

1. Click **📁 Load WAV File**
2. Select your audio file
3. Click **🔤 Transcribe Recording**
4. Click **🌐 Translate to English**
5. Export or copy as needed

### 📜 Using Translation History

The left sidebar shows your last 20 translations:
- **Click any item** to reload that translation
- Both Mandarin and English text are restored
- Great for repeat orders or reviewing past requests
- Click **🗑️ Clear History** to remove all history

### 💾 Saving Your Orders

Click **💾 Save to File** to export:
- Creates timestamped file: `doordash_order_2025-12-04_3-30pm.txt`
- Includes both Mandarin and English
- Formatted with date and sections
- Keep records of all your orders

### All Available Buttons

**Row 1 - Recording:**
- 🎤 **Live Transcribe** - Real-time speech-to-text
- 🎙️ **Record Only** - Traditional record mode
- 📁 **Load WAV File** - Use existing audio

**Row 2 - Processing:**
- 🔤 **Transcribe Recording** - Convert audio to text
- 🌐 **Translate to English** - AI translation
- 🗑️ **Clear All** - Reset everything

**Row 3 - Export:**
- 💾 **Save to File** - Export to text file
- 🚪 **Open DoorDash** - Open website + auto-copy

**Right Panel:**
- 📋 **Copy** - Copy English text to clipboard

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

- **Live Transcription** is the fastest and most modern way to use the app
- **Translation History** persists in `translation_history.json` - backed up automatically
- **DoorDash Integration**: No official API, but one-click open + copy works perfectly
- **Saved Files**: Easy to keep records of all medicine orders with timestamps
- The app works entirely offline after initial setup (except for Ollama which runs locally)
- Vosk provides good accuracy for Mandarin; larger models available for better results
- All translations are formal and detailed, perfect for professional communication
- The urllib3 SSL warning is harmless and can be ignored

## UI Layout

```
┌──────────┬─────────────────────────────────────────┐
│📜 History│  🎤 Live  🎙️ Record  📁 Load            │
│          │  🔤 Transcribe  🌐 Translate  🗑️ Clear  │
│[20 most  │  💾 Save  🚪 DoorDash                   │
│ recent   │                                          │
│ orders]  │  📝 Mandarin     │  🇺🇸 English         │
│          │  Text Area       │  Text Area    📋Copy │
│Click to  │                  │                       │
│reload!   │                  │                       │
│          │  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━│
│🗑️ Clear  │  Status: Ready to record               │
└──────────┴─────────────────────────────────────────┘
```

## Support

For issues specific to:
- **Vosk**: https://github.com/alphacep/vosk-api
- **Ollama**: https://github.com/ollama/ollama
- **Qwen**: https://github.com/QwenLM/Qwen

## License

See LICENSE file for details.

