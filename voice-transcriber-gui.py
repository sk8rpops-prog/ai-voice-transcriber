#!/usr/bin/env python3
"""
Voice Transcriber GUI - WSL + PowerShell Hybrid
F5 - Toggle Record/Stop
F6 - Play transcript with Piper
F7 - Quit
"""

import tkinter as tk
from tkinter import scrolledtext, messagebox
import tempfile
import subprocess
import threading
import os
import time
from faster_whisper import WhisperModel

class VoiceTranscriberGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("🎙️ Voice Transcriber (WSL + PowerShell)")
        self.root.geometry("800x600")

        # Settings
        self.recording = False
        self.recording_process = None
        self.temp_audio_path = None
        self.piper_model = os.path.expanduser("~/piper-voices/en_US-lessac-medium.onnx")
        self.ps1_script = "/mnt/c/Users/sk8rp/talkproject/record-audio.ps1"

        # Load Whisper model in background
        self.model = None
        self.status_label = tk.Label(root, text="Loading Whisper model...", fg="blue", font=("Arial", 12))
        self.status_label.pack(pady=10)

        threading.Thread(target=self.load_model, daemon=True).start()

        # Create GUI
        self.create_widgets()

        # Keyboard shortcuts
        self.root.bind('<F5>', lambda e: self.toggle_recording())
        self.root.bind('<F6>', lambda e: self.play_transcript())
        self.root.bind('<F7>', lambda e: self.quit_app())

    def load_model(self):
        """Load Whisper model"""
        self.model = WhisperModel("base", device="cpu", compute_type="int8")
        self.status_label.config(text="✓ Ready! Press F5 to start recording", fg="green")

    def create_widgets(self):
        """Create GUI elements"""
        # Buttons
        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=10)

        self.record_btn = tk.Button(
            button_frame,
            text="🔴 Record (F5)",
            command=self.toggle_recording,
            width=15,
            height=2,
            bg="#ff4444",
            fg="white",
            font=("Arial", 12, "bold")
        )
        self.record_btn.pack(side=tk.LEFT, padx=5)

        self.play_btn = tk.Button(
            button_frame,
            text="🔊 Play (F6)",
            command=self.play_transcript,
            width=15,
            height=2,
            bg="#4444ff",
            fg="white",
            font=("Arial", 12, "bold")
        )
        self.play_btn.pack(side=tk.LEFT, padx=5)

        self.quit_btn = tk.Button(
            button_frame,
            text="❌ Quit (F7)",
            command=self.quit_app,
            width=15,
            height=2,
            bg="#666666",
            fg="white",
            font=("Arial", 12, "bold")
        )
        self.quit_btn.pack(side=tk.LEFT, padx=5)

        # Instructions
        instructions = tk.Label(
            self.root,
            text="A PowerShell window will open for recording. Press ENTER in that window to stop recording.",
            font=("Arial", 10),
            fg="#666666"
        )
        instructions.pack(pady=5)

        # Text editor
        self.text_editor = scrolledtext.ScrolledText(
            self.root,
            wrap=tk.WORD,
            width=90,
            height=25,
            font=("Arial", 11)
        )
        self.text_editor.pack(padx=20, pady=10, fill=tk.BOTH, expand=True)
        self.text_editor.insert(1.0, "Your transcript will appear here...\n\nClick Record, speak into your mic, then press ENTER in the PowerShell window when done!")

    def toggle_recording(self):
        """Start or stop recording"""
        if not self.model:
            messagebox.showwarning("Not Ready", "Whisper model is still loading...")
            return

        if self.recording:
            self.stop_recording()
        else:
            self.start_recording()

    def start_recording(self):
        """Start PowerShell recording"""
        self.recording = True

        # Create temp file
        self.temp_audio_path = f"/mnt/c/Users/sk8rp/talkproject/temp_recording_{int(time.time())}.wav"

        self.record_btn.config(text="⏹️ Stop (F5)", bg="#00aa00")
        self.status_label.config(text="🔴 RECORDING... Press ENTER in PowerShell window to stop", fg="red")

        # Start recording thread
        threading.Thread(target=self.record_audio, daemon=True).start()

    def record_audio(self):
        """Record using PowerShell"""
        try:
            # Convert paths to Windows
            windows_audio_path = subprocess.check_output(["wslpath", "-w", self.temp_audio_path]).decode().strip()
            ps1_windows_path = subprocess.check_output(["wslpath", "-w", self.ps1_script]).decode().strip()

            # Start PowerShell recording in visible window using cmd.exe start
            self.recording_process = subprocess.Popen(
                ["cmd.exe", "/c", "start", "cmd.exe", "/c", "powershell.exe", "-ExecutionPolicy", "Bypass", "-File", ps1_windows_path, "-OutputPath", windows_audio_path]
            )

            print(f"Recording started, waiting for file: {self.temp_audio_path}")

            # Poll for file to be created (PowerShell window will stay open until user presses Enter)
            file_size = 0
            last_check_size = -1
            while self.recording:
                time.sleep(1)
                if os.path.exists(self.temp_audio_path):
                    # File exists, check if it's still growing
                    file_size = os.path.getsize(self.temp_audio_path)
                    if file_size > 0 and file_size == last_check_size:
                        # File size hasn't changed, recording is done
                        print(f"Recording complete! File size: {file_size}")
                        self.root.after(0, self.on_recording_complete)
                        break
                    last_check_size = file_size
                    print(f"File size: {file_size} bytes")

        except Exception as e:
            error_msg = str(e)
            self.root.after(0, lambda: self.status_label.config(text=f"❌ Error: {error_msg}", fg="red"))
            self.recording = False
            print(f"Recording error: {error_msg}")

    def stop_recording(self):
        """Stop recording"""
        if not self.recording:
            return

        self.status_label.config(text="⏹️ Stopping... (Press ENTER in PowerShell window)", fg="orange")

        # Note: User needs to press ENTER in PowerShell window
        # We'll wait for the process to finish in the record_audio thread

    def on_recording_complete(self):
        """Called when recording finishes"""
        self.recording = False
        self.record_btn.config(text="🔴 Record (F5)", bg="#ff4444")
        self.status_label.config(text="⏹️ Processing...", fg="orange")

        # Transcribe
        threading.Thread(target=self.transcribe_audio, daemon=True).start()

    def transcribe_audio(self):
        """Transcribe the recorded audio"""
        try:
            # Check if file exists
            if not os.path.exists(self.temp_audio_path):
                self.root.after(0, lambda: self.status_label.config(text="⚠️ No audio file found", fg="orange"))
                return

            # Wait a moment for file to be fully written
            time.sleep(0.5)

            # Transcribe
            self.root.after(0, lambda: self.status_label.config(text="🎯 Transcribing...", fg="blue"))
            segments, _ = self.model.transcribe(self.temp_audio_path)
            text = " ".join([segment.text.strip() for segment in segments])

            print(f"DEBUG: Transcribed: '{text}'")

            if not text or len(text.strip()) == 0:
                self.root.after(0, lambda: self.status_label.config(text="⚠️ No speech detected", fg="orange"))
                return

            # Update UI
            def update_ui():
                current_text = self.text_editor.get(1.0, tk.END).strip()
                if current_text and "Your transcript will appear here" not in current_text:
                    self.text_editor.insert(tk.END, "\n\n" + text)
                else:
                    self.text_editor.delete(1.0, tk.END)
                    self.text_editor.insert(1.0, text)
                self.status_label.config(text=f"✓ Added: '{text[:50]}...'", fg="green")

            self.root.after(0, update_ui)

        except Exception as e:
            self.root.after(0, lambda: self.status_label.config(text=f"❌ Error: {str(e)}", fg="red"))
            print(f"Transcription error: {e}")

        finally:
            # Cleanup temp file
            try:
                if self.temp_audio_path and os.path.exists(self.temp_audio_path):
                    os.unlink(self.temp_audio_path)
            except:
                pass

    def play_transcript(self):
        """Play transcript using Piper"""
        text = self.text_editor.get(1.0, tk.END).strip()

        if not text or "Your transcript will appear here" in text:
            messagebox.showwarning("No Text", "There's no text to play!")
            return

        self.status_label.config(text="🔊 Generating speech...", fg="blue")
        threading.Thread(target=self.generate_speech, args=(text,), daemon=True).start()

    def generate_speech(self, text):
        """Generate and play speech"""
        # Save to accessible location instead of /tmp
        temp_path = f"/mnt/c/Users/sk8rp/talkproject/temp_playback_{int(time.time())}.wav"

        try:
            # Generate speech
            process = subprocess.Popen(
                ["piper", "--model", self.piper_model, "--output_file", temp_path],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            stdout, stderr = process.communicate(input=text.encode())

            if process.returncode != 0:
                print(f"Piper error: {stderr.decode()}")
                raise Exception(f"Piper failed: {stderr.decode()}")

            # Convert to Windows path and play
            windows_path = subprocess.check_output(["wslpath", "-w", temp_path]).decode().strip()
            print(f"Playing audio from: {windows_path}")
            self.root.after(0, lambda: self.status_label.config(text="🔊 Playing...", fg="green"))
            subprocess.Popen(["cmd.exe", "/c", "start", "/min", "wmplayer", windows_path])

        except Exception as e:
            error_msg = str(e)
            print(f"Playback error: {error_msg}")
            self.root.after(0, lambda: self.status_label.config(text=f"❌ Error: {error_msg}", fg="red"))

    def quit_app(self):
        """Quit"""
        if self.recording and self.recording_process:
            try:
                self.recording_process.terminate()
            except:
                pass
        self.root.quit()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = VoiceTranscriberGUI(root)
    root.mainloop()
