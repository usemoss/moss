# Medicare coverage agent

A terminal chat that answers Medicare coverage questions from the official handbook, cites the page, and says so when its passages don't cover the question.

- `policy.json` holds 16 passages copied from "Medicare & You 2027", each labelled with its page and section heading. It is a small part of the handbook.
- `seed.py` creates or updates the index `moss-inference-demo-medicare`. It is safe to run again and touches no other index.
- `ask.py` streams answers through the OpenAI SDK with the index named in `X-Moss-Indexes`. The API is stateless, so it sends the whole conversation each turn.

Needs `MOSS_PROJECT_ID` and `MOSS_PROJECT_KEY` ([setup](../README.md#prerequisites)) and [uv](https://docs.astral.sh/uv/).

## Run

```bash
uv run seed.py
uv run ask.py
```

The gateway can take up to a minute to pick up a new index. Press Enter on an empty line to quit. For a single question, run `uv run ask.py "Are hearing aids covered?"`.

```text
You: Does Medicare pay for glasses after cataract surgery?
Yes, Medicare covers one pair of eyeglasses with standard frames, or one set of contact lenses, after each cataract surgery that implants an intraocular lens. After you meet the Part B deductible, you pay 20% of the Medicare-approved amount for corrective lenses, and the supplier must be enrolled in Medicare (page 44).

You: What do I pay on day 30 in a skilled nursing facility?
On day 30 of skilled nursing facility care, you pay $217 per day in 2026, after meeting the $1,736 Part A deductible for that benefit period unless you already paid it for a hospital stay in the same benefit period (page 31).

You: And after day 100?
After day 100 of a benefit period, you pay all the costs for skilled nursing facility care (page 31).

You: Are hearing aids covered?
No, Original Medicare doesn’t cover hearing aids or exams for fitting hearing aids (page 45).

You: How much is the Part B premium in 2027?
The handbook passages don’t cover the Part B premium for 2027; they list $202.90 as the standard premium in 2026 (page 23).

You: Does Medicare cover gym memberships?
The handbook passages don’t cover gym memberships.
```

The 2027 handbook prints 2026 amounts for some costs, so the prompt makes the model state the year. A vague follow-up right after a change of topic can get "the passages don't cover it" even when they do. Naming the topic again fixes that.

## Use your own policy documents

Replace `policy.json` with a list of `{ "id", "text" }` objects. Use one topic per passage, under about 1,000 characters, and start each text with its source and page so the model can cite it. Then change `INDEX` in both scripts, edit the handbook name and year rule in `INSTRUCTIONS`, and seed again.

## Source

Text excerpted from [Medicare & You 2027](https://www.medicare.gov/publications/10050-medicare-and-you.pdf), published by the Centers for Medicare & Medicaid Services (CMS). This example is not affiliated with or endorsed by CMS or Medicare. It is a demo, not coverage advice: check [Medicare.gov](https://www.medicare.gov) or call 1-800-MEDICARE.
