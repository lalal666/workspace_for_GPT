const fs = require("fs");
const path=require("path"),{pathToFileURL}=require("url");
const {chromium}=require(path.join(process.env.USERPROFILE,".cache","codex-runtimes","codex-primary-runtime","dependencies","node","node_modules","playwright"));
const file=path.resolve(__dirname,"..","多合一","out","澜潮_SKU2_双鉴存在传感器_PRD_V2.3.html");
(async()=>{
const dlDir=path.join(__dirname,"qa-downloads");fs.mkdirSync(dlDir,{recursive:true});
const browser=await chromium.launch({downloadsPath:dlDir,executablePath:"C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",headless:true,args:["--no-sandbox","--disable-dev-shm-usage","--disable-gpu","--disable-background-networking"]});
try{
 const page=await browser.newPage({viewport:{width:1440,height:980},deviceScaleFactor:1,acceptDownloads:true});
 const errs=[];page.on("pageerror",e=>errs.push(String(e)));
 await page.route("http://localhost:29786/prd",r=>r.fulfill({contentType:"text/html; charset=utf-8",body:fs.readFileSync(file)}));await page.goto("http://localhost:29786/prd",{waitUntil:"load"});
 await page.evaluate(async()=>{const root=await navigator.storage.getDirectory();const handle=await root.getFileHandle("sku2-qa-export.html",{create:true});window.showSaveFilePicker=async()=>handle;});
 console.log("visible TOC",await page.locator("#nav a:visible").count(),await page.locator("#nav a").count()); if(await page.locator("#nav a:visible").count()!==await page.locator("#nav a").count())throw Error("collapsed");
 console.log("cover",await page.locator("h1").innerText(),"nav",await page.locator("#nav>div").count(),"no overflow",await page.evaluate(()=>document.documentElement.scrollWidth===innerWidth));
 await page.locator('.navshort a[href="#matrix54"]').click();
 await page.locator('#nav a[href="#sec-4-1-3-2"]').click();console.log("energy section",await page.locator("#sec-4-1-3-2").innerText());
 console.log("event anchor",await page.locator("#matrix54").boundingBox(),"svg",await page.locator("svg").count());
 await page.locator("#editBtn").click();
 const cell=page.locator("#evt-E101 td:nth-child(2)");await cell.click();await page.keyboard.press("End");await page.keyboard.insertText("（编辑验证）");
 await page.locator("#rowBtn").click();const inserted=page.locator("#evt-E101 + tr td").first();await inserted.click();await page.keyboard.insertText("新增行验证");
 console.log("edited cells",await page.locator("#evt-E101 td:nth-child(2)").innerText(),await inserted.innerText());
 await page.keyboard.press("Control+s");await page.waitForFunction(()=>document.querySelector("#status").textContent==="已保存 HTML");
 const bytes=await page.evaluate(async()=>{const root=await navigator.storage.getDirectory();const handle=await root.getFileHandle("sku2-qa-export.html");return await (await handle.getFile()).text();});
 const exported=path.join(__dirname,"v23-roundtrip.html");fs.writeFileSync(exported,bytes,"utf8");
 const p2=await browser.newPage();await p2.goto(pathToFileURL(exported).href);
 console.log("roundtrip",await p2.locator("#evt-E101 td").nth(1).innerText(),await p2.locator("#evt-E101+tr td").first().innerText(),"editable",await p2.locator("#editBtn").isVisible());
 if(!(await p2.locator("#evt-E101 td").nth(1).innerText()).includes("编辑验证")||await p2.locator("#evt-E101+tr td").first().innerText()!=="新增行验证")throw Error("edits not saved");
 await p2.locator("#editBtn").click();if(await p2.locator('[contenteditable="true"]').count()<9)throw Error("editor missing");
 await page.setViewportSize({width:390,height:844});await page.goto(pathToFileURL(file).href);await page.locator("#menuBtn").click();await page.locator('#nav a[href="#ch-5"]').click();
 console.log("mobile",await page.evaluate(()=>({wide:innerWidth,doc:document.documentElement.scrollWidth,menu:document.body.classList.contains("navopen"),hash:location.hash})), "errors",errs);
 if(errs.length)throw Error(errs.join());
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exit(1);});

