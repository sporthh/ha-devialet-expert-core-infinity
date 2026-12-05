// SPDX-License-Identifier: MIT
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";
import { createServer } from "node:http";
import { readFile } from "node:fs/promises";
import path from "node:path";
import assert from "node:assert/strict";

const root = path.dirname(fileURLToPath(import.meta.url));
const require = createRequire(import.meta.url);
const { chromium } = require("playwright");
// A real local HTTP/module load matches dashboard resource delivery; file:// modules
// would be blocked by browser CORS and classic scripts would hide module ordering.
const project = path.resolve(root, "../..");
const modules = new Map([
  ["/tests/frontend/preview.html", {file:path.join(root,"preview.html"), type:"text/html; charset=utf-8"}],
  ["/custom_components/devialet_expert_core_infinity/frontend/devialet-control-card.js", {
    file:path.join(project,"custom_components/devialet_expert_core_infinity/frontend/devialet-control-card.js"), type:"text/javascript; charset=utf-8"}],
]);
const server = createServer(async (request,response) => {
  const entry = modules.get(new URL(request.url,"http://127.0.0.1").pathname);
  if (!entry) {response.writeHead(404);response.end();return;}
  try {response.writeHead(200,{"Content-Type":entry.type,"Cache-Control":"no-store"});response.end(await readFile(entry.file));}
  catch {response.writeHead(500);response.end();}
});
const browser = await chromium.launch({ ...(process.env.BROWSER_PATH ? { executablePath: process.env.BROWSER_PATH } : {}), headless: true });
let checks = 0;
try {
  await new Promise(resolve=>server.listen(0,"127.0.0.1",resolve));
  const context = await browser.newContext({ viewport: { width: 650, height: 600 }, deviceScaleFactor: 1 });
  const page = await context.newPage();
  const errors = [];
  page.on("pageerror", error => errors.push(error.message));
  const url = `http://127.0.0.1:${server.address().port}/tests/frontend/preview.html`;
  await page.goto(url);
  const card = page.locator("devialet-control-card");
  await card.locator(".reading").waitFor();
  assert.equal(await page.evaluate(()=>typeof customElements.get('devialet-control-card')), 'function'); checks++;
  assert.equal(await page.evaluate(async()=>{
    await import('/custom_components/devialet_expert_core_infinity/frontend/devialet-control-card.js?v=duplicate-check');
    return window.customCards.filter(card=>card.type==='devialet-control-card').length;
  }),1); checks++;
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
    ['de','EINGANG','Eingeschaltet','−59,5 dB','Titel','Entitäten werden','In Standby schalten','Gemeldete Lautstärke','Ziel: −60,0'],
    ['en','INPUT','On','−59.5 dB','Title','Entities are detected','Switch to standby','Reported volume','Target: −60.0'],
    ['fr','ENTRÉE','Allumé','−59,5 dB','Titre','Les entités sont détectées','Mettre en veille','Volume signalé','Cible : −60,0'],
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
  // Many device inputs: exact custom names, configurable subset, columns and editor.
  await page.goto(url);
  await page.evaluate(() => {
    const options=Array.from({length:15},(_,slot)=>`${slot}: LongInputName_${String(slot).padStart(2,'0')}`);
    options[2]='2: Entrée étoile';
    demoHass.states[demoIds.source]={state:options[0],attributes:{options}};
    demoHass.states[demoIds.observedSource]={state:options[0],attributes:{reported_channels:Object.fromEntries(options.map(option=>[option.split(':')[0],option.slice(option.indexOf(':')+2)]))}};
    document.querySelector('devialet-control-card').setConfig({power_entity:demoIds.power,source_entity:demoIds.source,volume_entity:demoIds.volume,observed_source_entity:demoIds.observedSource,columns:4});
    refreshDemo();
  });
  assert.equal(await card.locator('.source').count(),15); checks++;
  assert.equal(await card.locator('[data-slot="2"]').textContent(),'Entrée étoile'); checks++;
  assert.equal(await card.locator('[data-slot="14"]').textContent(),'LongInputName_14'); checks++;
  assert.equal(await card.locator('.sources').evaluate(el=>getComputedStyle(el).gridTemplateColumns.split(' ').length),4); checks++;
  assert.equal(await card.evaluate(el=>el.getGridOptions().rows),'auto'); checks++;
  await page.evaluate(()=>{
    const c=document.querySelector('devialet-control-card');c.setConfig({...c._config,source_slots:[0,2,11],columns:2});refreshDemo();
  });
  assert.equal(await card.locator('.source').count(),3); checks++;
  assert.equal(await card.locator('[data-slot="14"]').count(),0); checks++;
  assert.equal(await card.locator('.sources').evaluate(el=>getComputedStyle(el).gridTemplateColumns.split(' ').length),2); checks++;
  await card.locator('[data-slot="11"]').click();
  assert.equal(await page.evaluate(()=>demoCalls.at(-1).data.option),'11: LongInputName_11'); checks++;
  await page.evaluate(()=>{
    demoHass.states[demoIds.source].attributes.options=demoHass.states[demoIds.source].attributes.options.map(option=>option.startsWith('11:')?'11: New device name':option);refreshDemo();
  });
  assert.equal(await card.locator('[data-slot="11"]').textContent(),'New device name'); checks++;
  await page.evaluate(()=>{
    demoHass.states[demoIds.source].attributes.options=['0: LongInputName_00'];refreshDemo();
  });
  assert.equal(await card.locator('[data-slot="11"]').isDisabled(),true); checks++;
  assert.equal(await page.evaluate(()=>demoCalls.length),1); checks++;
  // The display filter never grants integration permissions and stays editable offline.
  assert.deepEqual(await page.evaluate(()=>{
    const e=customElements.get('devialet-control-card').getConfigElement();
    e.setConfig({power_entity:demoIds.power,source_entity:demoIds.source,volume_entity:demoIds.volume,observed_source_entity:demoIds.observedSource,sources:[{slot:0,name:'Custom label'}]});e.hass=demoHass;
    const form=e.shadowRoot.querySelector('ha-form');
    const choices=form.schema.find(field=>field.name==='source_slots').selector.select.options;
    let changed;e.addEventListener('config-changed',event=>changed=event.detail.config);
    form.dispatchEvent(new CustomEvent('value-changed',{detail:{value:{source_slots:['2','11'],columns:2}}}));
    return {count:choices.length,label:choices.find(choice=>choice.value==='2').label,selected:changed.source_slots,columns:changed.columns,manualOverride:!!changed.sources};
  }),{count:15,label:'2: Entrée étoile',selected:['2','11'],columns:2,manualOverride:false}); checks++;
  for(const config of [{source_slots:[0,0]},{source_slots:[15]},{source_slots:[true]},{columns:0},{columns:7},{columns:2.5}]) {
    assert.equal(await page.evaluate(config=>{
      const c=document.createElement('devialet-control-card');
      try{c.setConfig({power_entity:demoIds.power,source_entity:demoIds.source,volume_entity:demoIds.volume,...config});return false;}catch{return true;}
    },config),true);checks++;
  }
  // Twelve inputs fit a narrow card, even with long labels and a six-column request.
  await page.evaluate(()=>{
    const options=Array.from({length:12},(_,slot)=>`${slot}: LongInputName_${String(slot).padStart(2,'0')}`);
    demoHass.states[demoIds.source].attributes.options=options;
    const c=document.querySelector('devialet-control-card');c.setConfig({...c._config,source_slots:[],columns:6});refreshDemo();
  });
  assert.equal(await card.locator('.source').count(),12);checks++;
  await page.setViewportSize({width:360,height:800});
  assert.equal(await card.locator('.sources').evaluate(el=>getComputedStyle(el).gridTemplateColumns.split(' ').length),3);checks++;
  assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);checks++;
  assert.equal(await card.evaluate(el=>el.shadowRoot.querySelector('.sources').scrollWidth<=el.shadowRoot.querySelector('.sources').clientWidth),true);checks++;
  await card.screenshot({path:path.join(root,'../../docs/images/preview-inputs.png')});
  await page.setViewportSize({width:650,height:600});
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
  // Integration metadata discovers renamed/localized entities, without ID guessing.
  await page.goto(url);
  assert.deepEqual(await page.evaluate(() => {
    const roles={power:'power',source:'source',volume:'volume_db',observedSource:'observed_source',observedVolume:'observed_volume',wake:'wake'};
    for (const [key,role] of Object.entries(roles)) Object.assign(demoHass.states[demoIds[key]].attributes,{devialet_device:'device-a',devialet_role:role});
    const Type=customElements.get('devialet-control-card');
    const config=Type.getStubConfig(demoHass);
    const e=Type.getConfigElement();e.setConfig(config);e.hass=demoHass;
    const form=e.shadowRoot.querySelector('ha-form');
    return {power:config.power_entity,source:config.source_entity,volume:config.volume_entity,
      observed:config.observed_source_entity,wake:config.wake_entity,
      mode:form.schema.find(f=>f.name==='source_slots').selector.select.mode,
      names:form.schema.find(f=>f.name==='source_slots').selector.select.options.map(o=>o.label)};
  }),{power:'switch.devialet_power',source:'select.devialet_input',volume:'number.devialet_volume_db',
    observed:'sensor.devialet_reported_input',wake:'button.devialet_wake',mode:'list',names:['0: TV','2: Phono input','8: Roon Ready']});checks++;
  assert.equal(await page.evaluate(()=>{
    const Type=customElements.get('devialet-control-card');
    demoHass.states['switch.other']={state:'off',attributes:{devialet_device:'device-b',devialet_role:'power'}};
    return Type.getStubConfig(demoHass).power_entity;
  }),'switch.entitaet_waehlen');checks++;
  assert.equal(await page.evaluate(()=>{
    const e=customElements.get('devialet-control-card').getConfigElement();
    e.setConfig({power_entity:demoIds.power,source_entity:demoIds.source,volume_entity:demoIds.volume});e.hass=demoHass;
    return e.shadowRoot.querySelector('ha-form').data.observed_source_entity;
  }),'sensor.devialet_reported_input');checks++;
  // Startup text remains until the real service confirmation, without optimistic on-state.
  await page.evaluate(()=>{demoHass.states[demoIds.power].state='off';window.demoDelay=500;refreshDemo();});
  await card.locator('.power').click();
  assert.match(await card.locator('.notice').textContent(),/10 Sekunden/);checks++;
  assert.equal(await card.locator('#status').textContent(),'Startet … · TV');checks++;
  assert.equal(await card.locator('.power').getAttribute('aria-pressed'),'false');checks++;
  await page.waitForTimeout(600);
  assert.equal(await card.locator('.notice.error').count(),0);checks++;
  // HA strips extra-state attributes for unavailable controls; capability metadata remains.
  assert.deepEqual(await page.evaluate(()=>{
    demoHass.states[demoIds.source]={state:'unavailable',attributes:{devialet_device:'device-a',devialet_role:'source'}};
    demoHass.states[demoIds.volume]={state:'unavailable',attributes:{devialet_device:'device-a',devialet_role:'volume_db',min:-96,max:-30,step:.5}};
    delete demoHass.states['switch.other'];
    const config=customElements.get('devialet-control-card').getStubConfig(demoHass);
    return [config.source_entity,config.volume_entity];
  }),['select.devialet_input','number.devialet_volume_db']);checks++;
  assert.deepEqual(await page.evaluate(async()=>{
    const Type=customElements.get('devialet-control-card');
    const c=document.createElement('devialet-control-card');c.preview=true;c.setConfig(Type.getStubConfig());
    let calls=0;c.hass={language:'en',states:{},callService:async()=>{calls++;}};document.body.append(c);
    await c._togglePower();
    const result={notice:c.shadowRoot.querySelector('.notice').textContent,reading:c.shadowRoot.querySelector('.reading').textContent,
      buttons:c.shadowRoot.querySelectorAll('.source').length,disabled:c.shadowRoot.querySelector('input').disabled,calls};
    c.preview=false;
    result.sampleOutsidePreview=c.shadowRoot.querySelector('.notice').textContent.includes('Example preview');c.remove();return result;
  }),{notice:'Example preview · no amplifier connected',reading:'−50.0 dB',buttons:3,disabled:true,calls:0,sampleOutsidePreview:false});checks++;
  assert.deepEqual(await page.evaluate(()=>{
    const registered=window.customCards.find(c=>c.type==='devialet-control-card');
    return {name:registered.name,preview:registered.preview};
  }),{name:'Devialet Expert Pro Core Infinity',preview:true});checks++;
  await page.goto(url);
  assert.ok((await card.locator('input').boundingBox()).height >= 44);checks++;
  // Contract double for HA's native component; no HA source is redistributed.
  await page.evaluate(()=>customElements.define('ha-control-slider',class extends HTMLElement {}));
  await card.locator('ha-control-slider').waitFor({state:'attached'});
  assert.equal(await card.locator('input').count(),0);checks++;
  assert.deepEqual(await card.locator('ha-control-slider').evaluate(s=>({min:s.min,max:s.max,step:s.step,value:s.value,unit:s.unit,handle:s.showHandle})),
    {min:-96,max:-10,step:.5,value:-59.5,unit:'dB',handle:true});checks++;
  await card.locator('ha-control-slider').evaluate(s=>s.dispatchEvent(new CustomEvent('slider-moved',{detail:{value:-62.5},bubbles:true,composed:true})));
  assert.equal(await page.evaluate(()=>demoCalls.length),0);checks++;
  assert.match(await card.locator('.notice').textContent(),/Ziel: −62,5/);checks++;
  assert.equal(await card.locator('.reading').textContent(),'−59,5 dB');checks++;
  // Actual HA panend sequence reads this.value AFTER notifying slider-moved.
  // The card must not overwrite that property between these synchronous events.
  assert.equal(await card.locator('ha-control-slider').evaluate(s=>{
    s.value=-62.5;
    s.dispatchEvent(new CustomEvent('slider-moved',{detail:{value:undefined},bubbles:true,composed:true}));
    const committed=s.value;
    s.dispatchEvent(new CustomEvent('value-changed',{detail:{value:s.value},bubbles:true,composed:true}));
    return committed;
  }),-62.5);checks++;
  assert.deepEqual(await page.evaluate(()=>demoCalls),[{domain:'number',service:'set_value',data:{entity_id:'number.devialet_volume_db',value:-62.5}}]);checks++;
  await card.locator('ha-control-slider').evaluate(s=>s.dispatchEvent(new CustomEvent('value-changed',{detail:{value:-62.5},bubbles:true,composed:true})));
  assert.equal(await page.evaluate(()=>demoCalls.length),1);checks++;
  await card.locator('ha-control-slider').evaluate(s=>s.dispatchEvent(new CustomEvent('value-changed',{detail:{value:0},bubbles:true,composed:true})));
  assert.equal(await page.evaluate(()=>demoCalls.length),1);checks++;
  // Cancel without a commit restores observed state after the event turn, sending nothing.
  await card.locator('ha-control-slider').evaluate(async s=>{
    s.value=-70;
    s.dispatchEvent(new CustomEvent('slider-moved',{detail:{value:-70}}));
    s.dispatchEvent(new CustomEvent('slider-moved',{detail:{value:undefined}}));
    await Promise.resolve();
  });
  assert.equal(await card.locator('ha-control-slider').evaluate(s=>s.value),-62.5);checks++;
  assert.equal(await page.evaluate(()=>demoCalls.length),1);checks++;
  await page.evaluate(()=>{demoHass.states[demoIds.power].state='off';refreshDemo();});
  assert.equal(await card.locator('ha-control-slider').evaluate(s=>s.disabled),true);checks++;
  await card.locator('ha-control-slider').evaluate(s=>s.dispatchEvent(new CustomEvent('value-changed',{detail:{value:-65},bubbles:true,composed:true})));
  assert.equal(await page.evaluate(()=>demoCalls.length),1);checks++;
  assert.deepEqual(errors, []); checks++;
  console.log(`PASSED: ${checks} browser checks; light/dark/mobile screenshots saved. Mock HA only, no live commands.`);
} finally {
  await browser.close();
  if (server.listening) await new Promise(resolve=>server.close(resolve));
}
