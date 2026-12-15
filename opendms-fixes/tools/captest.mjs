import { chromium } from 'playwright-core';
import { serveDist, CHROME, CHROME_ARGS } from './serve.mjs';
import { writeFile } from 'node:fs/promises';
const { server, url } = await serveDist();
const browser = await chromium.launch({ executablePath: CHROME, args: CHROME_ARGS });
const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
page.setDefaultTimeout(120000);
let t = Date.now(); const log=(...a)=>console.log(((Date.now()-t)/1000).toFixed(1)+'s',...a);
await page.goto(url, { waitUntil:'domcontentloaded', timeout:120000 });
await page.waitForFunction(()=>window.timeline&&window.character,null,{timeout:120000});
log('ready');
for (let i=0;i<3;i++){
  const s=Date.now();
  const data = await page.evaluate(()=>new Promise(res=>{
    requestAnimationFrame(()=>requestAnimationFrame(()=>{
      const c=document.querySelector('#viewport-container canvas');
      res(c?c.toDataURL('image/jpeg',0.85):null);
    }));
  }));
  log('toDataURL', i, ((Date.now()-s)/1000).toFixed(2)+'s', data?data.length:0);
  if(data) await writeFile(`/home/hatch/workspace/m-endorphin-phase2/opendms/proof/captest-${i}.jpg`, Buffer.from(data.split(',')[1],'base64'));
}
for (const opts of [{type:'jpeg',quality:80},{type:'jpeg',quality:80,animations:'disabled'}]){
  const s=Date.now();
  await page.screenshot({path:'/home/hatch/workspace/m-endorphin-phase2/opendms/proof/captest-shot.jpg',clip:{x:295,y:40,width:660,height:454},...opts});
  log('screenshot',JSON.stringify(opts),((Date.now()-s)/1000).toFixed(2)+'s');
}
const cdp = await page.context().newCDPSession(page);
for (let i=0;i<3;i++){
  const s=Date.now();
  const {data} = await cdp.send('Page.captureScreenshot',{format:'jpeg',quality:80,clip:{x:295,y:40,width:660,height:454,scale:1},captureBeyondViewport:false});
  log('cdp screenshot',i,((Date.now()-s)/1000).toFixed(2)+'s',data.length);
  await writeFile('/home/hatch/workspace/m-endorphin-phase2/opendms/proof/captest-cdp.jpg',Buffer.from(data,'base64'));
}
await browser.close(); server.close(); log('done');
