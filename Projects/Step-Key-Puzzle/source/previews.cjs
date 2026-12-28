const {chromium}=require('playwright');
const path=require('node:path');
const url=require('node:url');
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH || (process.argv[2]==='--card'?undefined:process.argv[2]),args:['--enable-unsafe-swiftshader']});
 try{
   const page=await browser.newPage({viewport:{width:1380,height:1000},reducedMotion:'reduce'});
   page.setDefaultTimeout(7500);
   page.on('pageerror',err=>console.error(err.stack));
   await page.goto(url.pathToFileURL(path.resolve('Review.html')).href);
   await page.addStyleTag({content:'.display-tools{display:none!important}'});
   const save=async name=>page.locator('#canvas').screenshot({path:name+'.png'});
   await page.selectOption('#cards','3');
   await page.waitForFunction(()=>parseFloat(document.getElementById('clock').textContent)>.31);
   if(process.argv[2]==='--card'){
     await page.addStyleTag({content:'#stage{flex:none!important;width:912px!important;height:600px!important}'});
     await page.waitForFunction(()=>viewer.canvas.width===912 && viewer.canvas.height===600);
     const data=await page.evaluate(()=>{
       viewer.project.draw();
       return viewer.canvas.toDataURL('image/webp',.91);
     });
     if(!data.startsWith('data:image/webp;base64,'))throw Error('WebP export failed');
     require('node:fs').writeFileSync(process.argv[3],Buffer.from(data.split(',')[1],'base64'));
     return;
   }
   await save('Board');
   for(const [id,name] of [['joint','Joint'],['centre','Centre'],['slides','Sliders'],['count','Counter']]){
     await page.click('#'+id);await save(name);
   }
   await page.click('#whole');
   await page.selectOption('#cards','0');
   await page.locator('#speed').press('End');
   for(const id of ['f','step','j','step']){
     await page.click('#'+id);
     await page.waitForFunction(()=>!document.getElementById('step').disabled);
     await page.waitForFunction(()=>parseInt(document.getElementById('velocity').textContent.split('·')[1])<2);
   }
   await page.waitForFunction(()=>document.getElementById('bank').textContent==='1 / 1 home'&&viewer.scene.getObjectByName('Marble 1').position.z>220);
   await page.click('#drain');await save('Return');
   console.log('Six puzzle views captured.');
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
