# Phase 1 Verification: Autonomous Extraction Run — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to work through this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking. You are running UNATTENDED — the user is away and expects to return to success. Handle problems via the Failure Playbook (Task 4). Do not wait for user input on anything except the two explicit STOP conditions.

**Goal:** Run `src/extract.py` over the 11 real Horus Heresy epubs in `data/raw/`, verify extraction quality per book, fix parser issues that arise (TDD), and leave the repo committed/pushed with a written handoff.

**Architecture:** `extract.py` already exists and is tested (26 unit tests). This is a *verification-and-hardening* run, not new feature work: execute, inspect real output, patch the parser only where real books break it. Smallest change that fixes the observed issue wins.

**Tech Stack:** Python 3.11+, ebooklib, BeautifulSoup4 + lxml, pytest

---

## Context (read first)

- Project: embed 40K character dialogue, test if personality clusters (see `.claude/masterplan.md`). This run is the last gate on Phase 1.
- `extract.py` flow per book: read epub spine → `html_to_text` each item → find dramatis personae in **first 5 spine items only** (`find_dramatis_personae_text`, `src/extract.py:99`) → everything after DP item ≥500 chars becomes a "chapter" → writes `data/extracted/{sanitized_title}/chapter_NN.txt` → appends entry to `reference/books.json`.
- Idempotent: re-runs skip processed books unless `--force`. Per-book force: `python src/extract.py "data/raw/<file>.epub" --force`.
- `data/` is gitignored (copyrighted text — NEVER commit or weaken `.gitignore`). `reference/books.json` IS tracked (names/metadata only — fine to commit).
- **Do NOT run `src/select_characters.py`** — interactive, user is away. It is the user's first task when back.

## Hard rules

1. Any `src/` change: TDD. Failing test first in `tests/test_extract.py` using a **small synthetic fixture** that reproduces the real book's structure (never paste real book text into tests). Then minimal fix. All existing tests must stay green: `python -m pytest tests/ -v --tb=short` (37 pass baseline).
2. Commit after every green fix. Normal human commit messages. No AI attribution of any kind.
3. Timebox: max ~3 distinct fix attempts per book. Still broken → mark SKIPPED in report with diagnosis, move on. Partial success beats no result.
4. STOP conditions (leave clear note in scratchpad, end run): (a) `data/raw/` files appear DRM-protected or unreadable across **multiple** books; (b) a fix would require restructuring the pipeline (multi-file refactor). Everything else: handle autonomously.

---

### Task 1: Preflight

- [ ] **Step 1: Baseline tests**

Run: `python -m pytest tests/ -v --tb=short`
Expected: 37 passed. If imports fail: `pip install -r requirements.txt`, retry once.

- [ ] **Step 2: Confirm inputs**

Run: `Get-ChildItem data\raw\*.epub | Measure-Object` (PowerShell) or `ls data/raw/*.epub | wc -l`
Expected: 11 files.

- [ ] **Step 3: Confirm clean slate**

`reference/books.json` should be `{"books": []}` and `data/extracted/` empty (only `.gitkeep`). If stale entries exist, plan to use `--force`.

### Task 2: First extraction run

- [ ] **Step 1: Run**

