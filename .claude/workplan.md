# Phase 1 Research: Data Collection Considerations

## Research Summary

### Question 1: Is 20-50 chunks per legion enough data?

**Short answer: It's on the low end, and may produce noisy/unreliable results.**

**What the literature says:**
- UMAP visualization: Minimum ~300 samples total for meaningful visualization ([UMAP docs](https://umap-learn.readthedocs.io/en/latest/clustering.html))
- Reliable clustering: 500+ samples recommended for consistent results
- HDBSCAN's `min_cluster_size` parameter defaults to 10, meaning clusters need at least 10 members to not be classified as noise ([BERTopic Best Practices](https://maartengr.github.io/BERTopic/getting_started/best_practices/best_practices.html))
- Small corpus problems are noted as challenging - "default hyperparameters do not work well for problems with short text and a small corpus" ([BERTopic FAQ](https://maartengr.github.io/BERTopic/faq.html))

**Your current plan:**
- 4 legions × 20-50 chunks = 80-200 total samples
- This is **below the recommended minimums**

**Recommendation:**
- **Minimum viable:** 50+ chunks per legion (200+ total) with significant hyperparameter tuning
- **Recommended:** 100+ chunks per legion (400+ total) for clearer signal
- **Ideal:** 200+ chunks per legion for robust clustering

**Tradeoff for PoC:** A smaller dataset CAN show whether clustering is possible at all, but noisy results may lead to false negatives (concluding the approach doesn't work when it might with more data). Given this is a validation test, erring toward MORE data is safer.

---

### Question 2: Does the KIND of text matter?

**Short answer: YES - this is critical and potentially more important than sample size.**

**Key insight from personality NLP research:**

> "Text should contain psychologically meaningful information (statements in the first person about attitudes, values, behaviors, or tendencies)" for best results. Otherwise, statistical confidence will be low.
> — [Sentino Personality API](https://sentino.org/api/)

**What works for personality/values detection:**
1. **First-person statements** about attitudes, values, behaviors
2. **Dialogue/quotes** from characters expressing their worldview
3. **Motivational text** explaining WHY someone acts a certain way
4. **Affective language** with emotional/philosophical content

**What may cluster by TOPIC instead of personality:**
1. Factual wiki descriptions ("The Iron Warriors specialize in siege warfare")
2. Third-person battle reports ("The legion destroyed the fortress")
3. Technical/tactical information
4. Pure lore summaries

**This is a problem for your current sources:**
- Lexicanum/Fandom wikis → Mostly factual, third-person descriptions
- Reddit r/40klore → Mixed - some is philosophical discussion, some is just lore facts

---

## Recommended Data Strategy

### High-Value Text Types (prioritize these):
1. **Character quotes from novels** - Direct speech expressing values
   - "We are the stone upon which the galaxy will break" (Imperial Fist mentality)
   - "We are not their equals. We are better" (Emperor's Children arrogance)

2. **Internal monologue/narration** - First-person thoughts from legion members

3. **Philosophical discussions** - Reddit posts analyzing "why" a legion thinks a certain way
   - "Why do Iron Warriors resent the Imperial Fists?"
   - "What drives Salamanders' compassion?"

4. **Roleplay/fan fiction** - Text written "as" a legion member

5. **Values-explicit passages** - Any text describing motivations, beliefs, emotional responses

### Lower-Value Text Types (still useful but dilutes signal):
1. Battle descriptions
2. Organizational structure
3. Equipment/tactics information
4. Historical timelines
5. Pure factual lore

---

## Revised Recommendations for Phase 1

### Data Quantity:
- **Target:** 100+ chunks per legion (400+ total minimum)
- **Stretch goal:** 200+ per legion if sources allow

### Data Quality - Curation Strategy:
For each chunk, ask: "Does this text reveal HOW this legion thinks/feels, or just WHAT they do?"

**Include:**
- Quotes expressing philosophy or values
- Passages with emotional/motivational content
- Text explaining the "why" behind actions
- First-person or character-perspective content

**Exclude or minimize:**
- Pure tactical/technical descriptions
- Factual timelines without philosophical context
- Equipment lists or organizational charts

### Source Priority (revised):
1. **Novel excerpts** (highest value) - Direct character voices
2. **Reddit analysis posts** (high value) - But filter for philosophical content, not just lore facts
3. **Wiki "personality/culture" sections** (medium value) - Better than battle history
4. **Wiki general articles** (lower value) - Use sparingly, mainly for character quotes embedded in articles

---

## Automation Strategy for Content Filtering

**Goal:** Automatically identify "values-rich" vs "topic-only" text without manual curation.

### Approach 1: Linguistic Marker Filtering (Fast, Free)

Research shows subjectivity can be detected via linguistic markers ([Sentiment Analysis Handbook](https://www.cs.uic.edu/~liub/FBS/NLP-handbook-sentiment-analysis.pdf)):

**High-signal markers for values/personality content:**
- First-person pronouns: `I, we, my, our, us`
- Opinion/values adjectives: `honorable, bitter, proud, weak, glorious, despise`
- Modal verbs/hedges: `believe, think, must, should, deserve`
- Emotional intensifiers: `always, never, truly, absolutely`
- Philosophical language: `because, therefore, meaning, purpose, duty`

**Implementation:**
```python
# Simple scoring function
def values_score(text):
    first_person = count_matches(text, ['I ', ' we ', ' my ', ' our '])
    opinion_words = count_matches(text, ['believe', 'honor', 'hate', 'proud', ...])
    return first_person * 2 + opinion_words
```

**Filter:** Keep chunks above a threshold score.

### Approach 2: Novel Extraction (Requires Speaker Attribution)

**Complication:** HH novels contain multiple legions and both loyalist/traitor content in the same book. Can't just extract all dialogue blindly.

**Solution: Two-pronged extraction**

**A) POV Chapter Extraction (Simpler)**
- Identify chapters with clear single-character perspective
- Attribute all narration/internal monologue to that character
- Character → Legion mapping gives us the label

**B) Dialogue Extraction with LLM Speaker ID**
- Extract dialogue blocks (conversations between characters)
- Use cheap LLM to identify speaker per line:

```
Given this dialogue excerpt, identify who speaks each line:

[Text with "said Fulgrim", "the Primarch replied", etc.]

Output:
1. "We are perfection incarnate" - Fulgrim (Emperor's Children)
2. "Strength is earned through labor" - Ferrus Manus (Iron Hands)
```

**Era Filtering:**
- Focus on Great Crusade-era content (pre-corruption values)
- Tag timeline: great_crusade / heresy / post_heresy
- For PoC: Use only great_crusade content to get cleaner signal

**Character → Legion Reference:**
- Need a mapping table: Character name → Legion → Alignment (loyalist/traitor)
- Example: Saul Tarvitz → Emperor's Children → Loyalist
- Example: Fulgrim (pre-Isstvan) → Emperor's Children → Great Crusade

### Approach 3: LLM Classification (Most Accurate, Costs Money)

Use a cheap LLM (Claude Haiku or GPT-3.5-turbo) to classify chunks:

```
Classify this text as either:
A) VALUES - reveals personality, beliefs, motivations, emotions, philosophy
B) FACTUAL - describes events, tactics, history, equipment without personality insight

Text: "{chunk}"

Answer (A or B):
```

**Cost estimate:** ~$0.001-0.002 per chunk with Haiku
For 1000 chunks: ~$1-2 total

### Recommended Hybrid Pipeline

1. **Novels:** Extract quoted dialogue directly (Approach 2)
2. **Wiki/Reddit:** Score with linguistic markers (Approach 1), keep top 60-70%
3. **Optional validation:** Sample 50 chunks, verify with LLM classification (Approach 3)

This minimizes cost while maximizing quality signal.

---

## Resolved Questions

1. ✅ **Novel access:** User has novels - will be primary source
2. ✅ **Curation approach:** Automate with hybrid pipeline above
3. **Chunk labeling:** Recommend YES - tag chunks with source type (novel_quote, novel_narration, wiki, reddit) for post-hoc analysis

---

## Updated Recommendations Summary

| Factor | Original Plan | Revised |
|--------|---------------|---------|
| **Samples per legion** | 20-50 | 100+ minimum, 200+ ideal |
| **Total samples** | 80-200 | 400+ minimum |
| **Primary source** | Wikis + Reddit | Novels (character quotes/dialogue) |
| **Curation** | Manual | Automated via linguistic markers + LLM speaker ID |
| **Metadata** | Basic | legion, character, era, chunk_type, source_book |
| **Era scope** | Not specified | Great Crusade (pre-corruption) for PoC |
| **Speaker attribution** | Not addressed | POV chapters + LLM-assisted dialogue parsing |

---

## Next Steps for Phase 1 Implementation

1. **Research best novels per legion** (TODO - not yet done)
   - User has access to ALL Horus Heresy novels + others
   - Need to identify which books feature most character dialogue/perspective for each legion
   - Iron Warriors, Imperial Fists, Emperor's Children, Salamanders
   - Prioritize books with clear POV chapters and Great Crusade-era content

2. **Build character reference mapping** (NEW)
   - Create database: Character → Legion → Alignment → Era
   - Start with major named characters from target legions
   - Examples:
     - Perturabo → Iron Warriors → Traitor → Great Crusade/Heresy
     - Rogal Dorn → Imperial Fists → Loyalist → Great Crusade/Heresy
     - Fulgrim → Emperor's Children → Traitor → Great Crusade/Heresy
     - Vulkan → Salamanders → Loyalist → Great Crusade/Heresy
     - Saul Tarvitz → Emperor's Children → Loyalist → Great Crusade
   - This enables filtering by era and proper attribution

3. **Set up novel extraction pipeline**
   - **POV chapters:** Identify and extract narration/monologue, attribute to POV character
   - **Dialogue:** Extract conversations, use LLM to identify speaker per line
   - **Era filter:** Tag content as great_crusade / heresy / post_heresy
   - Tag each chunk with: legion, character, source_book, chunk_type, era

4. **Set up wiki/Reddit pipeline**
   - Focus on "personality" and "culture" wiki sections
   - Filter Reddit posts through linguistic marker scoring
   - Tag each chunk with: legion, source_url, chunk_type, values_score

5. **Build chunk storage**
   - JSON or SQLite with metadata fields
   - Track: text, legion, character, source_type, source_book, chunk_type, era, values_score
   - Enable filtering by: legion, era (great_crusade only for PoC), chunk_type

6. **Validation checkpoint**
   - After collecting ~50 chunks per legion, do a quick visual sanity check
   - Ensure mix of high-quality content, not all factual descriptions

---

## Risk Mitigation

**Risk:** Even with filtering, embeddings still cluster by topic.
**Mitigation:** The hybrid source approach (novels + filtered wiki/Reddit) gives us multiple content types. If topic dominates, we can isolate novel quotes only and re-test.

**Risk:** Not enough novel content for all 4 legions.
**Mitigation:** Some legions have more novels than others. Prioritize legions with strong novel coverage. If one legion is data-poor, consider swapping it.

---

## Sources

- [UMAP Clustering Documentation](https://umap-learn.readthedocs.io/en/latest/clustering.html)
- [BERTopic Best Practices](https://maartengr.github.io/BERTopic/getting_started/best_practices/best_practices.html)
- [Text Clustering with LLM Embeddings (arXiv 2024)](https://arxiv.org/html/2403.15112v1)
- [Sentino Personality API](https://sentino.org/api/)
- [Text-based Personality Prediction Research](https://journalofbigdata.springeropen.com/articles/10.1186/s40537-021-00459-1)
- [Semantic Embeddings in Psychology](https://www.nature.com/articles/s41562-024-02089-y)
- [Subjectivity Classification in NLP](https://www.cs.uic.edu/~liub/FBS/NLP-handbook-sentiment-analysis.pdf)
- [LLM Prompt Classification Guide](https://www.promptingguide.ai/prompts/classification/sentiment)
