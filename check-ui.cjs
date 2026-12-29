const {chromium}=require('playwright-core');
const fs=require('fs');
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true});
 try{for(const mode of ['off','on']){
 const page=await browser.newPage();
 let external=[],err=[];
 page.on('pageerror',e=>err.push(e.stack.slice(0,250)));
 await page.addInitScript(()=>{window.calls=[];window.AscDesktopEditor=new Proxy({execCommand:(...args)=>window.calls.push(args)}, {get:(o,k)=>k in o?o[k]:(()=> '')})});
 await page.route('**/*',r=>{let u=r.request().url();if(u==='https://office.test/index.html')return r.fulfill({contentType:'text/html',body:fs.readFileSync(mode+'.html')});external.push(u.slice(0,120));return r.abort()});
 await page.goto('https://office.test/index.html#/templates');
 await page.evaluate(()=>window.on_native_message("app:ready")); await page.waitForTimeout(450);
 console.log(mode,await page.evaluate(()=>document.body.innerText.slice(0,180)),external,err.slice(0,2));
 let b=page.getByRole('button',{name:/Open catalog|Открыть каталог/});
 if (await page.evaluate(()=>window.calls.some(x=>x[0]==='open:template'))) throw Error('automatic catalog');
 if(mode==='on')await b.click({timeout:5000});
 let calls=await page.evaluate(()=>window.calls.filter(x=>x[0]==='open:template'));
 console.log(mode, calls);
 if((calls.length && calls[0][1]!=='external')||external.length||err.length||calls.length!==Number(mode==='on')||await b.count()!==Number(mode==='on'))process.exitCode=1;
 await page.close()
 }}finally{await browser.close()}
})()


