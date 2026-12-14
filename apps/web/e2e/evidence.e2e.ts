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
