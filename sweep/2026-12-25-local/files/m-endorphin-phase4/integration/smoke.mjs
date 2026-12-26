import { chromium } from '/home/hatch/workspace/m-endorphin-lanes/prototype/node_modules/playwright-core/index.mjs';
const browser = await chromium.launch({
  executablePath: '/home/hatch/.cache/ms-playwright/chromium_headless_shell-1259/chrome-headless-shell-linux64/chrome-headless-shell',
  args: ['--no-sandbox', '--use-angle=swiftshader'],
});
const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
page.on('pageerror', e => console.log('PAGEERROR', e.message));
page.on('console', m => { if (m.type() === 'error') console.log('CONSOLE', m.text()); });
await page.goto('file:///home/hatch/workspace/m-endorphin/playable3d/index.html?demo=1&capture=1',
  { waitUntil: 'domcontentloaded', timeout: 90000 });
await page.waitForFunction(() => window.__step, null, { timeout: 90000 });
console.log('registry', await page.evaluate(() => window.__guideRegistry.length));
for (let sec = 0; sec < 120; sec += 10) {
  await page.evaluate(() => window.__step(300, false)); // 10 s sim
  const st = await page.evaluate(() => window.__state());
  console.log(sec + 10 + 's demoStep', st.demoStep, 'guide', st.guide,
    'P', st.player.state, 'C', st.cpu.state, 'log', st.guideLog.length,
    st.guideLog.length ? st.guideLog[st.guideLog.length-1].key : '');
  if (st.demoStep >= 13) break;
}
console.log(JSON.stringify(await page.evaluate(() => window.__guideLog), null, 1));
await browser.close();
