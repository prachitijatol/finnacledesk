# Code Generation Plan - Module 2: RAG over the handbook

## Implementation Steps

### Step 1: Implement split_into_rules() in build_index.py
- [x] Read the handbook text and use `RULE_ID_PATTERN.finditer()` to find all rule headings
- [x] For each match, extract `rule_id` from group(1) and `title` from group(2)
- [x] Find the start position of the rule text (end of heading line) and end position (start of next heading or EOF)
- [x] Extract and strip the text content between start and end positions
- [x] Build `full_content` as `f"{rule_id} {title}\n\n{text}"`
- [x] Return list of dicts with keys: `rule_id`, `title`, `text`, `full_content`

**Why this approach:** The regex is already provided and matches the exact heading format in the handbook. Using `finditer()` gives us both the match content and positions, letting us slice the text between headings. The `full_content` format matches what the tests expect.

---

### Step 2: Implement search() in handbook_search.py
- [x] Call `embed_question(question)` to get the question vector
- [x] Call `open_collection()` to get the Chroma collection
- [x] Query the collection with `collection.query(query_embeddings=[vector], n_results=TOP_K)`
- [x] Extract results from the query response (ids, distances, metadatas)
- [x] For each result, build a passage dict with `rule_id` (from ids), `title`, `text`, `source` (from metadatas), and `score` as `max(0.0, min(1.0, 1.0 - distance))`
- [x] Return the list of passage dicts (already in best-first order from Chroma)

**Why this approach:** Chroma's `query()` method returns results already sorted by distance (best first). The metadata contains all the fields we need (`rule_id`, `title`, `text`, `source`). Converting distance to similarity (1 - distance) and clamping to [0, 1] handles edge cases like opposite-direction vectors or distance values slightly outside the normal range.

---

### Step 3: Implement found_rule_ids() in handbook_search.py
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the reply
- [x] Build a set of `found_ids` by extracting `passage["rule_id"]` from each passage
- [x] Iterate through the matched IDs in order, keeping only those in `found_ids`
- [x] Use a set to track already-seen IDs for deduplication, appending each new ID to the result list
- [x] Return the filtered, deduplicated list in first-mention order

**Why this approach:** The `RULE_ID` regex is provided and matches the ID format. Using a set for `found_ids` gives O(1) lookup. Tracking seen IDs while iterating preserves first-mention order and deduplicates in one pass.

---

## Verification Steps

### After implementation
- [x] Run `uv run pytest tests/test_module2.py` - all tests pass (live test skipped)
- [x] Run `uv run build_index.py` - confirms "Rules indexed: 12"
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` - check citations include FIN-001
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012` - check no citation for FIN-099
- [x] Run `uv run check.py` - all checks pass
