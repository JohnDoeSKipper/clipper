#!/bin/bash
# frames.sh <outdir> <frames_*.mp4 ...>: takes the short films of clay-film.yml apart into the pictures named in the .txt beside each of them
set -eu; O=$1; shift; mkdir -p "$O"
for f in "$@"; do t=$(mktemp -d); ffmpeg -v error -i "$f" -vf scale=in_color_matrix=bt709:in_range=tv:out_range=pc -q:v 1 -qmin 1 -pix_fmt yuvj444p "$t/%05d.jpg"; k=0; while read -r n; do k=$((k+1)); mv "$t/$(printf %05d $k).jpg" "$O/$n"; done < "${f%.mp4}.txt"; rm -rf "$t"; done
