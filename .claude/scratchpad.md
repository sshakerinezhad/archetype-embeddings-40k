# Scratchpad

## Last Session: 2026-06-03

### What Was Done
- Brainstormed Phase 1 design in detail (character selection workflow, reference data schemas)
- Key design decisions: two-layer system (books.json for LLM attribution context, characters.json for targets), faction-grouped dramatis personae auto-extraction from epubs, confidence-based attribution to avoid misattribution
- Spec finalized and saved to `docs/superpowers/specs/2026-06-03-phase1-setup-reference-data.md`
- Spec sent to Ultraplan for remote refinement — refined version saved to `.claude/workplan.md`
- Implementation plan written via writing-plans skill — saved to plan file
- Plan has 8 tasks with TDD, exact code, bite-sized steps

### Key Design Decisions (this session)

**Two-layer reference system:**
- `reference/books.json` — auto-populated by extract.py with dramatis personae (faction-grouped)
- `reference/characters.json` — user-populated via select_characters.py (targets only)
- Full dramatis personae feeds LLM for attribution accuracy; only selected characters' quotes kept

**Character selection workflow:**
- User drops epub → extract.py auto-parses dramatis personae with faction groups
- select_characters.py shows faction-grouped list, user selects groups/individuals
- Smart defaults: auto-detect legion from faction name, shorthand for loyalty/era
- Characters already tracked just get era_by_book updated

**Attribution safety:**
- LLM outputs confidence level; low confidence → flagged as "unconfirmed"
- Wrong label worse than no label — never silent misattribution
- Aliases field on characters for name variation matching

### Artifacts

| File | Status | Purpose |
|------|--------|---------|
| `.claude/masterplan.md` | Current | High-level PoC architecture (from 2026-05-25 session) |
| `.claude/workplan.md` | Current | Phase 1 spec (Ultraplan-refined) |
| `docs/superpowers/specs/2026-06-03-phase1-setup-reference-data.md` | Current | Formal spec |
| Plan file (`.claude/plans/hey-my-friend-long-cozy-pebble.md`) | Current | 8-task implementation plan with TDD |
| `.claude/changelog/2026-01-23-original-poc-plan.md` | Archive | Old masterplan |

### Current State
- Zero code written
- Full implementation plan ready with exact code for all 8 tasks
- Plan NOT yet approved — user opened it in editor to review
- Two execution options available: subagent-driven (recommended) or inline

### Next Steps
1. **User approves implementation plan** (reviewing in editor now)
2. **Execute plan** — 8 tasks: scaffolding → utilities TDD → DP parser TDD → chapter extraction TDD → extract.py CLI → selection logic TDD → select_characters.py CLI → README
3. **User provides test epub** for end-to-end verification
4. **Commit and move to Phase 2** (dialogue extraction + LLM attribution)
