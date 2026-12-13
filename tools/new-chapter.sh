#!/usr/bin/env bash
# Tao thu muc code cho chuong moi:  bash tools/new-chapter.sh 05
set -e
d="$(dirname "$0")/../code/chapter-$1"
mkdir -p "$d/out"
echo "Da tao $d"
