# Bubble3a: learned timing inside the bubble3 shell

`centar/bubble3a.py` (`Bubble3a(Bubble3)`, all fixes LSRTEQ), trainer `centar/bubble3a_train.py`.
The net is bubble2a's (numpy GNN, 521 weights, 13 features, 2 message-passing rounds).

- Shell = Bubble3 LSRTEQ, untouched. The net hooks in through `Bubble2.early(tls)` (a no-op in bubble2/3):
  a route signal joins as soon as its logit > 0 (then stays until passed, like any joined signal); a side
  signal is gated while its logit > 0 (changes at most every 10 s). Everything else (window, rings, yellow,
  release) is the shell's, so the net can only act EARLIER than the just-in-time rule.
- The net sees `Bubble3.gate()`'s plan: rings the R cap removed and the window the L cap allows are not
  offered to it, so it cannot bypass them. All logits negative (or `--bubble3a-weights none`) = bubble3_LSRTEQ exactly.
- Training: OpenAI-ES (antithetic, Adam, resumable). Fitness of a candidate = centred ranks (ties share the mean
  rank) of the candidates' costs within each seed, averaged over the generation's seeds. Cost is bubble2a's
  (ambulance slow seconds, stops, extra teleports, time loss, extra car waiting vs the `regular` arm).
- `curve.csv` extra columns: `beat_shell_frac` (share of (candidate, seed) pairs with a lower cost than the shell
  run, i.e. bubble3a with no net, on that seed), `centre_vs_shell` (mean over seeds of (centre - shell) / (|shell| + 1)).
- Export: `bubble3a_train.py --out DIR --export` writes `centar/bubble3a_weights.npz`.
