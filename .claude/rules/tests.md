---
paths: ['tests/**', 'test/**', '**/*.test.*', '**/*_test.*', '**/*Tests.*']
---

Tests are the executable spec. Name or tag every requirement-verifying test with its REQ ID. Never delete or rename an existing test, remove an assertion, or add skip/only/xfail/todo without an issue reference. Test through public use cases and ports; fake the ports, never the unit under test. A test that passes before the implementation exists is not verifying anything — make it fail first.
