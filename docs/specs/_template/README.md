# Specs

One folder per feature: `docs/specs/<feature>/{spec.md,plan.md,tasks.md}`. Copy from `_template/`.

Lifecycle: spec `draft` → `clarifying` (agent asks, human answers in §8) → `approved` (human sets `approved_by`) → plan (+ADRs) → tasks → analyze → implement (HARNESS gates) → `superseded` when replaced.

Agents may: create spec/plan/tasks drafts, append to spec §9, update task `status:`, append the analyze report. Agents may not: set `approved_by`, edit §4 of an approved spec, delete tasks.
