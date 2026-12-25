#!/bin/sh
# One-time setup for drawing draft check sheets (no voice model needed). Run from the repo root.
pip install -q --break-system-packages numpy pillow skia-python mido opencv-python-headless 2>/dev/null || pip install -q numpy pillow skia-python mido opencv-python-headless
(cd engine/stage && npm install --no-audit --no-fund --silent)
# skia needs the EGL/GL system libraries, which some containers lack
if ! ldconfig -p | grep -q libEGL.so.1; then
  SUDO=""; [ "$(id -u)" = 0 ] || SUDO="sudo"
  $SUDO apt-get install -y -qq libegl1 libgl1 >/dev/null 2>&1 || { $SUDO apt-get update -qq; $SUDO apt-get install -y -qq libegl1 libgl1; } >/dev/null 2>&1
fi
python3 -c "import skia, cv2" || { echo "draft tools NOT ready: skia or cv2 does not load"; exit 1; }
echo "draft tools ready"
