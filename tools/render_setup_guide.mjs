// SPDX-License-Identifier: MIT
// Render a labelled illustration, not a screenshot of a user's HA installation.
import { chromium } from 'playwright';
import { readFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';

const text = JSON.parse(await readFile(new URL('../custom_components/devialet_expert_core_infinity/translations/en.json', import.meta.url), 'utf8')).options.step.init;
const escape = value => value.replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;');
const browser = await chromium.launch(process.env.BROWSER_PATH ? { executablePath: process.env.BROWSER_PATH } : {});
try {
  const page = await browser.newPage({ viewport: { width: 820, height: 630 }, deviceScaleFactor: 1 });
  await page.setContent(`<!doctype html><html lang="en"><meta charset="utf-8"><style>
    *{box-sizing:border-box}body{margin:0;padding:28px;background:#eef5f8;color:#182a36;font:16px/1.5 Arial,sans-serif}
    article{background:white;border:1px solid #d5e0e6;border-radius:20px;padding:26px 30px}
    .badge{font-size:12px;letter-spacing:1px;color:#527080;text-transform:uppercase}h1{font-size:25px;margin:12px 0 6px}
    .path{color:#527080;font-size:14px;margin:0 0 22px}.field{border:3px solid #009ac4;background:#ecfaff;border-radius:12px;padding:19px}
    label{display:flex;align-items:center;font-size:20px;font-weight:bold;gap:12px}input{width:24px;height:24px;accent-color:#009ac4;flex:none}
    .help{margin:10px 0 0 36px;color:#425b69;font-size:15px}.note{margin:18px 0;font-weight:bold;color:#006c89}
    ol{padding-left:22px;margin-bottom:0}li{margin:9px 0}.caption{font-size:13px;color:#527080;margin:14px 6px 0}
  </style><article><div class="badge">Illustration · selected options only</div><h1>${escape(text.title)}</h1>
  <p class="path">Settings → Devices &amp; services → Devialet Expert Core Infinity → Options</p>
  <div class="field"><label><input type="checkbox" aria-label="Allow control commands">${escape(text.data.allow_commands)}</label>
  <p class="help">${escape(text.data_description.allow_commands)}</p></div>
  <p class="note">Off by default — enable this to operate the amplifier.</p>
  <ol><li>Check that reported power, input and volume match the amplifier.</li><li>Set suitable minimum and maximum target volume limits.</li>
  <li>Enable <b>Allow control commands</b>, select only verified input numbers and save.</li></ol></article>
  <p class="caption">Illustrative guide using the integration’s English labels. The actual HA layout varies by version and language.</p></html>`);
  await page.screenshot({path: fileURLToPath(new URL('../docs/images/enable-control.png', import.meta.url))});
} finally {
  await browser.close();
}
