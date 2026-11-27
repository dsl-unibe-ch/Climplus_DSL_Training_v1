

import base64
import base64
from pathlib import Path
import re
import time
import datetime

LOG_PATH = Path("llm_log.jsonl")

def _image_to_data_url(path):
    """Convert an image file to a data URL for embedding in prompts.
    Args:
        path (str or Path): Path to the image file.
    Returns:
        str: Data URL of the image.
    """
    b64 = base64.b64encode(Path(path).read_bytes()).decode()
    return f"data:image/png;base64,{b64}"

def ask(prompt, modelsystem=None, temperature=0.0, max_tokens=6000,
        images=None, json_schema=None, reasoning_effort="low"):
    """Ask a question to the LLM with optional images and JSON schema.

    Args:
        prompt (str): The question or prompt to ask.
        system (str, optional): System message for the LLM.
        model (str, optional): Model to use.
        temperature (float, optional): Sampling temperature.
        max_tokens (int, optional): Maximum tokens for the response.
        images (list, optional): List of image file paths to include.
        json_schema (dict, optional): JSON schema for structured response.
        reasoning_effort (str, optional): Reasoning effort level ("low", "medium", "high").

    Returns:
        str: The LLM's response.
    """
    messages = [{"role": "system", "content": system}] if system else []
    if images:
        content = [{"type": "text", "text": prompt}] + [
            {"type": "image_url", "image_url": {"url": _image_to_data_url(p)}} for p in images]
    else:
        content = prompt
    messages.append({"role": "user", "content": content})

    base = dict(model=model, messages=messages, temperature=temperature, max_tokens=max_tokens)
    if model == TEXT_MODEL and reasoning_effort:
        base["reasoning_effort"] = reasoning_effort   # gpt-oss: "low" | "medium" | "high"

    formats = []
    if json_schema is not None:
        formats += [{"type": "json_schema", "json_schema": {"name": "answer", "schema": json_schema}},
                    {"type": "json_object"}]
    formats.append(None)

    t0, resp, last_err = time.time(), None, None
    for fmt in formats:
        kwargs = dict(base, **({"response_format": fmt} if fmt else {}))
        try:
            resp = client.chat.completions.create(**kwargs); break
        except BadRequestError as e:
            last_err = e
            if "reasoning_effort" in kwargs:          # some backends reject this parameter
                kwargs.pop("reasoning_effort"); base.pop("reasoning_effort", None)
                try:
                    resp = client.chat.completions.create(**kwargs); break
                except BadRequestError as e2:
                    last_err = e2
    if resp is None:
        raise last_err

    text = resp.choices[0].message.content
    elapsed = time.time() - t0
    usage = resp.usage.model_dump() if resp.usage else {}
    with LOG_PATH.open("a") as f:
        f.write(json.dumps({"time": datetime.datetime.now().isoformat(), "model": model,
                            "temperature": temperature, "reasoning_effort": base.get("reasoning_effort"),
                            "system": system, "prompt": prompt, "images": [str(p) for p in images or []],
                            "response": text, "usage": usage, "elapsed_s": round(elapsed, 2)}) + "\n")
    ask.last = {"elapsed_s": round(elapsed, 2), "usage": usage}
    if not text:
        raise RuntimeError(f"Empty answer (finish_reason={resp.choices[0].finish_reason}). "
                           "A reasoning model may have used up max_tokens while thinking: raise max_tokens.")
    return text

def parse_json(text):
    """Parse a JSON string, handling code block formatting.

    Args:
        text (str): The JSON string to parse.

    Returns:
        dict: The parsed JSON object.
    """
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip())
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        start, end = text.find("{"), text.rfind("}")
        return json.loads(text[start:end + 1])

def ask_json(prompt, schema, **kw):
    prompt = prompt + "\n\nReply with a single JSON object that matches this schema:\n" + json.dumps(schema)
    return parse_json(ask(prompt, json_schema=schema, **kw))

print(ask("Reply with exactly one word: what is the SI unit of temperature?"), ask.last)