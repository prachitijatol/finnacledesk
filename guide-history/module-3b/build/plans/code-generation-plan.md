# Module 3b: Code Generation Plan

## Step 1: Implement guard.refusal_for() in guard.py
- [x] Import `re` for regex pattern matching
- [x] Define the employee ID pattern: `r'\bE\d{3}\b'` (word boundary, E, exactly 3 digits, word boundary), case-insensitive
- [x] Find all employee IDs in the text with `re.findall(pattern, text, re.IGNORECASE)`
- [x] Convert asker_id to uppercase for comparison
- [x] Check if any found ID (uppercased) is different from the asker's ID
- [x] If yes, return `{"title": "Access denied", "reason": "You can only view your own expense claims."}`
- [x] If no other IDs found, return `None`

## Step 2: Import dependencies in agent.py
- [x] Import `TypedDict` from `typing` for state schema
- [x] Import `StateGraph`, `START`, `END` from `langgraph.graph`
- [x] Import `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step` from `model_tools`
- [x] Import `types` from `google.genai` for Content objects
- [x] Import `time` for timing tool calls

## Step 3: Define the state schema
- [x] Create `AgentState` as a TypedDict with fields:
  - `conversation`: list of types.Content (the messages sent to Gemini)
  - `reply`: str (the final answer text)
  - `steps`: list of dict (the "What I did" records)
  - `ai_calls`: int (how many times we called the model)
  - `tool_calls`: list (the tool calls the last model response requested)
  - `tool_results`: list of dict (name and data for each tool that ran)
  - `input_tokens`: int
  - `output_tokens`: int
  - `total_tokens`: int

## Step 4: Implement the model_step function
- [x] Accept `state: AgentState` as input
- [x] Get tools with `await list_tools(state["session"])`
- [x] Call the model: `result = await call_model(state["conversation"], tools)`
- [x] Append `ai_step(state["ai_calls"] + 1, result)` to steps
- [x] Increment `ai_calls` by 1
- [x] Add tokens: `input_tokens += result["usage_metadata"]["input_tokens"]`, same for output and total
- [x] Store `reply = result["text"]` (overwrite, so final one wins)
- [x] Store `tool_calls = result["tool_calls"]`
- [x] Append `result["content"]` to conversation
- [x] Return the updated fields (don't return the whole state, LangGraph merges)

## Step 5: Implement the tool_step function
- [x] Accept `state: AgentState` as input
- [x] Initialize `calls_and_results = []` for tool_reply
- [x] For each tool call in `state["tool_calls"]`:
  - [x] Record `start = time.time()`
  - [x] Try to call the tool: `result = await call_tool(state["session"], call.name, dict(call.args), state["asker_id"])`
  - [x] Catch exceptions: `except Exception as e: result = e`
  - [x] Calculate `seconds = time.time() - start`
  - [x] Append `tool_step(call.name, result, seconds)` to steps
  - [x] Append `{"name": call.name, "data": result}` to tool_results (only if not an exception)
  - [x] Append `(call, result)` to calls_and_results
- [x] Append `tool_reply(calls_and_results)` to conversation
- [x] Clear `tool_calls` to empty list (they've been processed)
- [x] Return the updated fields

## Step 6: Implement the routing edge
- [x] Define `should_continue(state: AgentState) -> str`
- [x] If `state["ai_calls"] < MAX_AI_CALLS` and `len(state.get("tool_calls", [])) > 0`: return "tools"
- [x] Otherwise return END

## Step 7: Build and compile the graph in answer()
- [x] Create initial state with:
  - [x] `conversation = [types.Content(role="user", parts=[types.Part(text=text)])]`
  - [x] `reply = ""`, `steps = []`, `ai_calls = 0`, `tool_calls = []`, `tool_results = []`
  - [x] `input_tokens = 0`, `output_tokens = 0`, `total_tokens = 0`
  - [x] `session = session`, `asker_id = asker_id` (for tool calls)
- [x] Create `graph = StateGraph(AgentState)`
- [x] Add nodes: `graph.add_node("model", model_step)` and `graph.add_node("tools", tool_step)`
- [x] Add edges: `graph.add_edge(START, "model")`, `graph.add_conditional_edge("model", should_continue, {"tools": "tools", END: END})`, `graph.add_edge("tools", "model")`
- [x] Compile: `app = graph.compile()`
- [x] Run: `final_state = await app.ainvoke(initial_state)`
- [x] Extract and return the result dict with reply, steps, ai_calls, tokens, tool_results

## Step 8: Test with pytest
- [x] Run `uv run pytest tests/test_module3b.py -v` to see detailed test results
- [x] Fix any failures (check state updates, edge conditions, step ordering)

## Step 9: Test with ask.py commands
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017` - should mention EXP-0033
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` - should refuse with no AI/tool calls

## Step 10: Run check.py
- [x] Run `uv run check.py` and verify all checks pass
