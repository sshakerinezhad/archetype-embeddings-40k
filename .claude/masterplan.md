# Legion Sort - Proof of Concept Plan

## Goal
Validate whether legion-associated text naturally clusters by personality/values in embedding space, not just by topic.

## The Hypothesis
Text about different legions will cluster in ways that reflect psychological/philosophical differences, making user-to-legion matching viable via embedding similarity.

## The Risk
Embeddings might cluster by **topic** (siege warfare, Chaos corruption, loyalty themes) rather than **personality**. If Iron Warriors and Imperial Fists cluster together because "siege," the approach fails.

---

## PoC Design

### Phase 1: Data Collection

**Legions to test:** 4 legions chosen for psychological diversity AND topical overlap (to stress-test topic vs personality)

| Legion | Psychological Profile | Topical Overlap |
|--------|----------------------|-----------------|
| Iron Warriors | Bitter pragmatism, resentment, results over glory | **Siege warfare** (overlaps with Imperial Fists) |
| Imperial Fists | Stoic duty, honor through suffering, fortress builders | **Siege warfare** (overlaps with Iron Warriors) |
| Emperor's Children | Perfectionism, aestheticism, sensation-seeking | Chaos corruption |
| Salamanders | Compassion, self-sacrifice, protectiveness | Fire/forge themes |

**Critical test pair:** Iron Warriors vs Imperial Fists
- Both focused on siege warfare (same topic)
- Psychologically opposite (bitter resentment vs noble duty)
- If they cluster by topic → approach fails
- If they cluster by legion → approach works

**Sources per legion:**
- Lexicanum wiki articles
- 40K Fandom wiki articles
- r/40klore posts (search "[Legion Name]" + filter high-quality)
- Optional: Excerpts from novels

**Target:** ~20-50 text chunks per legion for initial test

### Phase 2: Processing & Embedding

**Chunking strategy:**
- Split by paragraph or ~500 tokens
- Keep source metadata (legion, source type)

**Embedding model options:**
- `text-embedding-3-small` (OpenAI) - good baseline, cheap
- `text-embedding-3-large` (OpenAI) - better quality
- `nomic-embed-text` (open source alternative)
- `voyage-large-2` (if budget allows, strong performer)

Start with `text-embedding-3-small` for speed/cost, upgrade if results are promising but noisy.

### Phase 3: Analysis & Validation

**Visualization:**
- UMAP or t-SNE projection to 2D
- Color by legion
- Look for: distinct clusters, not just topic-based blobs

**Quantitative metrics:**

1. **Silhouette score** - How well-separated are legion clusters?
2. **Topic control test:**
   - Take siege-related text from Iron Warriors AND Imperial Fists
   - Do they cluster by topic (together) or legion (apart)?
   - This is the critical test

3. **Cross-source consistency:**
   - Does wiki text and Reddit text about the same legion cluster together?
   - If yes, embedding captures legion identity, not source style

4. **Synthetic user test:**
   - Write 3-5 "user responses" per legion archetype
   - Example for Salamanders: "I believe protecting innocent people is worth any sacrifice"
   - Check if they match expected legion

---

## Success Criteria

### GREEN LIGHT (proceed to full implementation)
- [ ] Legion clusters are visually distinct
- [ ] Silhouette score > 0.3 (reasonable separation)
- [ ] Topic control test passes: siege text clusters by legion, not together
- [ ] Synthetic user responses match expected legions >70% of the time

### YELLOW LIGHT (promising but needs refinement)
- Clusters exist but overlap significantly
- Topic control test is mixed
- **Action:** Try curating personality-focused text, or different embedding model

### RED LIGHT (pivot required)
- No meaningful clustering by legion
- Topic dominates completely
- **Action:** Abandon pure embedding approach, move to structured personality model or trait extraction

---

## Implementation Steps

1. **Set up project structure**
   - Python environment with dependencies
   - Data storage (JSON/SQLite for simplicity)
   - Secrets management for API keys

2. **Build data collectors**
   - Wiki scraper (Lexicanum + Fandom)
   - Reddit collector (using PRAW or pushshift)
   - Manual curation interface for quality control

3. **Build embedding pipeline**
   - Chunking logic
   - Embedding API wrapper
   - Store embeddings with metadata

4. **Build analysis tools**
   - UMAP visualization
   - Clustering metrics
   - Topic control test harness
   - Synthetic user test harness

5. **Run PoC and evaluate**

---

## Decisions Made

1. **Legions:** Iron Warriors, Imperial Fists, Emperor's Children, Salamanders
2. **Embedding model:** text-embedding-3-small (upgrade to large if promising but noisy)
3. **Data target:** 20-50 chunks per legion initially

---

## Tech Stack (Proposed)

- **Language:** Python 3.11+
- **Embeddings:** OpenAI API (text-embedding-3-small initially)
- **Visualization:** matplotlib + UMAP
- **Data storage:** JSON files initially, SQLite if needed
- **Reddit:** PRAW library
- **Web scraping:** requests + BeautifulSoup
