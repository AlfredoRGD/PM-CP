import { defineConfig } from '@playwright/test';

const PORT = 4173;

/**
 * Real-browser checks on the demo build (ADR-0005): evidence screenshots and accessibility.
 * CHROME_PATH lets a machine use an installed Chrome instead of Playwright's own download.
 */
export default defineConfig({
  testDir: './e2e',
  // *.e2e.ts, so Vitest's default *.spec/*.test pattern never picks these up.
  testMatch: '*.e2e.ts',
  fullyParallel: true,
  reporter: [['list']],
  use: {
    baseURL: `http://127.0.0.1:${PORT}`,
    viewport: { width: 1440, height: 900 },
    launchOptions: process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {},
  },
  webServer: {
    command: `pnpm build && pnpm preview --host 127.0.0.1 --port ${PORT} --strictPort`,
    url: `http://127.0.0.1:${PORT}`,
    reuseExistingServer: true,
    timeout: 120_000,
  },
});
