const {chromium}=require('playwright');
const path=require('node:path');
const assert=require('node:assert/strict');
const url=require('node:url');
(async()=>{
 const browser=await chromium.launch({executablePath:process.argv[2],args:['--enable-unsafe-swiftshader']});
 try{
   const page=await browser.newPage({viewport:{width:968,height:646}});
   page.setDefaultTimeout(7500);
   const errors=[];
   page.on('pageerror',err=>{errors.push(err.message);console.error(err.stack)});
   const file=name=>url.pathToFileURL(path.resolve(name)).href;
   await page.goto(file('Review.html'));
   const click=id=>page.click('#'+id);
   const wait=async()=>page.waitForFunction(()=>!document.getElementById('step').disabled&&!document.getElementById('whole').disabled);
   const act=async id=>{await click(id);await wait()};
   const txt=id=>page.textContent('#'+id);
   const pose=()=>page.evaluate(()=>Array.from({length:16},(_,i)=>{
     const get=s=>viewer.scene.getObjectByName(s+Puzzle.name(i));
     return [get('Top ').position.y,get('Top ').rotation.y,get('Seat ').rotation.y];
   }));
   const pick=async name=>{
     const pt=await page.evaluate(name=>{
       const {scene,canvas,camera}=viewer;
       let mesh=scene.getObjectByName(name);
       if(!mesh)scene.traverseVisible(o=>{if(o.userData.key===name)mesh=o});
       const p=mesh.getWorldPosition(new THREE.Vector3()).project(camera);
       const b=canvas.getBoundingClientRect();
       return [b.x+b.width*(p.x+1)/2,b.y+b.height*(1-p.y)/2];
     },name);
     await page.mouse.click(...pt);await wait();
   };
   assert.ok(await page.evaluate(()=>viewer.renderer.info.render.calls>0));
   await page.click('[data-lighting]');
   assert.equal(await page.evaluate(()=>viewer.renderer.shadowMap.enabled),false);
   await page.emulateMedia({reducedMotion:'reduce'});
   const base=await pose();
   await pick('f');
   assert.equal(await txt('f'),'FOn');
   await page.check('#pause');await pick('step');
   assert.equal(await txt('score'),'00');assert.ok(await page.isDisabled('#j'));
   const raised=await pose();
   for(let i=0;i<16;i++){
     assert.equal(raised[i][0]-base[i][0],[1,3,4,6,9,11,12,14].includes(i)?22:0);
     assert.equal(raised[i][1]!==base[i][1],[8,13].includes(i));
   }
   await click('new');await page.uncheck('#pause');
   console.log('Raycast controls and held lift pattern passed.');
   await page.selectOption('#cards','1');
   await click('setup');
   assert.ok(await page.isHidden('#setup'));
   const start=await pose();
   await pick('Top A1');
   const spun=await pose();
   assert.ok(Math.abs(start[0][1]-spun[0][1]-Math.PI/2)<1e-6);
   assert.equal(start[0][2],spun[0][2]);
   await act('cell1');assert.notEqual((await pose())[1][1],start[1][1]);
   await click('cancel');assert.deepEqual(await pose(),start);
   assert.ok(await page.isVisible('#setup'));
   await click('setup');await click('place');await click('cell3');
   assert.equal(await txt('bank'),'0 / 1 home');
   await click('cell0');assert.equal(await txt('bank'),'0 / 2 home');
   await click('test');
   assert.match(await page.getAttribute('#book','href'),/^Handbook.html#[0-3]{16}-b0$/);
   await click('book');assert.equal(await page.locator('.card').count(),1);
   await Promise.all([page.waitForURL(/Review\.html#[0-3]{16}-b0$/,{waitUntil:'load',timeout:15000}),click('back')]);
   assert.ok(await page.evaluate(()=>!!viewer),'WebGL did not start after reopening');
   assert.equal(await txt('bank'),'0 / 2 home');
   await page.setViewportSize({width:390,height:844});
   const fit=()=>page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth);
   assert.ok(await fit());await click('setup');assert.ok(await fit());await click('cancel');
   await page.goto(file('Notes.html'));assert.ok(await fit());
   assert.ok(await page.evaluate(()=>document.images.length>=4&&[...document.images].every(i=>i.naturalWidth)));
   await page.goto(file('Handbook.html'));assert.ok(await fit());
   assert.equal(await page.locator('.card').count(),6);
   assert.deepEqual(errors,[]);
   console.log('Notes, cards and narrow layout passed.');
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
