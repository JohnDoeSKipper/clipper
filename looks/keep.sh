#!/bin/bash
# Brings finished work home from a GitHub machine: keep.sh <files ...> puts them into looks/in/ on this branch as one small commit.
# Another machine may be faster in the same second: then it tries again. looks/in is emptied before anything goes to main.
set -u; B=$GITHUB_REF_NAME; H=/tmp/home_$$; case $B in main|master) echo "never on main"; exit 1;; esac
git clone -q --depth 1 --filter=blob:none --no-checkout --branch "$B" "https://x-access-token:$GH_TOKEN@github.com/$GH_REPO" $H || exit 1
cd $H && git config user.name "github-actions[bot]" && git config user.email "41898282+github-actions[bot]@users.noreply.github.com" && git sparse-checkout set --no-cone /looks/keep.sh && git checkout -q || exit 1
cd - > /dev/null
for k in $(seq 1 40); do
  git -C $H fetch -q --depth 1 origin "$B" && git -C $H reset -q --hard FETCH_HEAD && mkdir -p $H/looks/in && cp -r "$@" $H/looks/in/ && git -C $H add --sparse looks/in && git -C $H commit -qm "in: $(basename "$1")" && git -C $H push -q origin "HEAD:refs/heads/$B" && { echo "home: $*"; rm -rf $H; exit 0; }
  sleep $((RANDOM % 10 + 2))
done; echo "could not bring home: $*"; exit 1
