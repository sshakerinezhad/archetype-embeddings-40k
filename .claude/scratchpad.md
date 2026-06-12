# Scratchpad

## 2026-06-12 (remote session) — extraction run BLOCKED: no inputs in remote clone

The autonomous extraction run was attempted from a remote (cloud) Claude Code session.
`data/raw/` is empty there: epubs are gitignored by design, so a fresh clone has no
input files. Nothing was run, no code changed. Preflight baseline verified: deps
install clean, 37/37 tests pass.

**The workplan is still valid and untouched — re-run it from the local machine
where the 11 epubs exist in `data/raw/`.**

## Last Session: 2026-06-12 (planning session — handoff to autonomous executor)

### What Was Done
- All 11 selected epubs obtained and placed in `data/raw/` ✅ (blocker cleared)
- Checkpoint commit `19a7250` pushed: `.gitignore` added (epubs/derived data/pycache excluded — copyrighted content must NEVER hit the public GitHub repo), book list recorded, commands→skills cleanup
- **Wrote `.claude/workplan.md`: full runbook for autonomous extraction run** — next session executes it
- No extraction run yet, no code changes

### FOR THE NEXT SESSION (tmux, unattended)
**Your job: execute `.claude/workplan.md` top to bottom via superpowers:executing-plans.**
- Run `src/extract.py` over 11 epubs, verify per-book quality, fix parser issues TDD-style
- Failure Playbook in workplan covers: missing DP, epub crashes, anthology (*Shadows of Treachery*), junk chapters, HTML leakage
- Hard rules: never commit `data/` content, no AI attribution in commits, ~3 fix attempts per book then SKIP, two STOP conditions defined in workplan
- **Do NOT run `src/select_characters.py`** (interactive — user away)
- Finish: tests green, commits pushed, scratchpad updated with results table, final report printed
- User returns expecting: extraction verified for all 11 books (or explicit SKIP diagnoses)

### Current State
- Phase 1 code complete since 2026-06-03 (`d51ef38`), 37 tests passing
- `data/raw/`: 11 epubs (see book table below)
- `reference/books.json`: empty `{"books": []}` — extraction will populate
- `reference/characters.json`: empty — user populates via select_characters.py AFTER extraction verified

### Book List (in data/raw/)
| Book | Legion(s) | Era |
|------|-----------|-----|
| Fulgrim | EC (loyalist + traitor) | great_crusade → isstvan |
| Fulgrim The Palatine Phoenix | EC | great_crusade |
| Angel Exterminatus | IW + traitor EC | mid_heresy |
| Perturabo The Hammer of Olympia | IW | great_crusade |
| Praetorian of Dorn | IF | mid_heresy |
| Shadows of Treachery (anthology — *The Crimson Fist* is the target story) | IF + IW | early/mid heresy |
| The Solar War | IF | late_heresy |
| Vulkan Lives Unto the Anvil | Salamanders | mid_heresy |
| Promethean Sun (novella) | Salamanders | great_crusade |
| Vulkan Lord of Drakes | Salamanders | great_crusade |
| Deathfire | Salamanders | mid_heresy |

Key rationale (decided 2026-06-12):
- *The Crimson Fist* = IF vs IW at Phall, same siege topic — controlled experiment for critical IW/IF test
- *Fulgrim* = only source with both loyalist and traitor EC — required for loyalty-split test
- IF great_crusade gap accepted (material thin); 40k-era books excluded (era schema = Heresy only)

### After Extraction Verified (user, when back)
1. Run `python src/select_characters.py` → populate `reference/characters.json`
2. Plan Phase 2: dialogue extraction + Claude Haiku speaker attribution (masterplan Stage 2-3)
