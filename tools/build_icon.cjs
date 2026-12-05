// SPDX-License-Identifier: MIT
// Render the original vector artwork with the existing isolated browser tooling.
const { chromium } = require('playwright');
const fs = require('node:fs/promises');
const path = require('node:path');
(async () => {
  const browser = await chromium.launch({ ...(process.env.BROWSER_PATH ? { executablePath: process.env.BROWSER_PATH } : {}), headless: true });
  try {
    const svg = await fs.readFile(path.join(__dirname, 'integration-icon.svg'), 'utf8');
    for (const scale of [1, 2]) {
      const page = await browser.newPage({ viewport: { width: 256, height: 256 }, deviceScaleFactor: scale });
      await page.setContent(`<style>html,body{margin:0;width:256px;height:256px}svg{display:block}</style>${svg}`);
      await page.locator('svg').screenshot({ path: path.join(__dirname, '../custom_components/devialet_expert_core_infinity/brand', scale === 1 ? 'icon.png' : 'icon@2x.png'), omitBackground: true });
      await page.close();
    }
  } finally { await browser.close(); }
})().catch(error => { console.error(error); process.exitCode = 1; });
