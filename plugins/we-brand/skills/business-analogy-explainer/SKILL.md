---
name: business-analogy-explainer
description: Explains a business concept, metric or strategy through 3 everyday analogies with mapping tables. Use when pitching, onboarding or teaching non-experts.
disable-model-invocation: true
---

# Business Analogy Explainer

Explain a business concept, strategy, metric or decision through clear analogies from everyday life, so non-experts (clients, new hires, executives outside the field) grasp it fast.

## 1. Gather inputs
If missing, ask once in a single short message:
- The concept to explain (e.g. CAC vs LTV, product-market fit, cash runway, churn).
- The audience (e.g. founder, investor, staff, customer) and their background.
- Language and tone (default: match the user's language; friendly and plain).

If the user gives only the concept, assume a general, non-technical business audience and proceed.

## 2. Break down the concept
Before choosing an analogy, list in 3–5 bullets the core mechanics of the concept: the parts, how they relate, and what goes wrong. The analogy must map to these mechanics, not just the surface.

## 3. Write 3 analogies
Pick from different everyday domains (e.g. cooking, sports, household budget, farming, transport, local markets). Prefer domains familiar to the audience; for Indonesian audiences, local examples (warung, ojek, arisan, sawah) work well.

For each analogy give:
- **Title**: short and memorable.
- **The story**: 2–4 sentences.
- **Mapping table**: | In the analogy | In the business | for each core mechanic.
- **Where it breaks**: one sentence on the limit of the analogy.

## 4. Recommend one
State which analogy fits the stated audience best and why (one or two sentences), plus a one-line version they can say out loud in a meeting.

## Output format
1. Concept in one sentence
2. Core mechanics (bullets)
3. Analogy 1–3 (with mapping tables)
4. Recommended analogy + one-liner

## Quality checks
- Every core mechanic appears in at least one mapping table.
- No analogy relies on jargon from the concept itself.
- Each analogy states its limit, so it does not mislead.
- Avoid stereotypes and sensitive topics (religion, politics, tragedy).
