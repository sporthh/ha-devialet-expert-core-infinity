// SPDX-License-Identifier: MIT
// Export the AI-generated master artwork at HA brand-icon sizes.
const { chromium } = require('playwright');
const fs = require('node:fs/promises');
const path = require('node:path');
(async () => {
  const browser = await chromium.launch({ ...(process.env.BROWSER_PATH ? { executablePath: process.env.BROWSER_PATH } : {}), headless: true });
  try {
    const source = await fs.readFile(path.join(__dirname, 'integration-icon-master.png'));
    const dataUrl = 'data:image/png;base64,' + source.toString('base64');
    for (const scale of [1, 2]) {
      const page = await browser.newPage({ viewport: { width: 256, height: 256 }, deviceScaleFactor: scale });
      await page.setContent(`<style>html,body{margin:0;width:256px;height:256px}img{display:block;width:256px;height:256px}</style><img src="${dataUrl}" alt="">`);
      await page.locator('img').screenshot({ path: path.join(__dirname, '../custom_components/devialet_expert_core_infinity/brand', scale === 1 ? 'icon.png' : 'icon@2x.png'), omitBackground: true });
      await page.close();
    }
  } finally { await browser.close(); }
})().catch(error => { console.error(error); process.exitCode = 1; });
