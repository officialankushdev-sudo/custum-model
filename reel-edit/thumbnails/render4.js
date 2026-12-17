const {chromium}=require('playwright');const path=require('path');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
for(const v of ['hide','show']){await p.goto('file://'+path.resolve(__dirname,'v3/master-clean.html')+'?'+v);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(200);
await p.screenshot({path:path.resolve(__dirname,'out/v3/master-clean-'+(v=='hide'?'blurred':'revealed')+'.png')});}
await b.close()})();
