import AxeBuilder from '@axe-core/playwright';
import { expect, test } from '@playwright/test';
import { SCREENS, urlOf } from './screens';

const BLOCKING = new Set(['serious', 'critical']);
/**
 * Fluent UI's focus manager (tabster) inserts invisible <i data-tabster-dummy> focus sentinels
 * that hand focus on to the real element; axe reports them as aria-hidden-focus. Only those
 * sentinels are excluded; every other element is still checked by every rule.
 */
const FOCUS_SENTINELS = '[data-tabster-dummy]';

/** REQ-UI-051: no serious or critical automatic accessibility violations on any screen. */
for (const screen of SCREENS) {
  test(`REQ-UI-051 accessibility ${screen.board}`, async ({ page }) => {
    await page.goto(urlOf(screen));
    await expect(page.getByRole('heading', { name: screen.heading, level: 1 })).toBeVisible();
    await page.waitForLoadState('networkidle');
    // Demo adapters answer after a short delay; wait until no screen part is still loading.
    await expect(page.locator('[aria-busy="true"]')).toHaveCount(0);
    const { violations } = await new AxeBuilder({ page }).exclude(FOCUS_SENTINELS).analyze();
    const blocking = violations
      .filter((v) => BLOCKING.has(v.impact ?? ''))
      .map((v) => `${v.id} (${v.impact}): ${v.nodes.map((n) => n.target.join(' ')).join(' | ')}`);
    expect(blocking).toEqual([]);
  });
}
