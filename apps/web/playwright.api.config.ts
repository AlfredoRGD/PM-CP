import { defineConfig } from '@playwright/test';

const PORT = 5173;

/** Demo-API mode: simulator, local API and console started by `pnpm demo:api` (REQ-API-014). */
export default defineConfig({
  testDir: './e2e',
  testMatch: '*.api.e2e.ts',
  reporter: [['list']],
  use: {
    baseURL: `http://127.0.0.1:${PORT}`,
    viewport: { width: 1440, height: 900 },
    launchOptions: process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {},
  },
  webServer: {
    command: 'bash ../../scripts/demo_api.sh',
    url: `http://127.0.0.1:${PORT}`,
    reuseExistingServer: true,
    timeout: 120_000,
  },
});
