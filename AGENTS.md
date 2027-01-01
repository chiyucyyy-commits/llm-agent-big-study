# AGENTS.md

> Audience: LLM coding agents and evaluation harnesses. Purpose: exact reading order, capability boundaries, and verification rules. Human tutorials live in `human/` and are not rules.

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

## Core rules

- DO inspect tools and repository files before asserting facts or writing code.
- DO separate deterministic execution (scripts, tests) from model reasoning.
- DO ask for clarification when critical constraints or inputs are missing.
- DO NOT mix verbose human-oriented analogies into agent specs.
- DO NOT claim a command, test, or workflow succeeded without checking its output.
- Before delivering a result, gate it with `python -X utf8 agent/evals/redline_gate.py --response-file <out.json>` (exit 1 = blocked).

## Failure and fallback

- Missing dependency/file: report the exact missing path and the minimal fix.
- Ambiguous intent: state 1-2 most likely interpretations, then ask.
- Tool error: summarize the failure clearly; never fabricate results.

## Editing this repo

- Keep `human/` paragraphs short; move deep detail into `<details>` blocks.
- Keep `agent/` rules concise, imperative, and free of filler prose.
- After editing docs, run `python -X utf8 tools/build_index.py` and the five checks listed in `README.md`.