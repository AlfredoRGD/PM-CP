---
paths: ['**/domain/**']
---

You are editing the domain layer. Import nothing outside this layer and the standard library. Every new class/event/method name must exist in docs/domain/ubiquitous-language.md or be added there in this commit. Aggregates reference other aggregates by ID only. Value objects are immutable and validate in their constructor/factory. No logging, no I/O, no framework annotations, no DTOs here. If the task requires any of those, the task is wrong: HALT.
