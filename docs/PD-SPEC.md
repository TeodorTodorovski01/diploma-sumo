# PD: fixed preemption with a dynamic trigger distance

Same as `--preempt --controller fixed` (green selection, hold until passed, MAX_PRESENCE 120 s,
Stall rule, yellow release), except the trigger distance is per signal:

    D = clamp( v * (YELLOW + STARTUP + HEADWAY * q + MARGIN), D_MIN, D_MAX )

- YELLOW 3 s, STARTUP 2 s, HEADWAY 2 s/car, MARGIN 5 s (centar/bubble.py); D_MIN 100 m, D_MAX 800 m
  (`--pd-min`, `--pd-max`).
- v = max(ambulance speed, 0.7 * speed limit of its current lane) (`--pd-speed-fraction`); the max
  avoids D collapsing when the ambulance is stopped or slow.
- q = halting vehicles (speed < 0.1 m/s) on all lanes of the route edges from the ambulance to the
  signal's stop line (cars ahead of the ambulance on its own edge; whole edges after that).
- Re-evaluated every step for each upcoming signal within D_MAX; fires when distance <= D, then is
  latched for that approach (D shrinking later does not release it).

CLI: `--preempt-distance dynamic`. job.sh arms: `PD` (`--sumo-route`), `PD_live` (own route).
signals.csv: three extra rows per triggered signal, events `pd_D`, `pd_q`, `pd_v` (seconds column
holds the value). Other arms' signals.csv are unchanged.