Run: `python src/extract.py 2>&1 | Tee-Object -FilePath extraction_run.log`
(Log file is for your reference; it's untracked — do not commit it.)

- [ ] **Step 2: Record results table**

From the log, build this table (it goes in the final report):

| Book | Spine items | DP chars / factions | Chapters | Flags |
|------|------------|---------------------|----------|-------|

Expected healthy ranges: full novels 15–60 chapters; novellas (*Promethean Sun*, *Vulkan: Lord of Drakes*) ≥3; DP found with 10–60 characters for every mainline HH novel. *Shadows of Treachery* (anthology, 5 stories) is the wildcard — see Playbook C.

### Task 3: Per-book quality verification

For EVERY book directory in `data/extracted/`:

- [ ] **Step 1: Structural checks**

- `reference/books.json` has 11 entries, each `chapters_extracted > 0`
- No book has `dramatis_personae: {}` without an entry in the Flags column

- [ ] **Step 2: Content spot-checks (first, middle, last chapter of each book)**

Read ~40 lines of each sampled file and check:
- No raw HTML tags (`<p>`, `&nbsp;`, css junk) — would mean `html_to_text` gap
- Prose reads as story text, paragraphs separated by blank lines
- First "chapter" is actual story, not title page/copyright (front-matter ≥500 chars sneaks in when DP missing — see Playbook A/D)
- Last files: "About the Author"/Black Library ads are EXPECTED noise — count them per book in Flags, do not fix unless >3 junk files per book

- [ ] **Step 3: DP sanity**

For 3 books you know (e.g. *Fulgrim*: expect Fulgrim, Lucius, Eidolon, Tarvitz; *Praetorian of Dorn*: Dorn, Archamus; *Angel Exterminatus*: Perturabo, Fulgrim): confirm those names appear in that book's `dramatis_personae` in `books.json` with sane faction grouping.

### Task 4: Failure Playbook (apply only to observed failures)

**A. "No dramatis personae found" warning**

Diagnose: DP exists but sits past spine index 5, or heading text differs.
```python
# quick probe (run as: python -c "..." or scratch script, do not commit)
from src.extract import read_epub_items
items = read_epub_items(Path("data/raw/<book>.epub"))
for i, (name, text) in enumerate(items[:12]):
    print(i, name, repr(text[:80]))
```
Fix shape: widen the search window in `find_dramatis_personae_text` (`src/extract.py:102`, `text_items[:5]` → `[:10]`) or extend the regex for the actual heading found. TDD: add a test where DP sits at index 7; verify existing 5-item tests still pass.

**B. Crash while reading an epub (ebooklib exception, zip error, DRM)**

- One book only: wrap diagnosis — `python -c "from ebooklib import epub; epub.read_epub('data/raw/<book>.epub')"`. If file is DRM'd/corrupt → SKIP book, note in report. Then make the batch resilient: try/except around `process_epub` call in `main()` (`src/extract.py:230`) logging the error and continuing — with test.
- Multiple books → STOP condition (a).

**C. Shadows of Treachery (anthology)**

Expectations: possibly no global DP, story boundaries invisible (all stories' chapters concatenate into one book dir). Acceptable for PoC: chapters extract cleanly = PASS; record `Flags: anthology, no per-story split`. Only *The Crimson Fist* story matters from this book — locating its chapter range is a NICE-TO-HAVE: if chapter spot-checks make the boundaries obvious, note the chapter range in the report. Do NOT build multi-story splitting — that's a user decision later (YAGNI).

**D. Junk chapters (TOC/copyright/promos extracted as chapters)**

≤3 junk files per book: tolerate, note in Flags (Stage 2 dialogue regex won't fire on them anyway). >3 per book or junk-as-chapter_01 shifting everything: add a cheap filter to `extract_chapters` (`src/extract.py:116`) — e.g. skip items matching obvious boilerplate markers (`(?i)about the author|black library|warhammer 40,000 and the horus heresy`). TDD with synthetic fixture.

**E. HTML junk in chapter text**

Identify the unhandled tag/entity in the raw spine item, extend `html_to_text` (`src/extract.py:19`) or `BLOCK_TAGS` minimally. TDD.

**Anything not listed:** superpowers:systematic-debugging skill. Reproduce → isolate to smallest input → root cause → minimal fix → test → commit.

### Task 5: Re-run until stable

- [ ] After each fix: `python src/extract.py "data/raw/<affected book>.epub" --force`, re-verify that book (Task 3 checks)
- [ ] When all books PASS or are deliberately SKIPPED: full clean re-run sanity check is NOT needed (idempotent skips are fine) — just confirm `books.json` has final state for all 11

### Task 6: Wrap-up

- [ ] **Step 1: Full test suite green**

Run: `python -m pytest tests/ -v --tb=short` — all pass (37 + any added).

- [ ] **Step 2: Update scratchpad** (`.claude/scratchpad.md`)

Replace "Next Steps" section: extraction results table, fixes made (with commit hashes), books skipped + why, explicit next action for user: run `python src/select_characters.py`.

- [ ] **Step 3: Commit + push**

```bash
rm extraction_run.log    # scratch file, never commit
git add -A
git status   # MUST show no data/ files staged; if any appear, fix .gitignore handling before committing
git commit -m "verify extraction pipeline against real novels"   # adjust to actual changes
git push
```

- [ ] **Step 4: Final report**

Print the results table + fixes + skips as your final message.

---

## Success criteria

- `reference/books.json`: 11 entries (or N<11 with explicit SKIP diagnoses)
- Every PASS book: clean chapter text verified by spot-check, plausible chapter count, DP parsed (anthology exempt)
- All tests green, every fix committed, pushed; no book text in git history
- Scratchpad handoff written
