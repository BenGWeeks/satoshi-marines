#!/bin/sh
set -eu
cd "$(dirname "$0")"
node build.mjs
rsvg-convert -f pdf -o ../Operation-Genesis.pdf 1-lid.svg 2-base.svg 3-ends.svg 4-scale.svg 5-plate.svg
rsvg-convert -f pdf -o ../Box-size-guide.pdf size-guide.svg
