#!/bin/bash
# status.sh: how far the peak22 batch is.
T=${TAG:-peak22}; O=~/diploma-sumo-runs/out/$T; P=~/diploma-sumo-runs/$T
done=$(ls $O/*/s*/done 2>/dev/null | wc -l)
bad=$(ls $P/failed 2>/dev/null | wc -l)
echo "done $done/160 (crashed, will retry/skip: $bad)  STOP file: $([ -e $P/STOP ] && echo yes || echo no)"
echo "running: $(pgrep -fc "scenario.py.*out/$T")  temp: $(( $(cat /sys/class/thermal/thermal_zone*/temp /sys/class/hwmon/hwmon*/temp1_input 2>/dev/null | sort -n | tail -1) / 1000 )) C  AC: $(cat /sys/class/power_supply/{AC,ADP}*/online 2>/dev/null | head -1 | grep . || echo desktop)"
tail -5 $P/progress.log 2>/dev/null || true
