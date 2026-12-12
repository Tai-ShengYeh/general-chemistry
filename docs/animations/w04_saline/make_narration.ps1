Add-Type -AssemblyName System.Speech
$ErrorActionPreference = 'Stop'
$parts = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'narration.txt') -Encoding UTF8
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
try {
  $s.SelectVoice('Microsoft Hanhan Desktop')
  $s.Rate = -1
  $s.Volume = 100
  for ($i=0; $i -lt $parts.Count; $i++) {
    $s.SetOutputToWaveFile((Join-Path $PSScriptRoot "narration-$i.wav"))
    $s.Speak($parts[$i])
    $s.SetOutputToNull()
  }
} finally { $s.Dispose() }
