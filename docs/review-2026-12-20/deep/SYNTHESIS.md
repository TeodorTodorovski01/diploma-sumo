# Deep analysis synthesis (2026-12-20) - bubble3 improvement
Sources: loss/findings.md, behaviour/findings.md, unsignal/findings.md, consult/{codex,copilot}{,_r2}.md (Gemini blocked: personal OAuth no longer supported).
Consensus ranking (both outside models + our data):
1. F fix: ring->route promotion escapes R 35 s cap (two ~360 s holds, s23). Correctness fix; no promised time gain.
2. B queue flush: green lead = startup + n*headway, only if downstream has space. Target ~20 s/run spillback (signal already taken over in 6/6 events).
3. C gap creation at priority junctions: TraCI openGap/slowDown on major-road cars when ambulance queued on minor approach. Largest bucket (49 s/run yield queues). Label as imposed cooperative control.
4. A (user idea, signal broadcast "move aside"): warnings are real (C-ITS EVA, SAE J2735 EVA) but a new signal-colour meaning is invented. Model as warning-response arm: penetration 0/25/50/100 x compliance 0/25/50/100, reaction 2-5 s, changeLane only where legal. Verdict both: bounded sensitivity experiment, not a full chapter.
5. E 65 km/h: realism choice, not a controller win; must apply to all arms.
D reactiondist, G jmIgnore*: low (most stops are behind cars).
Method: report teleport-resolved events separately (s30/s33 339 s), safety proxies, paired variance; 10 s effect needs ~290 seeds.
