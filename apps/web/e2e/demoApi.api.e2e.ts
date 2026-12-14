import { expect, test } from '@playwright/test';

const PROJECT_ROWS = 4;

/** REQ-API-014: the console, the local API and the simulator work together in one command. */
test('REQ-API-014 sign in through the API and see the four projects with the demo notice', async ({
  page,
}) => {
  await page.goto('/login');
  await page.getByRole('button', { name: 'Continuar con Microsoft' }).click();
  await expect(page.getByRole('heading', { name: 'Tus cuatro proyectos', level: 1 })).toBeVisible();
  await expect(page.getByTestId('demo-banner')).toContainText('simulador');
  await expect(page.getByRole('table').first().getByRole('row')).toHaveCount(PROJECT_ROWS + 1);
});
