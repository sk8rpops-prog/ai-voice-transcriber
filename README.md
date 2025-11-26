# Local AI Voice Transcription System

A complete voice-to-text and text-to-speech system running 100% locally on your machine using AI models.

## 🎯 Project Goals

Build a privacy-focused, offline voice transcription system that:
- Records voice input from microphone
- Transcribes speech to text using AI
- Allows editing of transcripts
- Reads text back using natural-sounding voice synthesis
- Runs entirely on local hardware (no cloud services)

## ✅ Accomplishments

### Day 1 - Initial Setup & Development

**Development Environment:**
- ✅ Installed and configured WSL2 (Windows Subsystem for Linux)
- ✅ Updated Git to latest version (2.52.0)
- ✅ Configured Git identity and GitHub integration
- ✅ Learned basic Git commands and workflow

**AI Components Installed:**
- ✅ **Ollama** - Local LLM runtime with Llama 3.2 3B model
- ✅ **Faster-Whisper** - OpenAI's Whisper for speech recognition
- ✅ **Piper TTS** - High-quality text-to-speech (en_US-lessac-medium voice)

**Application Development:**
- ✅ Built custom GUI application for voice transcription
- ✅ Integrated PowerShell for Windows microphone access
- ✅ Implemented real-time transcription workflow
- ✅ Added text editing and playback features

## 🖥️ System Specifications

**Hardware:**
- CPU: Intel Core i7-12700H (12th Gen, 10 cores, 20 threads)
- RAM: 7.6 GB
- GPU: NVIDIA GeForce RTX 3060 (6GB VRAM)

**VRAM Usage:**
- Llama 3.2 3B: ~2GB
- Whisper Base: ~1GB
- Piper TTS: ~200MB
- **Total: ~3.2GB / 6GB available** ✓

## 📦 Installation & Setup

### Prerequisites

1. **WSL2** with Ubuntu installed
2. **Python 3.12+** (comes with WSL Ubuntu)
3. **Git** installed and configured

### Install AI Components

```bash
# 1. Install Ollama
curl -fsSL https://ollama.com/install.sh | sh

# 2. Start Ollama and download model
ollama serve &
ollama pull llama3.2:3b

# 3. Create Python virtual environment
sudo apt install python3-venv python3-full ffmpeg portaudio19-dev -y
python3 -m venv ~/ai-tools-env
source ~/ai-tools-env/bin/activate

# 4. Install Python packages
pip install faster-whisper piper-tts sounddevice numpy scipy keyboard

# 5. Download Piper voice model
mkdir -p ~/piper-voices
cd ~/piper-voices
wget https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/en_US-lessac-medium.onnx
wget https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/en_US-lessac-medium.onnx.json
```

## 🚀 Usage

### Voice Transcriber GUI Application

```bash
# Activate virtual environment
source ~/ai-tools-env/bin/activate

# Navigate to project directory
cd /mnt/c/Users/sk8rp/talkproject

# Run the application
python3 voice-transcriber-gui.py
```

### Application Controls

- **F5** (or Record button) - Start/stop recording
- **F6** (or Play button) - Play transcript with text-to-speech
- **F7** (or Quit button) - Exit application

### Workflow

1. Press **F5** to start recording
2. A PowerShell window opens showing "Recording..."
3. Speak into your microphone
4. Press **ENTER** in the PowerShell window to stop
5. Your speech is automatically transcribed and appears in the editor
6. Edit the text if needed
7. Press **F6** to hear it read back
8. Press **F5** again to record more (appends to transcript)

### Using Individual Components

**Ollama (LLM):**
```bash
ollama run llama3.2:3b "Your prompt here"
```

**Faster-Whisper (transcribe audio file):**
```python
from faster_whisper import WhisperModel
model = WhisperModel("base")
segments, info = model.transcribe("audio.wav")
for segment in segments:
    print(segment.text)
```

**Piper (text-to-speech):**
```bash
source ~/ai-tools-env/bin/activate
echo "Hello world" | piper --model ~/piper-voices/en_US-lessac-medium.onnx --output_file output.wav
```

