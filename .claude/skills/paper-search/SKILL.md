---
name: paper-search
description: Use when you need academic references to support method choices or paper writing. Searches via OpenAlex API. On-demand auxiliary skill.
---

# Paper Search

Find real, verifiable academic papers. Never fabricate citations.

Search via OpenAlex: `https://api.openalex.org/works?search=<query>`

## Rules

- Every returned reference must have a DOI or accessible URL
- Output in BibTeX format
- Save found papers to `workspace/papers/` when possible
- If a paper can't be verified, flag it — don't include it

## Red Flag

"According to [Author, Year]..." without a DOI or file in `workspace/papers/` → fabricated citation → blocks G6.
