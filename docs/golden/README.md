# Golden cases

Shared expected results for the console's rules (REQ-API-004). The TypeScript domain is checked against them by `apps/web/src/test/golden/*.test.ts`; the Python core will load the same files. A change to a rule's result is a change to these files, reviewed like a spec change.

| File                    | Rule                                                  |
| ----------------------- | ----------------------------------------------------- |
| `capacity.json`         | Capacity per person and team (REQ-SPR-001)            |
| `compose.json`          | Sprint composition against free hours (REQ-SPR-002)   |
| `estimate.json`         | Task estimate from similar closed tasks (REQ-UI-023)  |
| `state-comparison.json` | State comparison through the dictionary (REQ-JIR-001) |
| `delivery-check.json`   | Delivery item check (ready, in progress, no relation) |
