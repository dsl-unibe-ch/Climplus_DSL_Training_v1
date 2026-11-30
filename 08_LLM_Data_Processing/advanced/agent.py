"""A simple LLM agent in Python

    python agent.py "How many hot days did Bern have each year from 2015 to 2024?"

An agent is a loop:
  1. send the conversation + a description of the tools to the LLM
  2. if the LLM asks for a tool, OUR code runs the Python function
  3. append the result to the conversation and go back to 1
  4. stop when the LLM answers without asking for a tool
"""
import inspect
import json
import os
import re
import sys
import typing
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

import tools

for folder in [Path(__file__).resolve().parent, *Path(__file__).resolve().parents]:
    if (folder / ".env").exists():
        load_dotenv(folder / ".env")
        break

MODEL = os.environ.get("AGENT_MODEL", "gpt-oss-120b")
client = OpenAI(base_url=os.environ["INFERENCE_SERVER_URL"],
                api_key=os.environ["INFERENCE_SERVER_API_KEY"], timeout=300)

SYSTEM_PROMPT = """You are a research assistant for climate scientists.
Use the tools to get data. Rules:
- Every number in your answer must come from a tool result. Never estimate or invent numbers.
- Name the data source, the location (grid cell or station) and the period you used.
- If a tool returns an error, explain it; do not retry the same call more than once.
- If the tools cannot answer the question (e.g. a plot or a calculation no tool does),
  do not guess. Write a short Python snippet in a ```python block that uses pandas and
  matplotlib on the CSV files in data/ created by the tools. The researcher will review
  and run it.
- Mention the main limitations (e.g. reanalysis grid cell vs. a station, short periods).
"""

# ------------------------------------------------------------------ tool descriptions
# The LLM never sees your Python code: only this JSON description of each function.

JSON_TYPES = {str: "string", int: "integer", float: "number", bool: "boolean"}


def json_type(hint) -> dict:
    """Convert a Python type hint to a JSON schema type."""
    if typing.get_origin(hint) is list:
        return {"type": "array", "items": json_type(typing.get_args(hint)[0])}
    return {"type": JSON_TYPES.get(hint, "string")}


def function_to_schema(fn) -> dict:
    """Turn a Python function (type hints + docstring) into an OpenAI tool description."""
    doc = inspect.getdoc(fn) or ""
    description, _, args_section = doc.partition("Args:")
    arg_docs = dict(re.findall(r"^\s*(\w+):\s*(.+)$", args_section, flags=re.M))
    properties, required = {}, []
    for name, param in inspect.signature(fn).parameters.items():
        properties[name] = {**json_type(param.annotation), "description": arg_docs.get(name, "")}
        if param.default is inspect.Parameter.empty:
            required.append(name)
    return {"type": "function", "function": {
        "name": fn.__name__,
        "description": description.strip(),
        "parameters": {"type": "object", "properties": properties, "required": required},
    }}


# ------------------------------------------------------------------ the loop

def run_tool(functions: dict, name: str, arguments: str) -> str:
    """Run the Python function the LLM asked for. Errors go back to the LLM as text."""
    if name not in functions:
        return f"ERROR: there is no tool called {name!r}. Available: {list(functions)}"
    try:
        return str(functions[name](**json.loads(arguments)))
    except Exception as e:
        return f"ERROR: {type(e).__name__}: {e}"


def run_agent(question: str, tool_list=tools.CORE_TOOLS, max_steps: int = 12,
              verbose: bool = True) -> str:
    """Run an LLM agent with the given question and tools, returning the final answer."""
    functions = {fn.__name__: fn for fn in tool_list}
    schemas = [function_to_schema(fn) for fn in tool_list]
    messages = [{"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": question}]

    for step in range(1, max_steps + 1):
        response = client.chat.completions.create(model=MODEL, messages=messages, tools=schemas)
        message = response.choices[0].message

        if not message.tool_calls:                 # no tool requested: this is the answer
            run_agent.messages = messages + [{"role": "assistant", "content": message.content}]
            return message.content

        messages.append({"role": "assistant", "content": message.content or "",
                         "tool_calls": [c.model_dump() for c in message.tool_calls]})
        for call in message.tool_calls:
            result = run_tool(functions, call.function.name, call.function.arguments)
            if verbose:
                print(f"[step {step}] {call.function.name}({call.function.arguments})")
                print(f"         -> {result[:300]}{' ...' if len(result) > 300 else ''}\n")
            messages.append({"role": "tool", "tool_call_id": call.id, "content": result[:6000]})

    run_agent.messages = messages
    return f"Stopped after {max_steps} steps without a final answer."


def extract_code(answer: str) -> str:
    """Return the Python code blocks from an agent answer (for you to review, then run)."""
    return "\n\n".join(re.findall(r"```python\n(.*?)```", answer, flags=re.S))


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "How many hot days (max >= 30 °C) did Bern have each year from 2015 to 2024?"
    print(run_agent(question))
