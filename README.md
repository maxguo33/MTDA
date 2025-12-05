# Mandarin-to-English Medicine Order App (Qwen + Vosk)

A beautiful desktop app with **live transcription** that records Mandarin speech, transcribes it in real-time with Vosk, and uses Qwen (via Ollama) to translate and compose professional English requests for ordering medicine on DoorDash.

## ✨ Features

### 🎤 Live Transcription
- **Real-time speech-to-text** - See Mandarin text appear as you speak
- Instant feedback while recording
- No waiting for transcription to complete

### 🎨 Modern UI
- Beautiful, colorful interface with card-based layout
- Hover effects and smooth interactions
- Status bar with real-time updates
- Professional color scheme

### 📜 Translation History
- Automatic history of last 20 translations
- Click any previous order to reload it
- Persists between app sessions
- Easy history management

### 💾 Save & Export
- **Save to File** - Export translations to timestamped text files
- **Open DoorDash** - One-click open website with text auto-copied
- Ready to paste in special instructions or chat

### 🌐 Smart Translation
- Formal, professional English output
- Includes symptoms and medicine details
- Polite greetings and closings
- 3-5 sentence detailed requests

### 🔄 Multiple Workflows
1. **Live Mode**: Speak → See text instantly → Translate → Export
2. **Record Mode**: Record → Transcribe → Translate → Export
3. **File Mode**: Load WAV → Transcribe → Translate → Export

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

### Quick Start Workflow

**Fastest Way (Live Transcription):**
1. Click **🎤 Live Transcribe**
2. Speak in Mandarin - text appears in real-time!
3. Click **⏹️ Stop Live**
4. Click **🌐 Translate to English**
5. Click **🚪 Open DoorDash** (auto-opens browser + copies text)
6. Paste in DoorDash chat or special instructions!

**Traditional Way (Record First):**
1. Click **🎙️ Record Only**
2. Speak in Mandarin
3. Click **⏹️ Stop Recording**
4. Click **🔤 Transcribe Recording**
5. Click **🌐 Translate to English**
6. Click **📋 Copy** or **💾 Save to File**

### All Features

#### Recording Options
- **🎤 Live Transcribe** - Real-time speech-to-text (recommended)
- **🎙️ Record Only** - Traditional record then transcribe
- **📁 Load WAV File** - Use existing audio files

#### Processing
- **🔤 Transcribe Recording** - Convert saved audio to Mandarin text
- **🌐 Translate to English** - AI-powered formal translation
- **🗑️ Clear All** - Reset both text areas

#### Export & Save
- **💾 Save to File** - Export to timestamped `.txt` file
- **🚪 Open DoorDash** - Opens website + auto-copies text
- **📋 Copy** - Copy English translation to clipboard

#### History
- **📜 History Panel** - View and reload past translations
- Click any history item to restore that translation
- Automatic saving of all translations
- Clear history when needed

## Notes

- **Live Transcription**: Real-time text appears as you speak - no waiting!
- **Translation History**: All translations automatically saved and reloadable
- **DoorDash Integration**: One-click open + copy for seamless ordering
- **Save Feature**: Export orders to timestamped text files for records
- If your audio device is not detected, use the "Load WAV" option to transcribe files
- For best accuracy, consider larger Vosk CN models at the cost of performance
- This app composes professional, detailed requests perfect for DoorDash chat or instructions
- All processing is offline except for Ollama (runs locally)

## Screenshots

The app features:
- **Left Sidebar**: Translation history with last 20 orders
- **Main Area**: Colorful buttons and text areas
- **Status Bar**: Real-time updates on what's happening
- **Modern Design**: Card-based layout with hover effects

## Troubleshooting

- Microphone issues on Windows: install appropriate audio drivers; try running PowerShell as Administrator the first time.
- If `sounddevice` has issues, you can install `pyaudio` instead and adapt the code, or use the "Load WAV" workflow.
- Ensure Ollama is running and the model is pulled; test with:
  ```powershell
  curl http://127.0.0.1:11434/api/tags
  ```

