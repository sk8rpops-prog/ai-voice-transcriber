# PowerShell script to record audio
param(
    [string]$OutputPath,
    [int]$DurationSeconds = 30
)

Add-Type -AssemblyName System.Speech

# Create audio recorder
Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;

public class AudioRecorder {
    [DllImport("winmm.dll", EntryPoint = "mciSendStringA", CharSet = CharSet.Ansi)]
    public static extern int mciSendString(string lpstrCommand, string lpstrReturnString, int uReturnLength, IntPtr hwndCallback);
}
"@

Write-Host "Recording... Press ENTER to stop" -ForegroundColor Green

# Start recording
[AudioRecorder]::mciSendString("open new Type waveaudio Alias recsound", "", 0, [IntPtr]::Zero)
[AudioRecorder]::mciSendString("record recsound", "", 0, [IntPtr]::Zero)

# Wait for user input
$null = Read-Host

# Stop and save
Write-Host "Stopping..." -ForegroundColor Yellow
[AudioRecorder]::mciSendString("stop recsound", "", 0, [IntPtr]::Zero)
[AudioRecorder]::mciSendString("save recsound `"$OutputPath`"", "", 0, [IntPtr]::Zero)
[AudioRecorder]::mciSendString("close recsound", "", 0, [IntPtr]::Zero)

Write-Host "Saved to: $OutputPath" -ForegroundColor Green
