#!/usr/bin/env bash
# Asks the ElevenLabs music API for the soundtrack. The key is added by the network proxy here; elsewhere set ELEVENLABS_API_KEY.
# usage: bash music.sh out.mp3 [length in ms]
set -euo pipefail; R=$(mktemp)
P='Upbeat instrumental for a short furniture workshop film. Exactly 120 BPM, 4/4, starts on the first beat with no intro. Playful wooden percussion (woodblock, marimba, hand claps), punchy dry kick and snare, funky round bass line, bright muted guitar stabs, light organ chords. Energetic, warm, confident, with a small lift in the middle and a clean final hit at the end. No vocals.'
python3 - "$P" "${2:-34000}" > "$R" <<'PY'
import json, sys; print(json.dumps(dict(prompt=sys.argv[1], music_length_ms=int(sys.argv[2]), force_instrumental=True)))
PY
H=(); [ -n "${ELEVENLABS_API_KEY:-}" ] && H=(-H "xi-api-key: $ELEVENLABS_API_KEY")
curl -sS --max-time 280 -o "$1" -w '%{http_code} %{content_type} %{size_download}\n' "${H[@]}" -H 'Content-Type: application/json' --data-binary "@$R" 'https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192'
