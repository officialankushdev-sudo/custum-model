const {chromium}=require('playwright');const path=require('path');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+path.resolve(__dirname,'v3/'+(process.argv[2]||'master-list')+'.html'));await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(200);
await p.screenshot({path:path.resolve(__dirname,'out/v3/'+(process.argv[2]||'master-list')+'.png')});await b.close()})();
