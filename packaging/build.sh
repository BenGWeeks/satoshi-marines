#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 covers.py
rsvg-convert --width 1645 --height 1190 -o ../Satoshi-Marines-Medium.png medium-cover.svg
rsvg-convert -f pdf -o ../Satoshi-Marines-TD-Prints.pdf td-prints.svg
rsvg-convert -f pdf -o ../Satoshi-Marines-Label-A4.pdf label-a4.svg
