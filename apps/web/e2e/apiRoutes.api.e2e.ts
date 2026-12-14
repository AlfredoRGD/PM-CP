import AxeBuilder from '@axe-core/playwright';
import { expect, test, type Page } from '@playwright/test';
import { fileURLToPath } from 'node:url';

const EVIDENCE = fileURLToPath(new URL('../../../docs/evidence/api', import.meta.url));
const BLOCKING = new Set(['serious', 'critical']);
// Same exclusion and reason as e2e/a11y.e2e.ts: Fluent UI's invisible focus sentinels.
const FOCUS_SENTINELS = '[data-tabster-dummy]';
const LOGIN_HEADING = 'Inicia sesión con tu cuenta de Airplane Solutions';

/** The two routes the API serves in E2: sign-in and home (REQ-API-015). */
const ROUTES = [
  { name: 'Login', heading: LOGIN_HEADING, enter: async (page: Page) => page.goto('/login') },
  {
    name: 'Inicio',
    heading: 'Tus cuatro proyectos',
    enter: async (page: Page) => {
      await page.goto('/login');
      await page.getByRole('button', { name: 'Continuar con Microsoft' }).click();
    },
  },
];

for (const route of ROUTES) {
  test(`REQ-API-015 evidence and accessibility of ${route.name} against the API`, async ({
    page,
  }) => {
    await route.enter(page);
    await expect(page.getByRole('heading', { name: route.heading, level: 1 })).toBeVisible();
    await page.waitForLoadState('networkidle');
    await expect(page.locator('[aria-busy="true"]')).toHaveCount(0);
    await page.screenshot({ path: `${EVIDENCE}/${route.name}.png`, fullPage: true });
    const { violations } = await new AxeBuilder({ page }).exclude(FOCUS_SENTINELS).analyze();
    const blocking = violations
      .filter((v) => BLOCKING.has(v.impact ?? ''))
      .map((v) => `${v.id} (${v.impact}): ${v.nodes.map((n) => n.target.join(' ')).join(' | ')}`);
    expect(blocking).toEqual([]);
  });
}
