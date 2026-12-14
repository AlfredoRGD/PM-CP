import { defineConfig } from 'vitest/config';
import react from '@vitejs/plugin-react';

const API_PROXY = {
  '/api': {
    target: 'http://127.0.0.1:8100',
    rewrite: (path: string) => path.replace(/^\/api/, ''),
  },
};

export default defineConfig({
  plugins: [react()],
  // `pnpm demo:api` sets VITE_API_URL=/api: the browser reaches the local API through this proxy,
  // so no cross-origin access is ever opened on the API.
  server: { host: '127.0.0.1', port: 5173, proxy: API_PROXY },
  preview: { proxy: API_PROXY },
  test: {
    environment: 'jsdom',
    globals: true,
    setupFiles: ['./src/test/setup.ts'],
    css: false,
    coverage: {
      provider: 'v8',
      include: ['src/**/domain/**', 'src/**/application/**'],
      thresholds: { lines: 90 },
    },
  },
});
