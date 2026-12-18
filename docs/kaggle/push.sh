#!/bin/bash
# push.sh TAG SCALE "SEEDS" [PAR]: run those seeds of a peak batch on Kaggle. ARMS="..." env picks the arms.
# Needs a Kaggle API token in ~/.kaggle/access_token (Kaggle > Settings > API) and the current commit on GitHub.
# Status: kaggle kernels status USER/diploma-sumo-TAG    Results: docs/kaggle/fetch.sh TAG
set -e
tag=$1 scale=$2 seeds=$3 par=${4:-4}
[ -n "$seeds" ] || { echo "usage: push.sh TAG SCALE \"SEEDS\" [PAR]"; exit 2; }
user=${KAGGLE_USERNAME:-$(kaggle config view | awk '/username/{print $3}')}
repo=$(cd "$(dirname "$0")/../.." && pwd)
commit=$(git -C "$repo" rev-parse HEAD)
git -C "$repo" branch -r --contains "$commit" | grep -q . || { echo "commit $commit is not on GitHub: push first"; exit 1; }
extra=$(cat ~/diploma-sumo-runs/$tag/extra_args 2>/dev/null || cat ~/diploma-sumo-runs/peak22/extra_args)
d=$(mktemp -d); slug=diploma-sumo-${tag//./-}${SLUG_SUFFIX:-}
sed -e "s/__COMMIT__/$commit/" -e "s/__TAG__/$tag/" -e "s/__SCALE__/$scale/" -e "s/__SEEDS__/$seeds/" \
    -e "s/__EXTRA__/$extra/" -e "s/__PAR__/$par/" -e "s/__ARMS__/${ARMS:-regular p050 p100 p150 p200 p300 p500 bubble}/" "$repo/docs/kaggle/run_batch.py" > "$d/run_batch.py"
cat > "$d/kernel-metadata.json" <<J
{"id": "$user/$slug", "title": "$slug", "code_file": "run_batch.py", "language": "python",
 "kernel_type": "script", "is_private": true, "enable_gpu": false, "enable_internet": true,
 "dataset_sources": [], "competition_sources": [], "kernel_sources": []}
J
out=$(kaggle kernels push -p "$d" 2>&1); echo "$out"
! grep -qi error <<< "$out" || exit 1   # the CLI exits 0 even when Kaggle refuses
echo "pushed $user/$slug: seeds $seeds, scale $scale, PAR $par, commit ${commit:0:7}"