## 📁 Project Structure

```
talkproject/
├── README.md                      # This file
├── voice-transcriber-gui.py       # Main GUI application
├── record-audio.ps1               # PowerShell recording script
├── test-whisper.py               # Whisper testing script
├── test-audio-devices.py         # Audio device detection
└── git-practice/                 # Git learning exercises
    ├── hello.txt
    └── goodbye.txt
```

## 🔧 Technical Details

### Why WSL + PowerShell Hybrid?

WSL doesn't have native access to Windows audio input devices. Our solution:
- PowerShell handles microphone recording (Windows has mic access)
- Audio files saved to shared location (`/mnt/c/...`)
- WSL Python processes transcription and TTS
- Best of both worlds: Windows hardware access + Linux AI tools

### Model Selection

- **Whisper Base**: Good balance of speed and accuracy for real-time use
- **Llama 3.2 3B**: Efficient LLM that fits in VRAM alongside other models
- **Piper Lessac Medium**: Natural-sounding voice, 22.05kHz quality

## 🐛 Troubleshooting

**PowerShell window doesn't appear:**
- Check if PowerShell execution policy allows scripts
- Try running manually: `powershell.exe -ExecutionPolicy Bypass -File record-audio.ps1`

**No audio recorded / No transcript appears:**
- Verify microphone is set as default input device in Windows
- Check terminal for DEBUG messages
- Ensure you're speaking loudly and clearly

**Media Player can't find file:**
- Usually resolves after first playback
- Check that temp files are being created in project directory

**Out of VRAM errors:**
- Close other GPU-intensive applications
- Use smaller Whisper model: `WhisperModel("tiny")` or `"small"`

## 🎓 What We Learned

### Git & Version Control
- Installing and updating Git
- Configuring Git identity
- Basic Git workflow (init, add, commit, status, log)
- Branching and merging
- Understanding Git vs GitHub

### Linux/WSL
- WSL architecture and file system (`/mnt/c/`)
- Package management with `apt`
- Python virtual environments
- Running Windows commands from WSL

### AI/ML
- Local LLM deployment with Ollama
- Speech recognition with Whisper
- Text-to-speech synthesis
- VRAM management for multiple models

### Python Development
- Tkinter GUI development
- Multi-threading for responsive UIs
- Subprocess management (Python ↔ PowerShell)
- Audio processing with sounddevice

## 🚀 Future Improvements

- [ ] Add speaker diarization (detect different speakers)
- [ ] Support multiple languages
- [ ] Implement voice commands (e.g., "save transcript")
- [ ] Add export options (PDF, DOCX, plain text)
- [ ] Integrate with Ollama for AI-powered editing suggestions
- [ ] Add keyboard shortcuts for common edits
- [ ] Implement auto-save functionality
- [ ] Add confidence scores for transcriptions
- [ ] Support for different Piper voices (male/female options)
- [ ] Create standalone executable for easier distribution

## 📝 License

This project is for personal use and learning purposes.

## 🙏 Acknowledgments

- **Ollama** - https://ollama.com
- **OpenAI Whisper** - https://github.com/openai/whisper
- **Faster-Whisper** - https://github.com/SYSTRAN/faster-whisper
- **Piper TTS** - https://github.com/rhasspy/piper
- **Claude Code** - For guided development assistance

---

**Created:** November 26, 2025
**Author:** Sk8rPops
**Last Updated:** November 26, 2025

## 🔄 Picking Up Where We Left Off

When you return to this project:

1. **Start Ollama service:**
   ```bash
   ollama serve &
   ```

2. **Activate Python environment:**
   ```bash
   source ~/ai-tools-env/bin/activate
   ```

3. **Navigate to project:**
   ```bash
   cd /mnt/c/Users/sk8rp/talkproject
   ```

4. **Run the application:**
   ```bash
   python3 voice-transcriber-gui.py
   ```

All your models and configurations are saved, so everything should work immediately!
