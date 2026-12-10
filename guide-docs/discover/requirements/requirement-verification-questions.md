# Module 3b: Requirement Verification Questions

## Assumptions I'm making

1. **Staff ID pattern:** Employee IDs follow the format E followed by digits (E012, E017, etc.), case-insensitive (e012 is the same as E012).

2. **Guard scope:** The guard only checks for employee IDs in the text. It doesn't try to detect indirect references like "their claims" or "that person's expenses."

3. **Agent loop control:** The 4-call limit counts only AI calls to the model, not tool calls. So "AI call → tool call → AI call → tool call → AI call → tool call → AI call" = 4 AI calls is the max.

4. **State structure:** The LangGraph state will track the conversation (list of Gemini Content objects), the reply text, the steps, token counts, and the number of AI calls made so far.

5. **Tool failure handling:** If a tool call fails (raises an exception), the agent captures that error, passes it to the model as a function response with an error field, and continues (the model might answer anyway or try again).

6. **Empty reply at limit:** If the agent hits 4 AI calls and the last one requested tools (didn't give a text answer), the reply will be an empty string, not "I couldn't answer that."

## Questions

### Q1: What if the message contains multiple employee IDs?
**Options:**
- A. Refuse if any ID other than the asker's appears (even if the asker's ID is also there)
- B. Refuse only if all IDs are different from the asker's
- C. Refuse as soon as we find one different ID, ignore the rest
- D. Other (please describe)

**Recommended:** A
**Why:** Most secure - even mixed queries like "Compare my claims E017 with E012's" should be refused.

[Answer]:A, Refuse it if any staff ID in the message is not the asker's own.

### Q2: What if the message has the pattern E + digits but it's not about employee IDs?
**Examples:** "I have E5 error code" or "Take exit E12 on the highway"
**Options:**
- A. Refuse anyway - better safe than sorry
- B. Refuse only if it matches the exact employee ID format in employees.csv (3 digits: E012)
- C. Only refuse E followed by exactly 3 digits (E012, E001, etc.)
- D. Other (please describe)

**Recommended:** C
**Why:** E001-E999 is specific enough to avoid false positives, general enough to catch all real IDs.

[Answer]:C

### Q3: When the agent hits the 4 AI call limit mid-conversation, what reply should the user see?
**Options:**
- A. Empty string (the state's reply field, whatever it is at that moment)
- B. A generic message like "I couldn't complete that request. Please try again or contact Finance."
- C. The last partial answer the model gave (if any)
- D. Other (please describe)

**Recommended:** A
**Why:** The tests expect the reply field as-is; handler.py already falls back to "contact the Finance team" if reply is empty.

[Answer]:A

### Q4: Should the agent stop immediately when it reaches 4 AI calls, or allow 4 tool calls after the 4th AI call?
**Example:** AI call 4 asks for 2 tools. Do we call those tools and go back to the model (which would be AI call 5), or stop right after AI call 4?
**Options:**
- A. Stop right after AI call 4, don't call the tools it requested
- B. Call the tools after AI call 4, but don't go back to the model (stop after the tool step)
- C. Call the tools and make one more AI call to let the model see the results (5 AI calls total)
- D. Other (please describe)

**Recommended:** A
**Why:** "4 AI calls max" means 4 model invocations, period. The test checks `model.calls <= 4`.

[Answer]:A

### Q5: In what order should steps be recorded when both tool calls happen in one turn?
**Example:** AI asks for tools A and B. We call A, then B. Steps show:
**Options:**
- A. ["ai", "tool A", "tool B", "ai"]
- B. ["ai", "tool A", "ai", "tool B", "ai"] (one AI step per tool, as if they were separate)
- C. ["ai", "tool", "ai"] (one combined tool step)
- D. Other (please describe)

**Recommended:** A
**Why:** Tools are called in sequence, then one AI step sees all results. Matches how the system actually runs.

[Answer]:A

### Q6: If a tool call fails, should the agent continue or stop immediately?
**Options:**
- A. Stop the agent and return the error to the user
- B. Pass the error to the model as a function_response and let it decide (continue the loop)
- C. Retry the tool call once, then pass the error if it fails again
- D. Other (please describe)

**Recommended:** B
**Why:** The model might still answer from other tools' results, or explain what went wrong. `tool_reply()` already handles errors.

[Answer]:B, Tell the model. The given tool_reply() and tool_step() already handle a failed tool.
