import { defineConfig } from '@playwright/test'

const baseURL = process.env.E2E_BASE_URL || 'http://127.0.0.1:5187'
export default defineConfig({
  testDir: './tests',
  workers: 1,
  timeout: 60_000,
  reporter: 'list',
  use: { baseURL, channel: process.env.E2E_BROWSER_CHANNEL || undefined, trace: 'retain-on-failure' },
  webServer: process.env.E2E_BASE_URL
    ? undefined
    : {
        command: 'node node_modules/vite/bin/vite.js --host 127.0.0.1 --port 5187 --strictPort',
        url: baseURL,
        reuseExistingServer: false,
        timeout: 30_000,
      },
})
