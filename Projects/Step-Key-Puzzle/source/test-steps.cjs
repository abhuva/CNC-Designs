const {chromium}=require('playwright');
const path=require('node:path');
const assert=require('node:assert/strict');
const url=require('node:url');
(async()=>{
 const browser=await chromium.launch({executablePath:process.argv[2],args:['--enable-unsafe-swiftshader']});
 try{
   const page=await browser.newPage({viewport:{width:935,height:580}});
   page.setDefaultTimeout(7500);
   const errors=[];
   page.on('pageerror',err=>{errors.push(err.message);console.error(err.stack)});
   const file=name=>url.pathToFileURL(path.resolve(name)).href;
   await page.goto(file('Review.html'));
   const click=id=>page.click('#'+id);

   const txt=id=>page.textContent('#'+id);

   const settled=()=>page.waitForFunction(()=>!document.getElementById('step').disabled);
   const score=async n=>page.waitForFunction(n=>Number(document.getElementById('score').textContent)===n,n);
   const pos=()=>page.evaluate(()=>viewer.scene.getObjectByName('Marble 1').position.toArray());
   assert.ok(await page.evaluate(()=>viewer.renderer.info.render.calls>0));
   await page.click('[data-lighting]');
   await page.selectOption('#cards','3');
   await page.locator('#speed').press('End');
   await page.check('#trails');
   await page.click('#step');await score(1);
   console.log(await txt('bank'),await txt('hits'),await pos());
   await page.keyboard.press('Space');await score(2);

   console.log(await txt('bank'),await txt('hits'),await pos());
   assert.ok((await txt('hits')).match(/[1-9]/));
   await click('freeze');
   const p=await pos(),t=await txt('clock');
   await page.waitForTimeout(100);
   assert.deepEqual(await pos(),p);
   await click('frameStep');assert.notEqual(t,await txt('clock'));
   await click('undo');assert.equal(await txt('score'),'01');
   await click('freeze');await click('new');
   await page.check('#pause');await click('step');await settled();
   assert.equal(await txt('score'),'00');
   assert.equal(await txt('step'),'LowerSpace');
   await click('step');await score(1);
   await page.uncheck('#pause');
   await page.selectOption('#material','steel');assert.equal(await page.inputValue('#mu'),'0.16');
   await page.selectOption('#drive','0.08');
   await page.selectOption('#cards','5');
   await click('step');await score(1);
   await page.keyboard.press('Space');await score(2);
   assert.deepEqual(errors,[]);
   console.log('Live presses, Space, impacts, frame advance, undo, upper hold and material presets passed.');
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
