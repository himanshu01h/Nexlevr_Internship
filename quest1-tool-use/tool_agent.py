"""Quest 1: a Gemini model that can call one function (price lookup)."""
import json
import os
import sys
from pathlib import Path

from google import genai
from dotenv import load_dotenv
from google.genai import types

load_dotenv(Path(__file__).resolve().parent.parent / ".env")  
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
PRICES = json.loads((Path(__file__).parent / "prices.json").read_text())


def get_price(product: str) -> dict:
    key = product.strip().lower()
    if key in PRICES:
        return {"product": key, "price_usd": PRICES[key]}
    return {"error": f"'{product}' not found", "available": list(PRICES)}

get_price_decl = types.FunctionDeclaration(
    name="get_price",
    description="Look up the price in USD of a product from the local price list.",
    parameters=types.Schema(
        type="OBJECT",
        properties={"product": types.Schema(type="STRING", description="Product name, e.g. 'laptop'")},
        required=["product"],
    ),
)

config = types.GenerateContentConfig(
    tools=[types.Tool(function_declarations=[get_price_decl])],
    automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
)

TOOLS = {"get_price": get_price}


def run(question: str, max_steps: int = 5) -> str:
    client = genai.Client()  
    contents = [types.Content(role="user", parts=[types.Part(text=question)])]

    for step in range(1, max_steps + 1):
        response = client.models.generate_content(model=MODEL, contents=contents, config=config)

        calls = response.function_calls
        if not calls:
            return response.text

        contents.append(response.candidates[0].content)

        parts = []
        for call in calls:
            print(f"[step {step}] model requested: {call.name}({dict(call.args)})")
            result = TOOLS[call.name](**call.args)
            print(f"[step {step}] tool returned:   {result}")
            parts.append(types.Part(function_response=types.FunctionResponse(id=call.id, name=call.name, response=result)))

        contents.append(types.Content(role="user", parts=parts))

    return "Stopped: too many steps."


if __name__ == "__main__":
    q = " ".join(sys.argv[1:]) or "How much does the monitor cost, and is it cheaper than the laptop?"
    print("Q:", q)
    print("A:", run(q))
