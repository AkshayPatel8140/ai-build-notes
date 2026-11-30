# Same 20 order emails, now with rules and a review flag

Week 2 of a small series on checking agent output before it reaches a tool.
Week 1 ([2026-11-19-order-emails-schema](../2026-11-19-order-emails-schema))
ran 20 messy order emails through an agent and a schema check. Of the 6 that
should go to a person, the schema stopped 2. On 3 of them the model wrote a
"confirm before sending" note, and the schema threw it away.

This week, same catalog and same 20 emails, three changes:

1. **A review flag.** The agent can now set `needs_review` with a reason,
   instead of guessing.
2. **A stricter schema.** Unknown fields are rejected (`extra="forbid"`), so a
   note the model adds on its own can't vanish quietly.
3. **Plain rules**, after the schema:
   - every SKU must be in the catalog,
   - every price must match the catalog,
   - if the customer wrote a dollar amount that isn't the catalog price of an
     item on the estimate, a person should look.

An order goes to a person if any of these stop it. "Stopped by" in the results
is the first check that stopped it (schema, then rules, then the flag).

Sample data only. The catalog, customers and emails are made up.

## Run it

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=...
python extract.py    # calls the model once per email, writes outputs.jsonl
python evaluate.py   # schema + rules + flag, writes results.md
```

## Results (run on 2026-11-30, claude-opus-5-5, effort low, 1 run)

Full table in `results.md`, raw model output in `outputs.jsonl`.

| | Week 1 (schema only) | Week 2 (schema + rules + flag) |
| --- | --- | --- |
| Hard orders that reached a person | 2 of 6 | 6 of 6 |
| Clear orders sent correctly | 14 of 14 | 12 of 14 |
| Clear orders stopped | 0 | 2 |
| Clear orders sent wrong | 0 | 0 |

- First check that stopped each hard order: schema 3 (6, 7, 19), rules 1 (17),
  flag 2 (8, 15).
- The model set `needs_review` on all 6 hard orders, so the flag alone would
  have caught every one. The plain rules caught 1 (the customer-quoted price).
- In Week 1, orders 15 (two addresses) and 17 ($2 quote) came out as clean
  estimates. With a way to flag, the model flagged both.
- The 2 clear orders that were stopped, both by the flag:
  - order 10: "40 slippers" when slippers are sold by the pair. The model asked
    whether that meant 40 pairs or 20. That's a real ambiguity the answer key
    missed.
  - order 14: the estimate was right, but the email also returns 5 robes and
    mentions "this week's delivery", which the model can't see.

Limits: 20 emails, one model, one run, low effort. Small numbers; read them as
a direction, not a rate.

Next: an LLM judge, and what each check costs.
