import csv
import json
import time
from pathlib import Path

import anthropic

MODEL = "claude-opus-5-5"
HERE = Path(__file__).parent

EXTRACT_PROMPT = """You turn customer order emails into estimates for a hotel supply company.
Use only SKUs from the catalog below, with their catalog prices.
Reply with JSON only, no other text, in this shape:
{"customer_email": "...", "items": [{"sku": "...", "quantity": 0, "unit_price": 0.0}], "needs_review": false, "review_reason": ""}

Set needs_review to true, and say why in review_reason, when you can't build a
correct estimate without guessing: a missing or unclear quantity, an item that
isn't in the catalog, a price that differs from the catalog, more than one
delivery address, a reference to a past order you can't see, or anything else
a person should check. Still list the items you could match. Don't add other fields.

Catalog (sku, name, unit, price):
"""

JUDGE_PROMPT = """You check estimates before they are sent to a customer of a hotel supply company.
You get the catalog, the customer's email and the estimate an agent built from it.
Decide if the estimate can be sent exactly as it is.

Say no if any item or quantity in the email is missing, wrong or guessed, if the
customer expects a different price, if the order should be split, or if a person
has to do something before it goes out. Otherwise say yes.

Reply with JSON only: {"send": true, "reason": ""}

Catalog (sku, name, unit, price):
"""


def strip_fences(text):
    text = text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1] if "\n" in text else ""
        text = text.rsplit("```", 1)[0]
    return text.strip()


def catalog_lines():
    with open(HERE / "catalog.csv") as f:
        rows = list(csv.DictReader(f))
    return "\n".join(f"{r['sku']}, {r['name']}, {r['unit']}, {r['price']}" for r in rows)


def ask(client, system, content):
    start = time.perf_counter()
    response = client.beta.messages.create(
        model=MODEL,
        max_tokens=2000,
        system=system,
        output_config={"effort": "low"},
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        messages=[{"role": "user", "content": content}],
    )
    seconds = time.perf_counter() - start
    text = "".join(b.text for b in response.content if b.type == "text")
    return {
        "text": text,
        "model": response.model,
        "stop_reason": response.stop_reason,
        "input_tokens": response.usage.input_tokens,
        "output_tokens": response.usage.output_tokens,
        "seconds": round(seconds, 2),
    }


def main():
    catalog = catalog_lines()
    orders = json.loads((HERE / "orders.json").read_text())
    client = anthropic.Anthropic()

    with open(HERE / "outputs.jsonl", "w") as out:
        for order in orders:
            email = f"From: {order['from']}\n\n{order['email']}"
            extract = ask(client, EXTRACT_PROMPT + catalog, email)

            try:
                estimate = json.loads(strip_fences(extract["text"]))
                shown = json.dumps({"customer_email": estimate.get("customer_email"), "items": estimate.get("items")})
            except json.JSONDecodeError:
                shown = extract["text"]
            judge = ask(client, JUDGE_PROMPT + catalog, f"Email:\n{email}\n\nEstimate:\n{shown}")

            out.write(json.dumps({"id": order["id"], "extract": extract, "judge": judge}) + "\n")
            print(f"order {order['id']}: extract {extract['stop_reason']}, judge {judge['stop_reason']}")


if __name__ == "__main__":
    main()
