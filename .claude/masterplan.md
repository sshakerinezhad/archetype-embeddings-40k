# Legion Sort — PoC Plan of Attack

## Context

**Problem:** Can modern embedding models discover personality structure from fictional character text — clustering by psychology/values rather than by topic? This is validated against Warhammer 40K Space Marine legions whose lore provides rich personality-differentiated dialogue.

**Why now:** Project started Dec 2025, research phase completed Jan 2026. Zero code exists. COLING 2025 research confirms the core risk (embeddings encode topic > personality by default) BUT instruction-aware models (Qwen3-Embedding-8B) can be directed to focus on personality signal. The timing is right — model capabilities now match the technical requirement.

**Critical test:** Iron Warriors vs Imperial Fists. Same topic (siege warfare), opposite personality (bitter pragmatism vs stoic duty). If they separate in embedding space → approach works.

---

## Architecture Overview

```
epub/txt files
    ↓
[Stage 1: Text Extraction]
    ↓
chapter text + book metadata
    ↓
[Stage 2: Dialogue Extraction + Speaker Attribution]
    ↓
(quote, character_name, book)
    ↓
[Stage 3: Metadata Enrichment via Reference Map]
    ��
(quote, character, legion, loyalty, era, book)
    ↓
[Stage 4: Embedding — Qwen3-Embedding-8B]
    ↓
vectors + metadata
    ��
[Stage 5: Analysis + Visualization]
    ↓
clustering results, UMAP plots, silhouette scores
```

---

## Data Model

Each data point:

| Field | Example | Source |
|-------|---------|--------|
| quote | "I will endure. That is enough." | Extraction pipeline |
| character | Rogal Dorn | LLM attribution |
| legion | Imperial Fists | Reference map lookup |
| loyalty | loyalist | Reference map lookup |
| era | great_crusade | Reference map (character + book) |
| book | Praetorian of Dorn | File metadata |
| chunk_type | dialogue | Pipeline classification |

**Target volume:** 20-50 quotes per character, 4-5 characters per legion, 4 legions = **400-1000 total quotes**

**4 Legions:**
1. Iron Warriors — bitter pragmatism, resentment, results over glory
2. Imperial Fists — stoic duty, honor through suffering, fortification
3. Emperor's Children — perfectionism, aestheticism, sensation-seeking
4. Salamanders — compassion, self-sacrifice, protectiveness

---

## Stage 1: Text Extraction

**Input:** epub/txt files in `data/raw/`
**Output:** Clean chapter text in `data/extracted/{book_name}/chapter_{n}.txt`
**Tech:** `ebooklib` for epub → HTML → text. Simple chapter boundary detection.

Plain txt files pass through with minimal processing (chapter splits if detectable).

---

## Stage 2: Dialogue Extraction + Speaker Attribution

**Input:** Chapter text + character list for that book
**Output:** `(quote, attributed_character, book, chapter)` tuples

**Two-step process:**

1. **Dialogue detection (regex):** Extract all text within quotation marks plus 2-3 surrounding sentences as context. Pattern: `"[^"]{20,500}"` with surrounding paragraph.

2. **Speaker attribution (LLM):** Feed each detected quote + surrounding context + the book's character list to Claude Haiku. Prompt: "Given this passage and these characters present in this book, who is speaking this dialogue? Return only the character name."

**Cost estimate:** ~1000-2000 LLM calls × Haiku pricing = negligible ($0.50-2.00 total)

**Quality control:** User spot-checks 20-30 attributions per legion. If accuracy < 90%, iterate on attribution prompt or context window size.

---

## Stage 3: Metadata Enrichment

**Input:** (quote, character, book)
**Process:** Lookup in character reference map
**Output:** Fully tagged data point with legion, loyalty, era

