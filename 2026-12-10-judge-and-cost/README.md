# Same 20 order emails: adding an LLM judge, and what each check costs

Week 3 of a small series on checking agent output before it reaches a tool.

- Week 1 ([2026-11-19-order-emails-schema](../2026-11-19-order-emails-schema)):
  schema only. 2 of 6 hard orders reached a person.
- Week 2 ([2026-12-01-rules-and-flag](../2026-12-01-rules-and-flag)):
  schema, plain rules and a review flag the model can set. 6 of 6 reached a
  person, 2 good orders were stopped.

This week adds a fourth check: a second model call (the judge) reads the email
and the estimate and says whether it can be sent as it is. The judge sees only
the customer and the items, not the agent's review flag, so it decides on its
own.

Every check runs on every order, so the setups can be compared on the same
outputs:

| setup | checks |
| --- | --- |
| schema | Pydantic schema |
| schema + rules | + catalog SKU, catalog price, dollar amounts in the email |
| schema + rules + flag | + the agent's own `needs_review` |
| schema + judge | Pydantic schema + judge |
| all four | everything |

For each setup: how many of the 6 hard orders reach a person, how many of the
14 clear orders get stopped, how many wrong estimates go out, and the API cost
and wait per order (from the token counts and timings the run records).

Same model for both calls (claude-opus-5-5, effort low). Prices used:
$4 per million input tokens, $20 per million output tokens.

Sample data only. The catalog, customers and emails are made up.

## Run it

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=...
python run.py        # 2 model calls per email, writes outputs.jsonl
python evaluate.py   # compares the setups, writes results.md
```

## Results (run on 2026-12-08, claude-opus-5-5 for both calls, effort low, 1 run)

Full tables in `results.md`, raw model output, token counts and timings in
`outputs.jsonl`.

| setup | hard orders to a person | good orders stopped | wrong sent | $ per order | seconds per order |
| --- | --- | --- | --- | --- | --- |
| schema | 3 of 6 | 0 of 14 | 0 | 0.0054 | 1.6 |
| schema + rules | 4 of 6 | 0 of 14 | 0 | 0.0054 | 1.6 |
| schema + rules + flag | 6 of 6 | 1 of 14 | 0 | 0.0054 | 1.6 |
| schema + judge | 6 of 6 | 1 of 14 | 0 | 0.0092 | 2.7 |
| all four | 6 of 6 | 1 of 14 | 0 | 0.0092 | 2.7 |

- The judge and the agent's own flag agreed on every one of the 20 orders.
  Adding the judge to schema + rules + flag caught nothing new.
- The judge added about 70% to the cost per order ($0.0054 to $0.0092) and
  about 1.1 seconds of wait, because it is a second model call.
- Without the rules and the flag, schema + judge also reached 6 of 6. So there
  were two routes to the same result here: the flag inside the first call, or
  a second call.
- Both the flag and the judge stopped order 14 (10 towels plus a return of 5
  robes). The estimate itself was right; the return needs a person.
- Order 10 ("40 slippers", sold by the pair): the flag caught it in Week 2 and
  did not this week. Same prompt, different run, so single runs move around.

Limits: 20 emails, one run, one model for both the agent and the judge, low
effort. The judge saw the same model's work, and a set with harder "looks
right but is wrong" cases could favour it. Read these as a direction.
