# Proposed generation 4 ("bubble4") - plan under audit
Base: bubble3_LSRT (branch bubble3, commit c9de458; frozen copy ~/diploma-sumo-runs/b3/code). Council vote: ~/diploma-sumo-runs/analysis/deep/council/TALLY.md, BALLOT.md, vote_*.md, r1_*.md.
Panel reviews: ~/diploma-sumo-runs/analysis/deep/panel/review_*.md. Deep findings: ~/diploma-sumo-runs/analysis/deep/{loss,behaviour,unsignal}/findings.md.

1. P  hold-safety: fix the 4 bugs found in r1_claudeB.md (ring->route promotion escapes the R 35 s cap; route holds uncapped;
      escalation-joined signals stay held; a route signal ahead can become a ring and show red to the ambulance). Every hold gets a cap
      (ring 35 s, route/escalation hard release ~60-90 s with cooldown) and stale-position release.
2. S  deployable takeover sequence on every takeover (all preempting arms incl. p500): min green, yellow, all-red (net has no pedestrians).
3. X  honest "no priority" baseline: regular arm where the ambulance may pass red after a short wait (jmDriveAfterRedTime in vType XML).
4. D  deadlock / teleport flagging: mark stops that ended by a teleport; report teleport-free and all-trip results.
5. E  emergency-only ("dark standby") signal at the recurring unsignalised hotspots (247268795, cluster_293900281_3815654738): normally off
      (link states O/o), switched on for the ambulance via TraCI.
6. H  method: per seed shift ambulance departure 0-135 s (15 s steps) for ~200 paired runs; seed set A as dev, frozen set B (34-69) as test;
      car metrics: arrived cars in window, mean speed, total delay, cross-street delay, p95 wait; teleport sensitivity.
Arms: regular, regular_X, p500(+S), bubble3_LSRT(+S), bubble4_P, bubble4_PE.
