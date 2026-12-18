#!/bin/bash
# Grows/shrinks the peak22 xargs pool live (SIGUSR1 = +1, SIGUSR2 = -1). Logs to autoscale.log.
L=~/diploma-sumo-runs/${TAG:-peak22}/autoscale.log; par=${PAR:-5}; last=$(date +%s)
while x=$(pgrep -f "xargs -P .*run_one.sh"); do
  avail=$(awk '/MemAvailable/{print int($2/1048576*10)/10}' /proc/meminfo)
  temp=$(( $(cat /sys/class/hwmon/hwmon*/temp1_input | sort -n | tail -1) / 1000 ))
  now=$(date +%s)
  if awk "BEGIN{exit !($avail < 1.5)}" && [ $par -gt 2 ]; then
    kill -USR2 $x; par=$((par-1)); echo "$(date '+%F %T') -1 -> $par (avail ${avail}G, ${temp}C)" >> $L; last=$now
  elif [ $((now-last)) -ge 600 ] && awk "BEGIN{exit !($avail > 4)}" && [ $temp -lt 88 ] && [ $par -lt 11 ]; then
    kill -USR1 $x; par=$((par+1)); echo "$(date '+%F %T') +1 -> $par (avail ${avail}G, ${temp}C)" >> $L; last=$now
  fi
  sleep 60
done
echo "$(date '+%F %T') pool gone, exit" >> $L
