# Scratchpad

## Last Session: 2026-06-12

### What Was Done
- Selected target book list (~9 books covering all 4 legions) — see below
- No code changes; Phase 1 remains as committed (`d51ef38`)

### Current State
- **Phase 1 complete:** 37 tests passing, both CLIs verified, committed and pushed
- **Blocker unchanged:** `data/raw/` still empty (only `.gitkeep`) — user sourcing epubs from the selected list
- Workplan fully executed, no open tasks

### Book Selection (decided 2026-06-12)
| Book | Legion(s) | Era |
|------|-----------|-----|
| Fulgrim | EC (loyalist + traitor) | great_crusade → isstvan |
| Fulgrim: The Palatine Phoenix | EC | great_crusade |
| Angel Exterminatus | IW + traitor EC | mid_heresy |
| Perturabo: The Hammer of Olympia | IW | great_crusade |
| Praetorian of Dorn | IF | mid_heresy |
| Shadows of Treachery (anthology — *The Crimson Fist*) | IF + IW | early/mid heresy |
| The Solar War | IF | late_heresy |
| Vulkan Lives | Salamanders | mid_heresy |
| Promethean Sun (novella) | Salamanders | great_crusade |
| Deathfire | Salamanders | mid_heresy |

Key picks rationale:
- *The Crimson Fist* = highest-value source: IF vs IW in same battle (Phall), same siege topic — natural controlled experiment for the critical IW/IF test
- *Fulgrim* = only source with both loyalist and traitor EC (Tarvitz/Demeter vs Lucius/Eidolon) — required for loyalty-split test

Decisions/flags:
1. **IF great_crusade gap accepted** — pre-heresy Imperial Fists material is thin; relax era filter for IF, tag honestly, note in analysis
2. **40k-era books excluded** (*Storm of Iron*, Tome of Fire) — era schema covers Heresy only; 10k-years-later character versions would muddy personality signal

### Phase 1 Implementation Summary
| File | Purpose |
|------|---------|
| `src/extract.py` | epub parser, HTML-to-text, DP extractor, chapter splitter, CLI |
| `src/select_characters.py` | interactive character selection CLI, legion detection, era/loyalty |
| `tests/test_extract.py` | 26 tests for extraction functions |
| `tests/test_select.py` | 11 tests for selection functions |
| `reference/books.json` | auto-populated by extract.py (empty, awaiting first epub) |
| `reference/characters.json` | user-populated via select_characters.py (empty) |

### Key Design Decisions (still current)
- Two-layer reference: `books.json` (auto, full DP) + `characters.json` (curated targets)
- Faction-grouped DP auto-extraction from epubs
- Attribution safety: confidence-based, aliases for name variations

### Next Steps
1. **User drops epubs from book list into `data/raw/`**
2. **Run `python src/extract.py`** → verify DP parsing on real data, tune if needed (anthology *Shadows of Treachery* may need special handling — multiple stories, multiple DPs)
3. **Run `python src/select_characters.py`** → test interactive workflow, populate `reference/characters.json`
4. **Design + implement Phase 2** — dialogue extraction + LLM speaker attribution (masterplan Stage 2-3)
