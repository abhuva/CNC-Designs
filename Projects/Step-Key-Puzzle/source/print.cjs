const {chromium}=require('playwright');
const path=require('node:path');
const assert=require('node:assert/strict');
const url=require('node:url');
(async()=>{
 const browser=await chromium.launch({executablePath:process.argv[2]});
 try{
   const page=await browser.newPage();
   const errors=[];
   page.on('pageerror',err=>errors.push(err.message));
   await page.goto(url.pathToFileURL(path.resolve('Handbook.html')).href);
   await page.emulateMedia({media:'print'});
   assert.equal(await page.locator('.card').count(),6);
   const print=await page.pdf({preferCSSPageSize:true,printBackground:true,path:'Handbook.pdf'});
   assert.equal((print.toString('latin1').match(/\/Type\s*\/Page\b/g)||[]).length,4);
   assert.deepEqual(errors,[]);
   console.log('Six cards on three A4 sheets and one answer page.');
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
