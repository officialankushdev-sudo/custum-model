const {chromium}=require('playwright');const path=require('path');const fs=require('fs');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
for(const f of fs.readdirSync(path.resolve(__dirname,'v5')).filter(f=>f.endsWith('.html')).sort()){await p.goto('file://'+path.resolve(__dirname,'v5',f));await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(250);
await p.screenshot({path:path.resolve(__dirname,'out/v5',f.replace('.html','.png'))});}
await b.close()})();
