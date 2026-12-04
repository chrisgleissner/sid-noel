#!/usr/bin/env bash
# Install or update OBS Studio to the latest release in the official OBS PPA (Ubuntu, needs sudo),
# plus Xvfb for headless runs. CI runs this before the CRT smoke test; run it locally to update OBS.
# The c64stream plugin is not installed here: capture/crt_render.py downloads its latest release into a
# separate OBS configuration on every run.
set -euo pipefail
if ! command -v add-apt-repository > /dev/null; then
    sudo apt-get update -qq
    sudo apt-get install -y software-properties-common
fi
sudo add-apt-repository -y ppa:obsproject/obs-studio
sudo apt-get update -qq
sudo apt-get install -y obs-studio xvfb ffmpeg
obs --version
