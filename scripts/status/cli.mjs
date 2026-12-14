// `node scripts/status/cli.mjs [--check]` — writes (or verifies) docs/status/estado.html.
import { existsSync, readFileSync, readdirSync, statSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import console from 'node:console';
import process from 'node:process';
import { fileURLToPath } from 'node:url';
import { format, resolveConfig } from 'prettier';
import { buildModel } from './build.mjs';
import { renderHtml } from './render.mjs';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const OUT = join(ROOT, 'docs/status/estado.html');
const read = (rel) => readFileSync(join(ROOT, rel), 'utf8');

function testFiles(dir) {
  return readdirSync(dir).flatMap((name) => {
    const full = join(dir, name);
    if (name === 'node_modules') return [];
    if (statSync(full).isDirectory()) return testFiles(full);
    return /\.test\.tsx?$/.test(name) ? [full] : [];
  });
}

// Formatted with the repo's Prettier so `pnpm format:check` accepts the committed page.
export async function generate() {
  const html = renderHtml(
    buildModel({
      routesTs: read('apps/web/src/shared/ui/routes.ts'),
      screensTs: read('apps/web/e2e/screens.ts'),
      openapi: JSON.parse(read('docs/api/openapi.json')),
      reservedPy: read('packages/adopm_api/src/adopm_api/reserved_routes.py'),
      mapa: JSON.parse(read('docs/status/mapa.json')),
      validaciones: JSON.parse(read('docs/status/validaciones.json')),
      testSources: testFiles(join(ROOT, 'apps/web/src')).map((f) => readFileSync(f, 'utf8')),
      fileExists: (rel) => existsSync(join(ROOT, rel)),
    }),
  );
  const config = (await resolveConfig(OUT)) ?? {};
  return format(html, { ...config, parser: 'html' });
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const html = await generate();
  if (process.argv.includes('--check')) {
    const current = existsSync(OUT) ? readFileSync(OUT, 'utf8') : '';
    if (current !== html) {
      console.error('docs/status/estado.html está desactualizado: ejecuta `pnpm status`.');
      process.exit(1);
    }
  } else {
    writeFileSync(OUT, html);
    console.log(
      `Escrito ${OUT}\nÁbrelo en el navegador (doble clic o: open docs/status/estado.html).`,
    );
  }
}