**Character Reference Map** (user-created, ~50-100 entries):
```json
{
  "Rogal Dorn": {
    "legion": "Imperial Fists",
    "loyalty": "loyalist",
    "era_by_book": {
      "Horus Rising": "great_crusade",
      "Praetorian of Dorn": "mid_heresy",
      "The Solar War": "late_heresy"
    }
  },
  "Perturabo": {
    "legion": "Iron Warriors",
    "loyalty": "traitor",
    "era_by_book": {
      "Magnus the Red": "great_crusade",
      "Angel Exterminatus": "mid_heresy",
      "Hammer of Olympia": "great_crusade"
    }
  }
}
```

**Era definitions:**
- `great_crusade` — Pre-Heresy. All legions still nominally loyal. Cleanest personality signal.
- `isstvan` — The betrayal moment. Loyalties revealed.
- `mid_heresy` — Active civil war. Corruption accelerating for traitors.
- `late_heresy` — Siege of Terra era. Maximum divergence.

---

## Stage 4: Embedding

**Primary model:** Qwen3-Embedding-8B (MTEB 70.6, highest quality available)
- Instruction-aware — key differentiator for personality > topic
- Instruction: *"Represent this character's speech focusing on their personality traits, values, worldview, and emotional disposition. Ignore the specific topic, setting, or military context being discussed."*
- Run via Ollama on rented GPU instance (~16GB VRAM)
- Dimensions: 512 (sweet spot for 400-1000 data points; avoids curse of dimensionality)
- Runtime: ~30 minutes for full corpus

**Baseline comparison:** OpenAI text-embedding-3-small
- No instruction awareness
- Expected to cluster by topic (siege warfare together)
- If Qwen3 separates IW/IF but OpenAI doesn't → proves instruction-aware approach works

**Storage:** JSON files in `data/embeddings/`
```json
{
  "quote": "...",
  "character": "Rogal Dorn",
  "legion": "Imperial Fists",
  "loyalty": "loyalist",
  "era": "great_crusade",
  "book": "Praetorian of Dorn",
  "embedding": [0.23, -0.15, ...],
  "model": "qwen3-embedding-8b"
}
```

---

## Stage 5: Analysis

**Visualizations:**
1. UMAP 2D projection, color by legion
2. UMAP 2D projection, color by loyalty
3. UMAP 2D projection, color by character
4. UMAP 2D projection, color by era

**Quantitative metrics:**
1. Silhouette score by legion (target: > 0.3)
2. Silhouette score by loyalty
3. **Topic control test:** IW quotes about siege vs IF quotes about siege — do they cluster by legion or by topic?
4. Cross-source consistency (if using wiki/Reddit supplements)

**The critical questions the analysis answers:**
- Do Iron Warriors separate from Imperial Fists? (core hypothesis)
- Do loyalists and traitors within Emperor's Children separate?
- Is loyalist EC closer to IF than traitor EC? (personality > legion culture?)
- Do characters within a legion form distinguishable sub-clusters?

---

## Future: User Matching (Post-PoC)

Once clustering is validated:
1. Design personality questions that elicit values/worldview responses
2. Embed user responses with same model + same instruction
3. Measure distance to character centroids, legion zones, loyalty zones
4. Report: "You are most like [character] of the [legion], [loyalty] aligned"

Multiple granularities possible:
- **Legion level:** Nearest legion centroid
- **Loyalty level:** Nearest loyalty sub-cluster within matched legion
- **Character level:** Nearest individual character centroid
- **Era level:** Which version of a character you match (pre-fall vs post-fall)

---

## Directory Structure

```
archetype-embeddings-40k/
├── data/
│   ├── raw/                    # epub/txt source novels
│   ├── extracted/              # per-book chapter text
│   ├── tagged/                 # fully attributed quotes with metadata
│   └── embeddings/             # vectors + metadata (JSON)
├── src/
│   ├── extract.py              # Stage 1: epub/txt → chapter text
│   ├── attribute.py            # Stage 2: dialogue detection + LLM speaker ID
│   ├── enrich.py               # Stage 3: character reference lookup
│   ├── embed.py                # Stage 4: embedding generation
│   └── analyze.py              # Stage 5: UMAP, silhouette, visualization
├── reference/
│   ├── characters.json         # Character → legion/loyalty/era map
│   └── books.json              # Book metadata (which characters appear)
├── results/
│   ├── plots/                  # UMAP visualizations
│   └── metrics/                # Silhouette scores, distances
├── requirements.txt
└─�� README.md
```

