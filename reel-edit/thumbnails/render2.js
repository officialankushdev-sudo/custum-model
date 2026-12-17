const {chromium}=require('playwright');const path=require('path');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
for(const n of ['v1-faceless','v2-face','v3-list','v4-key']){await p.goto('file://'+path.resolve(__dirname,'v2',n+'.html'));await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(200);await p.screenshot({path:path.resolve(__dirname,'out/v2',n+'.png')});}
await b.close()})();
