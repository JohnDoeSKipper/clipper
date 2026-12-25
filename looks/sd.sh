#!/bin/bash
# Fetches stable-diffusion.cpp (MIT) ready built, or builds it on Arm. Leaves the program at /tmp/sd/sd-cli.
set -e; mkdir -p /tmp/sd && cd /tmp/sd
if [ "$(uname -m)" = x86_64 ]; then
  url=$(curl -sfL -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/leejet/stable-diffusion.cpp/releases?per_page=5" | jq -r '[.[].assets[].browser_download_url | select(test("Linux-Ubuntu.*x86_64.zip$"))][0]')
  echo "$url"; curl -sfL -o s.zip "$url"; unzip -qo s.zip; chmod +x sd-cli
elif GH_REPO=${GH_REPO} gh release download pilot-assets --pattern sd-arm.tgz --dir . ; then tar xzf sd-arm.tgz
else git clone -q --recursive --depth 1 --shallow-submodules https://github.com/leejet/stable-diffusion.cpp src && cd src && cmake -B build -DCMAKE_BUILD_TYPE=Release -DGGML_NATIVE=ON -DSD_SERVER_BUILD_FRONTEND=OFF > /dev/null < /dev/null && cmake --build build -j4 --target sd-cli | tail -2; cp build/bin/sd-cli .. && cd .. && tar czf sd-arm.tgz sd-cli && gh release upload pilot-assets sd-arm.tgz --clobber
fi
ls -la /tmp/sd/sd-cli