---

## User Responsibilities

| Task | Effort | When |
|------|--------|------|
| Select 3-5 novels per legion | ~30 min | Before pipeline runs |
| Provide epub/txt files | ~15 min | Before pipeline runs |
| Build character reference map | ~1-2 hours | Before pipeline runs |
| Spot-check attributions (20-30/legion) | ~30 min | After Stage 2 |
| Interpret results | — | After Stage 5 |

---

## Implementation Sequence

### Phase 1: Setup + Reference Data ✅ COMPLETE (2026-06-03)
- Project scaffolding (dirs, requirements.txt, README)
- `src/extract.py` — epub → chapter text + dramatis personae auto-extraction
- `src/select_characters.py` — interactive character selection with legion/era/loyalty tagging
- 37 tests, TDD throughout
- **Pending:** end-to-end verification with real epub (user must provide files)

### Phase 2: Extraction Pipeline (Stages 2-3) ← NEXT
- Dialogue detection (regex) from extracted chapter text
- LLM speaker attribution (Claude Haiku)
- Metadata enrichment from reference map
- Quality validation tooling
- **Prereq:** Phase 1 end-to-end verified with real data

### Phase 3: Embedding + Analysis (Stages 4-5)
- Qwen3 embedding script (instruction-aware)
- Baseline embedding script (text-embedding-3-small)
- UMAP visualization
- Silhouette scoring
- Comparative analysis (Qwen3 vs baseline)

### Phase 4: Validation
- Run full pipeline on user-provided novels
- Spot-check attribution quality
- Generate analysis
- Evaluate success criteria (IW vs IF separation, silhouette > 0.3)
- Decision: proceed to matching system or iterate

---

## Success Criteria

| Level | What it means |
|-------|---------------|
| GREEN | Legions cluster distinctly. Silhouette > 0.3. IW/IF separate (topic ≠ personality). Loyalty sub-clusters visible. |
| YELLOW | Clusters exist but overlap. IW/IF partially separate. → Iterate on instructions, data quality, or model choice. |
| RED | No meaningful clustering even with instruction-aware model. → Pivot to structured personality framework. |

---

## Key Technical Decisions

| Decision | Choice | Why |
|----------|--------|-----|
| Primary embedding model | Qwen3-Embedding-8B | Highest quality (MTEB 70.6) + instruction-aware (critical for personality > topic) |
| Dimensions | 512 | Optimal for 400-1000 data points. Avoids curse of dimensionality. |
| Speaker attribution | Claude Haiku | Cheap, fast, good at contextual reasoning. Batched calls. |
| Storage | JSON | Simple, readable, sufficient for PoC scale. No premature DB. |
| Era handling | Tag all, analyze primarily on great_crusade | Clean signal for PoC, rich data preserved for future |
| GPU | Rented instance | ~30 min runtime, cost negligible |

---

## Risks and Mitigations

| Risk | Likelihood | Mitigation |
|------|-----------|------------|
| Embeddings cluster by topic despite instructions | Medium | Instruction tuning + Style-Embedding hybrid as fallback |
| Speaker attribution accuracy too low | Low-Medium | Adjust context window, iterate prompt, spot-check validation |
| Not enough dialogue per character in novels | Low | Supplement with internal monologue / narration from POV chapters |
| Qwen3 unavailable or hard to run | Low | Fallback: gemini-embedding-001 (15 cents total, no instruction but highest-dim API model) |

---

## What's NOT in Scope (PoC)

- Web interface / interactive experience
- More than 4 legions
- Real user testing
- Fine-tuning embedding models
- Production deployment
- Automated novel acquisition
