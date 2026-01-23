# Scratchpad

## Last Session: 2026-01-23

### What Was Done
- Deep research into Phase 1 (Data Collection) requirements
- Researched minimum sample sizes for embedding clustering (UMAP/HDBSCAN)
- Researched what KIND of text works for personality vs topic clustering
- Discovered critical insight: text TYPE matters more than quantity

### Key Research Findings

**Sample Size:**
- Original 20-50/legion is too low → need **100+ per legion** (400+ total minimum)
- Literature recommends 300+ samples for UMAP visualization, 500+ for reliable clustering

**Text Type (Critical):**
- Values-rich content (first-person statements, dialogue, philosophical) → clusters by personality
- Factual descriptions (wiki lore, battle reports) → clusters by topic
- This affects whether the "pure embedding" approach can work at all

### Key Decisions Made
1. **Increase sample size:** 100+ chunks per legion minimum, 200+ ideal
2. **Prioritize novels:** Character dialogue is highest-value source (user has all HH novels)
3. **Era scope:** Focus on Great Crusade (pre-corruption) for cleaner signal
4. **Automation strategy:**
   - POV chapters → attribute to character
   - Dialogue → LLM-assisted speaker identification
   - Wiki/Reddit → linguistic marker scoring
5. **Track metadata:** legion, character, era, chunk_type, source_book

### Complexity Discovered
- HH novels have multiple factions per book (can't treat whole book as one legion)
- Same legion has loyalist/traitor splits (e.g., Saul Tarvitz vs Fulgrim)
- Need character → legion → alignment mapping for proper attribution

### Current State
- Research complete for data collection approach
- Plan documented in `.claude/workplan.md`
- No code written yet

### Next Steps (in order)
1. **Research best novels per legion** - Which HH books have most dialogue for Iron Warriors, Imperial Fists, Emperor's Children, Salamanders?
2. **Build character reference mapping** - Character → Legion → Alignment → Era
3. **Set up novel extraction pipeline** - POV chapters + LLM speaker ID for dialogue
4. **Set up wiki/Reddit pipeline** - Linguistic marker scoring
5. **Build chunk storage** - JSON/SQLite with metadata

### Important Context
- The "pure embedding" approach (no hand-coded traits) is the novel contribution
- Text quality directly determines whether this can work
- Topic control test (IW vs IF siege text) remains the critical validation
- See `.claude/workplan.md` for full data collection plan
- See `.claude/masterplan.md` for original PoC design
