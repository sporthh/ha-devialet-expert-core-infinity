// SPDX-License-Identifier: MIT
import { createRequire } from "node:module";
import { fileURLToPath, pathToFileURL } from "node:url";
import path from "node:path";
import assert from "node:assert/strict";

const root = path.dirname(fileURLToPath(import.meta.url));
const require = createRequire(import.meta.url);
const { chromium } = require("playwright");
const browser = await chromium.launch({ ...(process.env.BROWSER_PATH ? { executablePath: process.env.BROWSER_PATH } : {}), headless: true });
let checks = 0;
try {
  const context = await browser.newContext({ viewport: { width: 650, height: 600 }, deviceScaleFactor: 1 });
  const page = await context.newPage();
  const errors = [];
  page.on("pageerror", error => errors.push(error.message));
  const url = pathToFileURL(path.join(root, "preview.html")).href;
  await page.goto(url);
  const card = page.locator("devialet-control-card");
  await card.locator(".reading").waitFor();
  assert.equal(await card.locator(".reading").textContent(), "−59,5 dB"); checks++;
  assert.equal(await card.locator(".source.active").textContent(), "TV"); checks++;
  assert.equal(await page.evaluate(() => demoCalls.length), 0); checks++;
  await card.locator('[data-slot="2"]').click();
  await page.waitForFunction(() => demoCalls.length === 1);
  assert.deepEqual(await page.evaluate(() => demoCalls[0]), { domain: "select", service: "select_option",
    data: { entity_id: "select.devialet_input", option: "2: Phono input" } }); checks++;
  assert.equal(await card.locator(".source.active").textContent(), "Phono"); checks++;
  await card.locator('[data-slot="2"]').click();
  assert.equal(await page.evaluate(() => demoCalls.length), 1); checks++;
  // Drag input previews do not issue commands and do not falsify actual volume.
  await card.locator("input").evaluate(input => { input.value = "-60"; input.dispatchEvent(new Event("input", { bubbles: true })); });
  assert.equal(await page.evaluate(() => demoCalls.length), 1); checks++;
  assert.equal(await card.locator(".reading").textContent(), "−59,5 dB"); checks++;
  assert.match(await card.locator(".notice").textContent(), /Ziel: −60,0/); checks++;
  await card.locator("input").dispatchEvent("change");
  await page.waitForFunction(() => demoCalls.length === 2);
  assert.equal(await page.evaluate(() => demoCalls[1].data.value), -60); checks++;
  assert.equal(await card.locator(".reading").textContent(), "−60,0 dB"); checks++;
  // Busy card serializes actions rather than issuing competing commands.
  await page.evaluate(() => { window.demoDelay = 300; });
  await card.locator('[data-slot="8"]').click();
  assert.equal(await card.locator(".power").isDisabled(), true); checks++;
  assert.equal(await card.locator("input").isDisabled(), true); checks++;
  await page.waitForTimeout(350);
  await page.evaluate(() => { window.demoDelay = 0; });
  await card.locator(".power").click();
  await page.waitForFunction(() => demoHass.states[demoIds.power].state === "off");
  assert.match(await card.locator("#status").textContent(), /Standby/); checks++;
  assert.equal(await card.locator("input").isDisabled(), true); checks++;
  await card.locator(".power").click();
  assert.equal(await page.evaluate(() => demoCalls.at(-1).service), "turn_on"); checks++;
  // An unpressed (unknown) wake-button is available even without device status.
  await page.evaluate(() => { demoHass.states[demoIds.power].state = "unavailable"; demoHass.states[demoIds.wake].state = "unknown"; refreshDemo(); });
  assert.equal(await card.locator(".power").isDisabled(), false); checks++;
  await card.locator(".power").click();
  assert.equal(await page.evaluate(() => demoCalls.at(-1).service), "press"); checks++;
  // Backend failure must leave observed state untouched and show the error.
  await page.evaluate(() => { window.demoReject = true; });
  const before = await card.locator(".source.active").textContent();
  await card.locator('[data-slot="0"]').click();
  assert.match(await card.locator(".notice").textContent(), /Bestätigung ausgeblieben/); checks++;
  assert.equal(await card.locator(".source.active").textContent(), before); checks++;
  await page.evaluate(() => { window.demoReject = false; });
  // Exact options come from HA; an unreleased source is disabled.
  await page.evaluate(() => { demoHass.states[demoIds.source].attributes.options = ['0: TV']; refreshDemo(); });
  assert.equal(await card.locator('[data-slot="2"]').isDisabled(), true); checks++;
  // Invalid/missing number ranges are never made actionable with guessed limits.
  await page.evaluate(() => { delete demoHass.states[demoIds.volume].attributes.max; refreshDemo(); });
  assert.equal(await card.locator("input").isDisabled(), true); checks++;
  // Configured titles are text, not executable markup.
  assert.equal(await page.evaluate(() => {
    const c = document.createElement('devialet-control-card');
    c.setConfig({name:'<img src=x onerror=alert(1)>',power_entity:demoIds.power,source_entity:demoIds.source,volume_entity:demoIds.volume});
    return c.shadowRoot.querySelector('h2').textContent;
  }), '<img src=x onerror=alert(1)>'); checks++;
  assert.equal(await page.evaluate(() => {
    const Type=customElements.get('devialet-control-card');
    const editor=Type.getConfigElement();
    editor.setConfig(Type.getStubConfig());
    editor.hass=demoHass;
    const form=editor.shadowRoot.querySelector('ha-form');
    return form.schema.filter(field => field.required).length;
  }), 3); checks++;
  assert.equal(await page.evaluate(() => {
    const editor=customElements.get('devialet-control-card').getConfigElement();
    editor.setConfig({type:'custom:devialet-control-card',power_entity:'switch.a',source_entity:'select.b',volume_entity:'number.c'});
    editor.hass=demoHass;
    let selected;
    editor.addEventListener('config-changed',event=>selected=event.detail.config);
    editor.shadowRoot.querySelector('ha-form').dispatchEvent(new CustomEvent('value-changed', {detail:{value:{power_entity:demoIds.power,source_entity:demoIds.source,volume_entity:demoIds.volume}}}));
    return selected.power_entity;
  }), 'switch.devialet_power'); checks++;
  // Auto sources use each installation's approved slots, never the demo mapping.
  await page.goto(url);
  await page.evaluate(() => {
    demoHass.states[demoIds.source] = {state:'4: Optical',attributes:{options:['4: Optical','6: USB']}};
    demoHass.states[demoIds.observedSource].state = '4: Optical';
    document.querySelector('devialet-control-card').setConfig({power_entity:demoIds.power,source_entity:demoIds.source,volume_entity:demoIds.volume});
    refreshDemo();
  });
  assert.equal(await card.locator('.source').count(), 2); checks++;
  assert.equal(await card.locator('.source.active').textContent(), 'Optical'); checks++;
  assert.equal(await card.locator('[data-slot="0"]').count(), 0); checks++;
  await card.locator('[data-slot="6"]').click();
  assert.equal(await page.evaluate(() => demoCalls.at(-1).data.option), '6: USB'); checks++;
  await page.evaluate(() => {demoHass.states[demoIds.source].attributes.options=['6: Renamed'];refreshDemo();});
  assert.equal(await card.locator('.source').count(), 1); checks++;
  assert.equal(await card.locator('.source').textContent(), 'Renamed'); checks++;
  // Switching the HA UI language updates this same card/editor, without commands.
  await page.goto(url);
  await page.evaluate(() => {
    const Type = customElements.get('devialet-control-card');
    window.languageEditor = Type.getConfigElement();
    languageEditor.setConfig({type:'custom:devialet-control-card',name:'Custom title',subtitle:'Custom subtitle',power_entity:demoIds.power,source_entity:demoIds.source,volume_entity:demoIds.volume});
    document.body.append(languageEditor);
    window.languageInput = document.querySelector('devialet-control-card').shadowRoot.querySelector('input');
  });
  const languages = [
    ['de','EINGANG','Eingeschaltet','−59,5 dB','Titel','Die drei Steuerentitäten','In Standby schalten','Gemeldete Lautstärke','Ziel: −60,0'],
    ['en','INPUT','On','−59.5 dB','Title','Select the three control entities','Switch to standby','Reported volume','Target: −60.0'],
    ['fr','ENTRÉE','Allumé','−59,5 dB','Titre','Sélectionner les trois entités','Mettre en veille','Volume signalé','Cible : −60,0'],
  ];
  for (const [language,input,on,db,title,note,power,volume,target] of languages) {
    await page.evaluate(language => {
      demoHass.language=language;demoHass.locale={language,number_format:'language'};refreshDemo();languageEditor.hass=demoHass;
    }, language);
    assert.equal(await card.locator('.source-section .section-label').textContent(), input); checks++;
    assert.ok((await card.locator('#status').textContent()).startsWith(on)); checks++;
    assert.equal(await card.locator('.reading').textContent(), db); checks++;
    assert.equal(await card.locator('.reading').getAttribute('aria-label'), volume); checks++;
    assert.equal(await card.locator('.power').getAttribute('aria-label'), power); checks++;
    assert.equal(await page.evaluate(() => languageEditor.shadowRoot.querySelector('ha-form').computeLabel({name:'name'})), title); checks++;
    assert.ok((await page.evaluate(() => languageEditor.shadowRoot.querySelector('p').textContent)).startsWith(note)); checks++;
    assert.equal(await page.evaluate(() => languageEditor.shadowRoot.querySelector('ha-form').data.subtitle), 'Custom subtitle'); checks++;
    assert.equal(await page.evaluate(() => languageInput===document.querySelector('devialet-control-card').shadowRoot.querySelector('input')), true); checks++;
    await card.locator('input').evaluate(input=>{input.value='-60';input.dispatchEvent(new Event('input',{bubbles:true}));});
    assert.ok((await card.locator('.notice').textContent()).startsWith(target)); checks++;
    await card.locator('input').dispatchEvent('pointercancel');
    assert.equal(await page.evaluate(() => demoCalls.length), 0); checks++;
  }
  // Region variants use the language's translations; number format is independent.
  for (const [language,label] of [['fr-CA','ENTRÉE'],['en-GB','INPUT'],['de-CH','EINGANG'],['es-ES','INPUT']]) {
    await page.evaluate(language=>{demoHass.language=language;demoHass.locale={language,number_format:'language'};refreshDemo();},language);
    assert.equal(await card.locator('.source-section .section-label').textContent(), label); checks++;
  }
  await page.evaluate(()=>{delete demoHass.language;demoHass.locale={language:'fr',number_format:'comma_decimal'};refreshDemo();});
  assert.equal(await card.locator('.source-section .section-label').textContent(), 'ENTRÉE'); checks++;
  assert.equal(await card.locator('.reading').textContent(), '−59.5 dB'); checks++;
  // No HA language yet means English, never the browser's unrelated preference.
  assert.equal(await page.evaluate(()=>{
    const c=document.createElement('devialet-control-card');
    c.setConfig({power_entity:demoIds.power,source_entity:demoIds.source,volume_entity:demoIds.volume});
    return c.shadowRoot.querySelector('.source-section .section-label').textContent;
  }), 'INPUT'); checks++;
  // Card-owned fallback errors follow HA language too; server messages stay intact.
  await page.evaluate(async()=>{
    demoHass.language='fr';demoHass.locale={language:'fr'};refreshDemo();
    const c=document.querySelector('devialet-control-card'),original=c._hass.callService;
    c._hass.callService=()=>Promise.reject(null);await c._call('switch','turn_off',{});c._hass.callService=original;
  });
  assert.equal(await card.locator('.notice').textContent(), 'Échec de l’action.'); checks++;
  await page.evaluate(()=>{demoHass.language='en';refreshDemo();});
  assert.equal(await card.locator('.notice').textContent(), 'Action failed.'); checks++;
  for (const [language,part] of [['de','Devialet-Karte'],['en','Devialet card'],['fr','Carte Devialet']]) {
    const error = await page.evaluate(language=>{
      const c=document.createElement('devialet-control-card');c.hass={...demoHass,language};
      try{c.setConfig({power_entity:'sensor.invalid'});}catch(error){return error.message;}
    },language);
    assert.ok(error.startsWith(part)); checks++;
  }
  // Fresh demo for screenshots in light and dark themes.
  await page.goto(url);
  await card.locator(".reading").waitFor();
  await card.screenshot({ path: path.join(root, "../../docs/images/preview-light.png") });
  const track = await card.locator("input").boundingBox();
  const box = await card.boundingBox();
  assert.ok(track.width > box.width - 55, 'slider spans the card content'); checks++;
  await page.goto(url + '?theme=dark');
  await card.locator(".reading").waitFor();
  await card.screenshot({ path: path.join(root, "../../docs/images/preview-dark.png") });
  await page.setViewportSize({ width: 360, height: 600 });
  await page.goto(url);
  await card.locator(".reading").waitFor();
  const mobile = await card.boundingBox();
  assert.ok(mobile.x >= 0 && mobile.x + mobile.width <= 360); checks++;
  assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true); checks++;
  await card.screenshot({ path: path.join(root, "../../docs/images/preview-mobile.png") });
  await page.setViewportSize({width:650,height:600});
  for (const language of ['en','fr']) {
    await page.goto(url+'?language='+language);
    await card.locator('.reading').waitFor();
    await card.screenshot({path:path.join(root,`../../docs/images/preview-${language}.png`)});
  }
  assert.deepEqual(errors, []); checks++;
  console.log(`PASSED: ${checks} browser checks; light/dark/mobile screenshots saved. Mock HA only, no live commands.`);
} finally {
  await browser.close();
}
