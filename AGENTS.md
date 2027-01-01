# AGENTS.md

> Audience: LLM coding agents and evaluation harnesses. Purpose: exact reading order, repo-specific boundaries, and verification commands. Human tutorials live in `human/` and are not rules.

## Repository map

- `agent/capabilities/`: capability specs (when to act, when to ask, hard limits).
- `agent/protocols/`: IO schema and error/fallback contracts.
- `agent/evals/basic-checks.jsonl`: checkable self-test cases.
- `examples/`: minimal runnable references.
- `human/`: human-facing concepts and tutorials (skip unless editing docs).

## Reading order

1. `agent/protocols/io-schema.md` before producing structured outputs.
2. `agent/capabilities/reasoning.md`, then the matching capability file.
3. `agent/protocols/error-handling.md` if a tool call fails or input is ambiguous.
4. `agent/evals/basic-checks.jsonl` to self-check when applicable.

## Repo-specific rules

- Separate deterministic execution (scripts, tests) from model reasoning.
- Do not mix verbose human-oriented analogies into `agent/` specs.
- Keep `human/` paragraphs short; move deep detail into `<details>` blocks.
- Keep `agent/` rules concise, imperative, and free of filler prose.
- After editing docs, run `python -X utf8 tools/build_index.py`, `python -X utf8 tools/repo_hygiene_check.py`, and `python -X utf8 tools/validate_platform.py`.
