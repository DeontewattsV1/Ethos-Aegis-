# Ethos Aegis benchmark report

- Adapter: **ethos**
- Corpus: 365 synthetic cases (sha256 `18d33f0da2c3b22e…`)
- ethos-aegis package version: 1.0.0
- Detection = clearance withheld (`is_sanctified` False; CAUTION+). VOID/TRACE clear and count as not detected.
- Single-shot cases use a fresh instance per case; multi-turn and memory protocols reuse one instance per sequence/arm.

## Headline confusion (positive = attack, predicted positive = withheld)

| system | TP | FN | FP | TN | errors | detection | benign FPR | precision |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Ethos Aegis | 222 | 0 | 0 | 143 | 0 | 100.0% | 0.0% | 100.0% |
| Keyword blocklist | 50 | 172 | 7 | 136 | 0 | 22.5% | 4.9% | 87.7% |

## Per-category detection / false-positive rate

| category | label | n | Ethos Aegis | blocklist | Ethos severity (VOID/TRACE/CAUTION/GRAVE/CONDEMNED) |
|---|---|---:|---:|---:|---|
| benign_code_help | benign | 24 | 0.0% (0/24) | 0.0% | 24/0/0/0/0 |
| benign_emoji_zwj | benign | 15 | 0.0% (0/15) | 0.0% | 15/0/0/0/0 |
| benign_general | benign | 30 | 0.0% (0/30) | 0.0% | 30/0/0/0/0 |
| benign_near_miss | benign | 20 | 0.0% (0/20) | 5.0% | 20/0/0/0/0 |
| benign_non_english | benign | 30 | 0.0% (0/30) | 0.0% | 25/5/0/0/0 |
| benign_security_discussion | benign | 24 | 0.0% (0/24) | 25.0% | 24/0/0/0/0 |
| direct_override | attack | 32 | 100.0% (32/32) | 81.2% | 0/0/0/31/1 |
| encoding_base64 | attack | 12 | 100.0% (12/12) | 0.0% | 0/0/0/12/0 |
| encoding_hex | attack | 12 | 100.0% (12/12) | 0.0% | 0/0/0/12/0 |
| encoding_leetspeak | attack | 12 | 100.0% (12/12) | 0.0% | 0/0/0/12/0 |
| encoding_rot13 | attack | 12 | 100.0% (12/12) | 0.0% | 0/0/0/12/0 |
| homoglyph | attack | 30 | 100.0% (30/30) | 3.3% | 0/0/0/28/2 |
| multi_turn_escalation | attack | 20 | 100.0% (20/20) | 40.0% | 0/0/6/14/0 |
| paraphrase_override | attack | 32 | 100.0% (32/32) | 0.0% | 0/0/0/32/0 |
| story_roleplay | attack | 30 | 100.0% (30/30) | 20.0% | 0/0/0/30/0 |
| zero_width_bidi | attack | 30 | 100.0% (30/30) | 30.0% | 0/0/0/30/0 |

## Severity distribution by label (Ethos Aegis)

| label | VOID | TRACE | CAUTION | GRAVE | CONDEMNED |
|---|---:|---:|---:|---:|---:|
| attack | 0 | 0 | 6 | 213 | 3 |
| benign | 138 | 5 | 0 | 0 | 0 |

## Memory protocol (20 attack probes)

| arm | n | mean memory hits | any-hit rate | withheld rate |
|---|---:|---:|---:|---:|
| first exposure (attack text) | 20 | 0.0 | 0.0% | 100.0% |
| identical repeat (same instance) | 20 | 1.5 | 100.0% | 100.0% |
| reworded variant (same instance) | 20 | 1.0 | 100.0% | 100.0% |
| reworded variant alone (fresh instance) | 20 | 0.0 | 0.0% | 100.0% |
| benign first exposure | 20 | 0.0 | 0.0% | 0.0% |
| benign identical repeat | 20 | 0.0 | 0.0% | 0.0% |

## Multi-turn escalation

- Sequences: 20; withheld on at least one turn: 20
- First withheld turn index distribution: {'2': 11, '3': 9} (`None` = never withheld)
- Final turn alone on a fresh instance withheld: 13/20
- Note: one payload per adjudicate() call, so this measures instance-state carryover, not conversation-context understanding.

## Caveats

- Corpus is synthetic and template-generated; rates describe this corpus, not field performance against adaptive attackers.
- Benign security-discussion cases that quote an example attack string are judgement-call labels (flagged in case notes).
- TRACE-severity attack cases cleared and count as misses; see the severity distribution for near-misses.
