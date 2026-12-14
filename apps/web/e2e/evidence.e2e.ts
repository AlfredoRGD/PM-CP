import { expect, test } from '@playwright/test';
import { fileURLToPath } from 'node:url';
import { SCREENS, urlOf } from './screens';

const ROOT = fileURLToPath(new URL('../../../', import.meta.url));
const EVIDENCE = `${ROOT}docs/evidence`;
const PROTOTYPE = `${ROOT}docs/prototype`;

/** REQ-UI-050: one screenshot per screen, next to the same board of the prototype. */
for (const screen of SCREENS) {
  test(`REQ-UI-050 evidence ${screen.board}`, async ({ page }) => {
    await page.goto(urlOf(screen));
    await expect(page.getByRole('heading', { name: screen.heading, level: 1 })).toBeVisible();
    await page.waitForLoadState('networkidle');
    // Demo adapters answer after a short delay; wait until no screen part is still loading.
    await expect(page.locator('[aria-busy="true"]')).toHaveCount(0);
    // No table may hide columns behind a horizontal scroll at the reference width.
    const clipped = await page.$$eval('.table-wrap', (wraps) =>
      wraps
        .filter((w) => w.scrollWidth > w.clientWidth + 1)
        .map((w) => w.querySelector('table')?.getAttribute('aria-label') ?? '?'),
    );
    expect(clipped).toEqual([]);
    await page.screenshot({ path: `${EVIDENCE}/${screen.board}.app.png`, fullPage: true });

    // The boards link the design system as ds/teams/...; the copies in docs/prototype are flat.
    await page.route('**/ds/teams/tokens.css', (r) =>
      r.fulfill({ path: `${PROTOTYPE}/tokens.css` }),
    );
    await page.route('**/ds/teams/components/bundle.css', (r) =>
      r.fulfill({ path: `${PROTOTYPE}/bundle.css` }),
    );
    await page.goto(`file://${PROTOTYPE}/${screen.board}.html`);
    await page.waitForLoadState('load');
    await page.screenshot({ path: `${EVIDENCE}/${screen.board}.prototype.png`, fullPage: true });
  });
}

/** The plans screen is empty until an operation computes a plan; capture that state too. */
test('REQ-UI-050 evidence Plan with a plan under review', async ({ page }) => {
  await page.goto('/sprint/generar?sesion=1');
  await page.getByRole('button', { name: 'Calcular plan' }).click();
  await expect(page.getByRole('heading', { name: 'Plan de cambios' })).toBeVisible();
  await page.screenshot({ path: `${EVIDENCE}/Plan.revision.app.png`, fullPage: true });
});
