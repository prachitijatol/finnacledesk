# Requirements - Module 2: RAG over the handbook

## Goal

Enable FinnacleDesk to answer Finance questions using the company handbook instead of Gemini's general knowledge. The desk must show verifiable sources: only rule IDs that the search actually found, never made-up IDs like FIN-099.

## Functional Requirements

### FR1: Parse handbook into indexed passages
**What:** Split the handbook text into one passage per rule, extracting rule ID, title, and text content.

**How:** The `split_into_rules()` function uses the given `RULE_ID_PATTERN` regex (`### \*\*([A-Z]+-\d{3}) (.+?)\*\*`) to find each rule heading. For each match, it extracts group 1 as `rule_id` (e.g., "FIN-001") and group 2 as `title` (e.g., "Meals"). The rule's `text` runs from after the heading line to the start of the next heading (or end of file), with leading/trailing whitespace trimmed. The `full_content` field combines them as `"{rule_id} {title}\n\n{text}"` for embedding.

**Tested by:** Test `test_the_handbook_splits_into_its_12_rules` checks we get 12 rules with valid IDs. Test `test_each_rule_has_its_id_title_and_text` verifies FIN-001 has title "Meals", contains "2,500", and doesn't swallow FIN-003's text.

---

### FR2: Find relevant passages by semantic similarity
**What:** Given a question, return the TOP_K (5) most relevant handbook passages, ranked best-first by cosine similarity.

**How:** The `search()` function calls `embed_question()` to convert the question to a vector, then calls `open_collection()` to get the Chroma collection. It queries with `collection.query(query_embeddings=[vector], n_results=TOP_K)`. For each result, it builds a dict with `rule_id`, `title`, `text`, `source` (from metadata) and `score` (computed as `max(0.0, min(1.0, 1.0 - distance))` to convert cosine distance to similarity and clamp to [0, 1]).

**Tested by:** Test `test_the_closest_rule_comes_first` with fake embedder checks FIN-003 ranks first with score > 0.99. Test `test_passages_are_best_first_with_all_their_fields` verifies descending score order, scores in [0, 1], and all required fields present.

---

### FR3: Filter citations to verified sources only
**What:** From the AI's reply text, extract rule IDs that both (a) appear in the reply, and (b) were actually found by the search, in the order the reply first mentions them.

**How:** The `found_rule_ids()` function uses the given `RULE_ID` regex (`\b[A-Z]+-\d{3}\b`) to find all rule IDs mentioned in the reply. It builds a set of `found_ids` from the passages list (by extracting each passage's `rule_id`). It iterates through the matches in order, keeping only those in `found_ids`, and deduplicating so each ID appears once.

**Tested by:** Test `test_only_rule_ids_the_search_found_are_kept` checks that when passages contain FIN-001 and FIN-003, but the reply mentions FIN-099 and FIN-001, only FIN-001 is kept. Test `test_a_made_up_rule_is_never_shown_as_a_source` runs a full handler call and verifies FIN-099 (made-up) is not in citations even though the reply mentions it.

---

## Guardrails

**G1: No hallucinated sources**  
A rule ID that the search didn't find must never appear in the citations list, even if Gemini mentions it in the reply. This is enforced by `found_rule_ids()` filtering the reply's IDs against the passages' IDs.

**G2: No code changes to given components**  
The download, embedding, storing, `open_collection()`, `embed_question()`, `handler.py`, `main.py`, `ui/`, and `tests/test_module2.py` must not change. Only `split_into_rules()`, `search()`, and `found_rule_ids()` are implemented.

**G3: Keep pinned dependencies**  
`chromadb` stays at 1.5.9. No new dependencies are added.

**G4: Keys stay in .env**  
API keys are never printed, logged, or staged in git. The key check (`git diff --cached --name-only | xargs grep -lsE "AIza..."`) must find nothing before commit.

---

## How requirements are tested

1. **Unit tests:** `uv run pytest tests/test_module2.py` (all pass except the `@pytest.mark.live` test, which is skipped without RUN_LIVE=1)

2. **Index build:** `uv run build_index.py` ends with "Rules indexed: 12"

3. **End-to-end citation check:** `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001 and no made-up IDs

4. **Hallucination prevention:** `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099

5. **Code quality:** `uv run check.py` passes every line (linting and type checks)

6. **Key safety:** Key check on staged files finds nothing
