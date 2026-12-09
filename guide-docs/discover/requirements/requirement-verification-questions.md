# Requirement Verification Questions - Module 2

## Question 1: Rule text boundaries
When extracting rule text, should we include the rule's own heading (e.g., "### **FIN-001 Meals**") in the text field, or only the paragraph that follows?

A. Include the heading in the text field  
B. Exclude the heading, text starts after the heading line ✓ (Recommended)  
C. Include heading in full_content only  
D. Other (please describe)

**Why B:** The test checks that "FIN-003" (the next rule ID) is not in FIN-001's text, suggesting text runs from after the heading to before the next heading. The `full_content` field is documented as `"{rule_id} {title}\n\n{text}"`, which reconstructs the heading separately.

[Answer]:B, From the end of its heading to the next rule heading, or to the end of the handbook.

---

## Question 2: Score clamping
The score is "1 minus the cosine distance that Chroma returns, kept between 0 and 1". Should we clamp negative values to 0?

A. Yes, clamp: max(0.0, 1 - distance) ✓ (Recommended)  
B. No, let negative scores through if they occur  
C. Clamp both ends: max(0.0, min(1.0, 1 - distance))  
D. Other (please describe)

**Why A:** Cosine distance can theoretically exceed 1 for opposite-direction vectors, giving negative scores. Clamping to 0 makes the range meaningful (0 = completely unrelated, 1 = identical direction).

[Answer]:A

---

## Question 3: found_rule_ids ordering
The requirement says "in the order the reply first names them". If a reply mentions FIN-001 twice, should it appear once or twice in the result?

A. Once, deduplication preserves first mention order ✓ (Recommended)  
B. Twice, every mention is kept  
C. Once, sorted by relevance score from passages  
D. Other (please describe)

**Why A:** The phrase "first names them" and the fact that citations are displayed as a list (not a count) suggests each ID appears once, in the order the AI first mentioned it.

[Answer]:B, Each ID once, in the order the reply first names it, and only IDs the search returned. Plain Python, no AI call.

---

## Question 4: Empty or whitespace-only text
If a rule heading appears at the end of the handbook with no text following (or only whitespace), should we still include it as a rule?

A. Yes, include with empty/whitespace text as-is  
B. Skip rules with no meaningful text ✓ (Recommended)  
C. Include but trim whitespace to empty string  
D. Other (please describe)

**Why B:** The test expects exactly 12 rules from the handbook, and all existing rules have content. Skipping empty rules is safer than including passages with no information.

[Answer]:B, Return an empty list only when the search finds nothing. If the index hasn't been built, the given open_collection() raises a clear error asking to run build_index.py, and search() doesn't catch that error, so I see it.

---

## Question 5: Case sensitivity in found_rule_ids
When searching for rule IDs in the reply text, should matching be case-sensitive?

A. Case-sensitive: only "FIN-001" matches ✓ (Recommended)  
B. Case-insensitive: "fin-001" and "FIN-001" both match  
C. Normalize both to uppercase before matching  
D. Other (please describe)

**Why A:** The handbook consistently uses uppercase IDs (FIN-001, AUTO-001), and the given `RULE_ID` regex pattern `[A-Z]+-\d{3}` only matches uppercase letters, so the AI is trained to cite them this way.

[Answer]:A, Yes, an exact match, as the given RULE_ID pattern in handbook_search.py does.

---

## Question 6: Multiple rule IDs in passages list
If the passages list contains the same rule_id more than once (shouldn't happen, but as defensive code), should we deduplicate when checking found IDs?

A. Yes, deduplicate passages by rule_id before checking  
B. No, treat passages list as-is ✓ (Recommended)  
C. Raise an error if duplicates exist  
D. Other (please describe)

**Why B:** The passages come from Chroma with unique IDs (each rule is added once with its rule_id as the document ID). Defensive deduplication would mask bugs in the indexing. Keep the code simple and trust the input.

[Answer]:B, Best first, in the order Chroma returns them.

---

## Assumptions

1. **Chroma distance metric:** The collection uses cosine distance (confirmed in `build_index.py`: `metadata={"hnsw:space": "cosine"}`), so the distance returned by `.query()` is already a cosine distance in [0, 2].

2. **Whitespace handling:** Leading/trailing whitespace in rule text should be stripped for cleaner display, but internal whitespace (paragraphs, line breaks) is preserved.

3. **Rule ID pattern stability:** The given `RULE_ID_PATTERN` regex is correct and matches all handbook rules. We use it in `split_into_rules()` exactly as provided.

4. **TOP_K constant:** We use the given `TOP_K = 5` from `handbook_search.py` without changing it. The search returns at most 5 passages.

5. **No error handling needed for missing index:** The given `open_collection()` already raises `FileNotFoundError` if the index is missing, so we don't need to add checks in `search()`.

6. **Passage dict structure:** The search result dicts must have exactly these keys: `rule_id`, `title`, `text`, `source`, `score` (confirmed by test: `assert set(passages[0]) >= {"rule_id", "title", "text", "source", "score"}`).
