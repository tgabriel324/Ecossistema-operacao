const { chromium } = require('/home/hatch/workspace/vektor-deploy-2026-12-21/qa-local-runtime/node_modules/playwright-core');
const fs=require('fs');
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.HOME+'/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome',args:['--no-sandbox']});
 const page=await browser.newPage({viewport:{width:1920,height:1080}});
 const erros=[]; page.on('pageerror',e=>erros.push(String(e)));
 await page.goto('http://127.0.0.1:4177/',{waitUntil:'domcontentloaded',timeout:30000});
 await page.waitForTimeout(3500);
 const texto1=await page.evaluate(()=>document.body.innerText.slice(0,3000));
 fs.writeFileSync(__dirname+'/tela-inicial.txt',texto1);
 await page.screenshot({path:__dirname+'/macro-canvas-1920.png'});
 // clicar Dashboard Funil se visível
 const dash=page.locator('button').filter({hasText:'Dashboard Funil'});
 if(await dash.count()){ await dash.first().click().catch(()=>{}); await page.waitForTimeout(1500); }
 await page.screenshot({path:__dirname+'/macro-dashboard-1920.png'});
 const texto2=await page.evaluate(()=>document.body.innerText.slice(0,6000));
 fs.writeFileSync(__dirname+'/tela-dashboard.txt',texto2);
 console.log(JSON.stringify({erros,temMacro:texto1.includes('Aquisição Macro'),tem21:texto2.includes('21 etapas'),trecho:texto2.slice(0,500)},null,2));
 await browser.close();
})();
