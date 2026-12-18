"""Kaggle kernel: run part of a peak batch (docs/peak22/driver.sh) on Kaggle's free CPUs.

Pushed by docs/kaggle/push.sh, which fills in the settings below. Kaggle saves only
/kaggle/working, and only if the kernel ends before its 12 h limit, so the run stops
starting new sims after STOP_AFTER_H hours and packs whatever is done into results.tar.gz.
"""
import os
import subprocess
import threading
import time

# ---------- filled in by push.sh ----------
COMMIT = "__COMMIT__"
TAG = "__TAG__"
SCALE = "__SCALE__"
SEEDS = "__SEEDS__"
ARMS = "__ARMS__"
EXTRA = "__EXTRA__"
PAR = int("__PAR__")
STOP_AFTER_H = 10.0  # [h] no new sims after this (the kernel dies at 12 h)

REPO_URL = "https://github.com/TeodorTodorovski01/diploma-sumo.git"
REPO, S = "/tmp/diploma-sumo", "/tmp/runs"


def sh(cmd):
    print("+", cmd, flush=True)
    subprocess.run(cmd, shell=True, check=True, executable="/bin/bash")


started = time.time()
sh(f"git clone -q {REPO_URL} {REPO} && cd {REPO} && git checkout -q {COMMIT}")
# Own venv: Kaggle's preinstalled packages must not change the pinned versions.
# The lock comes from a newer Python; if it does not install here, pin only what decides the results.
# Kaggle's Python has no ensurepip, so `python -m venv` fails; virtualenv brings its own pip.
sh(f"cd {REPO} && pip install -q virtualenv && python -m virtualenv -q venv && (venv/bin/pip install -q -r requirements-lock.txt || venv/bin/pip install -q "
   f"eclipse-sumo==1.28.0 sumolib==1.28.0 traci==1.28.0 sumo-data==1.28.0 matplotlib networkx)")
sh(f"{REPO}/venv/bin/python -c 'import sumolib, traci, matplotlib, networkx; print(\"imports ok\")'")
# newskopje.net.xml is git-ignored: build it (8 s); the body md5 must match the local build
sh(f"cd {REPO} && newskopje/build.sh && sed '1,/-->/d' newskopje/newskopje.net.xml | md5sum")
sh(f"mkdir -p {S}/{TAG} && echo '{EXTRA}' > {S}/{TAG}/extra_args && nproc && free -g")


def stop_later():
    time.sleep(max(0, STOP_AFTER_H * 3600 - (time.time() - started)))
    open(f"{S}/{TAG}/STOP", "w").close()
    print("STOP: time limit near, running sims finish", flush=True)


threading.Thread(target=stop_later, daemon=True).start()
env = {**os.environ, "S": S, "TAG": TAG, "SCALE": SCALE, "SEEDS": SEEDS, "ARMS": ARMS, "PAR": str(PAR), "MAXTEMP": "200"}
# The driver removes a STOP file on start, so start it before the timer could fire.
subprocess.run([f"{REPO}/docs/peak22/driver.sh"], env=env)
sh(f"tail -5 {S}/{TAG}/progress.log")
# Route files are regenerated from the seed; leave them out to keep the output small.
sh(f"cd {S} && tar czf /kaggle/working/results.tar.gz --exclude='passenger.rou*' --exclude='*.trips.xml' "
   f"out/{TAG} {TAG}/progress.log")
sh("ls -lh /kaggle/working")
