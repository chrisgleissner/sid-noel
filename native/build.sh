#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")/.."
mkdir -p build
64tass --cbm-prg --long-branch -Wall -o build/sidnoel.prg native/player.s
cp native/sidnoel.cfg build/sidnoel.cfg
