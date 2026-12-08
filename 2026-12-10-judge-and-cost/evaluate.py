import csv
import json
import re
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field, ValidationError

HERE = Path(__file__).parent
PRICE_IN, PRICE_OUT = 4.00, 20.00  # claude-opus-5-5, $ per million tokens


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


def cost(call):
    return (call["input_tokens"] * PRICE_IN + call["output_tokens"] * PRICE_OUT) / 1_000_000


def rules_fire(estimate, email, prices):
    for item in estimate.items:
        if item.sku not in prices or abs(item.unit_price - prices[item.sku]) > 0.001:
            return True
    quoted = [float(p) for p in re.findall(r"\$(\d+(?:\.\d+)?)", email)]
    item_prices = {prices.get(i.sku) for i in estimate.items}
    return any(q not in item_prices for q in quoted)


def is_correct(estimate, expected, prices):
    if expected == "needs_person":
        return False
    got = sorted((i.sku, i.quantity) for i in estimate.items)
    want = sorted((e["sku"], e["quantity"]) for e in expected)
    return got == want and all(abs(i.unit_price - prices[i.sku]) < 0.001 for i in estimate.items)


def judge_says_no(text):
    try:
        return not json.loads(strip_fences(text))["send"]
    except (json.JSONDecodeError, KeyError, TypeError):
        return True


SETUPS = {
    "schema": ["schema"],
    "schema + rules": ["schema", "rules"],
    "schema + rules + flag": ["schema", "rules", "flag"],
    "schema + judge": ["schema", "judge"],
    "all four": ["schema", "rules", "flag", "judge"],
}


def main():
    with open(HERE / "catalog.csv") as f:
        prices = {r["sku"]: float(r["price"]) for r in csv.DictReader(f)}
    orders = {o["id"]: o for o in json.loads((HERE / "orders.json").read_text())}
    runs = [json.loads(line) for line in (HERE / "outputs.jsonl").read_text().splitlines()]

    checks = []
    for run in runs:
        order = orders[run["id"]]
        fired = {"schema": False, "rules": False, "flag": False, "judge": judge_says_no(run["judge"]["text"])}
        correct = False
        try:
            estimate = Estimate.model_validate_json(strip_fences(run["extract"]["text"]))
            fired["rules"] = rules_fire(estimate, order["email"], prices)
            fired["flag"] = estimate.needs_review
            correct = is_correct(estimate, order["expected"], prices)
        except ValidationError:
            fired["schema"] = True
        checks.append({
            "id": run["id"],
            "person": order["expected"] == "needs_person",
            "correct": correct,
            "fired": fired,
            "extract_cost": cost(run["extract"]),
            "judge_cost": cost(run["judge"]),
            "extract_s": run["extract"]["seconds"],
            "judge_s": run["judge"]["seconds"],
        })

    n = len(checks)
    lines = ["| setup | hard orders to a person (of 6) | good orders stopped (of 14) | wrong estimates sent | $ per order | seconds per order |",
             "| --- | --- | --- | --- | --- | --- |"]
    print(f"{'setup':<23}{'caught':<8}{'stopped':<9}{'wrong':<7}{'$/order':<9}secs")
    for name, used in SETUPS.items():
        caught = stopped = wrong = 0
        dollars = seconds = 0.0
        for c in checks:
            blocked = any(c["fired"][u] for u in used)
            if c["person"]:
                caught += blocked
            else:
                stopped += blocked
                wrong += (not blocked and not c["correct"])
            dollars += c["extract_cost"] + (c["judge_cost"] if "judge" in used else 0)
            seconds += c["extract_s"] + (c["judge_s"] if "judge" in used else 0)
        row = (name, f"{caught}/6", f"{stopped}/14", wrong, f"{dollars / n:.4f}", f"{seconds / n:.1f}")
        lines.append("| " + " | ".join(str(x) for x in row) + " |")
        print(f"{row[0]:<23}{row[1]:<8}{row[2]:<9}{row[3]:<7}{row[4]:<9}{row[5]}")

    detail = ["", "| order | should go to a person | schema | rules | flag | judge |", "| --- | --- | --- | --- | --- | --- |"]
    for c in checks:
        f = c["fired"]
        detail.append(f"| {c['id']} | {'yes' if c['person'] else 'no'} | " + " | ".join("stop" if f[k] else "" for k in ("schema", "rules", "flag", "judge")) + " |")
    (HERE / "results.md").write_text("\n".join(lines + detail) + "\n")


if __name__ == "__main__":
    main()
