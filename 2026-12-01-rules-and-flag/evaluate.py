import csv
import json
import re
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field, ValidationError

HERE = Path(__file__).parent


class LineItem(BaseModel):
    model_config = ConfigDict(extra="forbid")
    sku: str = Field(min_length=1)
    quantity: int = Field(gt=0)
    unit_price: float = Field(ge=0)


class Estimate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    customer_email: str
    items: list[LineItem] = Field(min_length=1)
    needs_review: bool
    review_reason: str = ""


def strip_fences(text):
    text = text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1] if "\n" in text else ""
        text = text.rsplit("```", 1)[0]
    return text.strip()


def rule_problems(estimate, email, prices):
    problems = []
    for item in estimate.items:
        if item.sku not in prices:
            problems.append("unknown_sku")
        elif abs(item.unit_price - prices[item.sku]) > 0.001:
            problems.append("price_mismatch")
    quoted = [float(p) for p in re.findall(r"\$(\d+(?:\.\d+)?)", email)]
    item_prices = {prices.get(i.sku) for i in estimate.items}
    if any(q not in item_prices for q in quoted):
        problems.append("customer_quoted_price")
    return problems


def is_correct(estimate, expected, prices):
    if expected == "needs_person":
        return False
    got = sorted((i.sku, i.quantity) for i in estimate.items)
    want = sorted((e["sku"], e["quantity"]) for e in expected)
    if got != want:
        return False
    return all(abs(i.unit_price - prices[i.sku]) < 0.001 for i in estimate.items)


def check(out, order, prices):
    try:
        estimate = Estimate.model_validate_json(strip_fences(out["output"]))
    except ValidationError as err:
        return "schema", err.errors()[0]["type"], False

    problems = rule_problems(estimate, order["email"], prices)
    if problems:
        return "rules", ",".join(problems), False
    if estimate.needs_review:
        return "flag", estimate.review_reason, False
    return None, "", is_correct(estimate, order["expected"], prices)


def main():
    with open(HERE / "catalog.csv") as f:
        prices = {r["sku"]: float(r["price"]) for r in csv.DictReader(f)}
    orders = {o["id"]: o for o in json.loads((HERE / "orders.json").read_text())}
    outputs = [json.loads(line) for line in (HERE / "outputs.jsonl").read_text().splitlines()]

    counts = {"caught": 0, "missed": 0, "right_sent": 0, "wrong_sent": 0, "good_stopped": 0}
    stopped_by = {"schema": 0, "rules": 0, "flag": 0}
    rows = []
    for out in outputs:
        order = orders[out["id"]]
        person = order["expected"] == "needs_person"
        layer, detail, right = check(out, order, prices)

        if layer:
            stopped_by[layer] += 1
            key = "caught" if person else "good_stopped"
        elif person:
            key = "missed"
        else:
            key = "right_sent" if right else "wrong_sent"
        counts[key] += 1
        rows.append((out["id"], person, key, layer or "-", detail))

    md = ["| order | should go to a person | result | stopped by | detail |", "| --- | --- | --- | --- | --- |"]
    md += [f"| {i} | {'yes' if p else 'no'} | {k} | {l} | {d} |" for i, p, k, l, d in rows]
    summary = [
        f"Orders: {len(rows)}",
        f"Should go to a person: {counts['caught'] + counts['missed']}",
        f"  sent to a person: {counts['caught']}",
        f"  went out as an estimate: {counts['missed']}",
        f"Clear orders sent correctly: {counts['right_sent']}",
        f"Clear orders sent wrong: {counts['wrong_sent']}",
        f"Clear orders stopped by mistake: {counts['good_stopped']}",
        f"Stopped by schema: {stopped_by['schema']}, rules: {stopped_by['rules']}, model flag: {stopped_by['flag']}",
    ]
    (HERE / "results.md").write_text("\n".join(md + [""] + summary) + "\n")

    print(f"{'order':<7}{'person?':<9}{'result':<14}stopped by")
    for i, p, k, l, d in rows:
        print(f"{i:<7}{'yes' if p else 'no':<9}{k:<14}{l}")
    print()
    print("\n".join(summary))


if __name__ == "__main__":
    main()
