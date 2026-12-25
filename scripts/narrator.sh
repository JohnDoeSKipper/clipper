#!/bin/sh
# The davinci narrator reads the Paintings scripts (engine/narrator.py). It needs its own environment, because its libraries
# don't run on the python of the rest.   sh scripts/narrator.sh <python 3.12> specs/queue/*.json
set -e
PY="$1"; shift
grep -lq '"channel": *"paintings"' "$@" || { echo "no Paintings script to read"; exit 0; }
"$PY" -m venv cache/voice-env
cache/voice-env/bin/pip install -q torch torchaudio --index-url https://download.pytorch.org/whl/cpu
cache/voice-env/bin/pip install -q qwen-tts==0.1.1
# a slow or broken download must not cost the day: try again, what has been read stays
for i in 1 2 3; do
  cache/voice-env/bin/python engine/narrator.py read "$@" && exit 0
  echo "the narrator stopped (try $i)"; sleep $((i * 30))
done
exit 1
