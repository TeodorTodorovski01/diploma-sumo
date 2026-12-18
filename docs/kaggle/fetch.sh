#!/bin/bash
# fetch.sh TAG [PART]: download a finished Kaggle run and unpack it next to the local runs (never overwrites done runs).
set -e
tag=$1 suf=${2:+-$2}; user=${KAGGLE_USERNAME:-$(kaggle config view | awk '/username/{print $3}')}
d=~/diploma-sumo-runs/kaggle_$tag$suf; mkdir -p "$d"
kaggle kernels status "$user/diploma-sumo-${tag//./-}$suf"
kaggle kernels output "$user/diploma-sumo-${tag//./-}$suf" -p "$d"
tar xzf "$d/results.tar.gz" -C "$d"
mkdir -p ~/diploma-sumo-runs/out/$tag
cp -rn "$d/out/$tag/." ~/diploma-sumo-runs/out/$tag/
echo "unpacked $(ls -d "$d"/out/$tag/*/s* | wc -l) runs into ~/diploma-sumo-runs/out/$tag (kaggle log: $d/$tag/progress.log)"
