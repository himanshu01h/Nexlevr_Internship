# Quest 1: Your first tool-using AI (Gemini)
A script where Gemini calls one function, `get_price(product)`, which reads `prices.json`.

## Run
```bash
pip install -r ../requirements.txt
export GEMINI_API_KEY=your_key
python tool_agent.py "How much is the keyboard?"
```

## The tool-use loop, step by step
1. **Define the tool.** `get_price` is a normal Python function that looks up a price in `prices.json`.
2. **Describe the tool.** A `FunctionDeclaration` gives Gemini the name, purpose and parameters. The model never sees our code, only this description.
3. **Send the question + tool schema** to Gemini with `generate_content`.
4. **Gemini decides.** It either answers directly or returns a `function_call` (e.g. `get_price(product="monitor")`). The model does **not** run anything itself.
5. **We execute the function** in our own code with the arguments Gemini chose.
6. **Return the result** to Gemini as a `function_response` message.
7. **Loop.** Gemini reads the result and writes the final answer (or requests another tool call, e.g. a second product for a comparison). The loop ends when no function call is returned.

Automatic function calling is disabled on purpose so each step is explicit and printed.