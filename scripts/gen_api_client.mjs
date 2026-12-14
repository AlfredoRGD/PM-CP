// Regenerates apps/web/src/app/api-client/types.generated.ts from docs/api/openapi.json.
// Run with `pnpm api:client`. Needs Node >= 22.18 (built-in type stripping).
import { readFileSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { generateClient } from '../apps/web/src/app/api-client/generate.ts';

const root = resolve(import.meta.dirname, '..');
const doc = JSON.parse(readFileSync(resolve(root, 'docs/api/openapi.json'), 'utf8'));
writeFileSync(resolve(root, 'apps/web/src/app/api-client/types.generated.ts'), generateClient(doc));
