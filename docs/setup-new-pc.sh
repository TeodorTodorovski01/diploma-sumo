#!/bin/bash
# setup-new-pc.sh LAPTOP_HOST : set up the thesis work on a fresh Fedora PC and pull state from the laptop.
#   LAPTOP_HOST = ssh target of the old laptop (e.g. ttodorovski@192.168.1.23); the laptop needs sshd running:
#   on the laptop: sudo systemctl start sshd
# Run on the NEW PC:  bash setup-new-pc.sh ttodorovski@<laptop-ip>
set -euo pipefail
L=${1:?usage: setup-new-pc.sh user@laptop-ip}

sudo dnf install -y git python3 python3-pip rsync gdb texlive-scheme-medium lm_sensors

# 1. Code (branch Claudes-Plan holds all work).
[ -d ~/diploma-sumo ] || git clone -b Claudes-Plan https://github.com/TeodorTodorovski01/diploma-sumo.git ~/diploma-sumo
cd ~/diploma-sumo
python3 -m venv venv
venv/bin/pip install -r requirements.txt
venv/bin/python -m unittest discover -s tests 2>&1 | tail -3

# 2. Results and batch state (~6 GB) - never under /tmp (tmpfs = RAM).
rsync -a --info=progress2 "$L:diploma-sumo-runs/" ~/diploma-sumo-runs/

# 3. Claude Code profile (config, agents, skills, memory). Fresh snapshot on the laptop first.
ssh "$L" '~/claude-profile/make-profile.sh'
rsync -a "$L:claude-profile/" ~/claude-profile/
command -v claude >/dev/null || curl -fsSL https://claude.ai/install.sh | bash
~/claude-profile/install.sh

echo
echo "Done. Next: run 'claude' in ~ (log in, accept plugins), then say: read ~/diploma-sumo/docs/HANDOFF.md"
echo "CPU threads: $(nproc)   RAM: $(free -g | awk '/Mem/{print $2}') GB   -> pick PAR (sims in parallel) from HANDOFF.md"
