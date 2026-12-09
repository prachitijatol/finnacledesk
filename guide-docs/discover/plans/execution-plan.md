# Execution Plan - Module 2: RAG over the handbook

## Files to change

### 1. `build_index.py` - split_into_rules()
**Change:** Implement the `split_into_rules()` function to parse handbook text into rule passages.

**Why first:** The index build depends on this function. Once it's working, we can build the index and test the full pipeline.

**What it does:** Uses the given `RULE_ID_PATTERN` regex to find each rule heading, extracts rule_id and title from the regex groups, and extracts text from after the heading to before the next heading (or EOF). Returns a list of dicts with `rule_id`, `title`, `text`, and `full_content` fields.

---

### 2. `handbook_search.py` - search()
**Change:** Implement the `search()` function to find relevant passages using vector similarity.

**Why second:** This needs the index to exist (from step 1) to test properly, though unit tests will use a fake index.

**What it does:** Calls `embed_question()` to vectorize the question, calls `open_collection()` to get the Chroma collection, queries for TOP_K results, and builds passage dicts with rule_id, title, text, source (from metadata) and score (1 - distance, clamped to [0, 1]).

---

### 3. `handbook_search.py` - found_rule_ids()
**Change:** Implement the `found_rule_ids()` function to filter cited rule IDs.

**Why third:** This is pure Python string processing with no dependencies on the other functions. It can be written and tested independently.

**What it does:** Uses the given `RULE_ID` regex to find all rule IDs in the reply text, builds a set of rule_ids from the passages list, filters the reply's IDs to keep only those found by search, and deduplicates while preserving first-mention order.

---

## Tests to write

**No new test files needed.** All requirements are covered by the locked `tests/test_module2.py`. The success criteria include end-to-end tests via `ask.py` commands.

---

## What we will NOT do

1. **No changes to given components:** Download, embedding, storing, `open_collection()`, `embed_question()`, `handler.py`, `main.py`, `ui/`, and `tests/test_module2.py` remain unchanged.

2. **No new dependencies:** Keep `chromadb==1.5.9` and all other pinned versions.

3. **No error handling in search():** The given `open_collection()` already raises `FileNotFoundError` for missing index; `handler.py` already catches exceptions gracefully.

4. **No optimization or caching:** Simple, correct implementations only. Performance is not a requirement for this module.

5. **No configuration options:** Use the given constants (`TOP_K`, `RULE_ID_PATTERN`, `RULE_ID`) exactly as provided.
