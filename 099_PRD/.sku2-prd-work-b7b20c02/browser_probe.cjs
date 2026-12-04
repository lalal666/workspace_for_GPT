const fs=require("fs"),path=require("path"),{pathToFileURL}=require("url");
const {chromium}=require(path.join(process.env.USERPROFILE,".cache","codex-runtimes","codex-primary-runtime","dependencies","node","node_modules","playwright"));
const dest=path.join(__dirname,"qa-downloads");fs.mkdirSync(dest,{recursive:true});
(async()=>{const file=path.resolve(__dirname,"..","多合一","out","澜潮_SKU2_双鉴存在传感器_PRD_V2.2.html");
const b=await chromium.launch({executablePath:"C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",headless:true,downloadsPath:dest,args:["--no-sandbox","--disable-gpu","--disable-background-networking"]});
try{
 const ctx=await b.newContext({acceptDownloads:true}),p=await ctx.newPage();
 // Local document content served through a controlled test origin.
 await p.route("http://localhost:29786/prd",route=>route.fulfill({contentType:"text/html; charset=utf-8",body:fs.readFileSync(file)}));await p.goto("http://localhost:29786/prd");
 const ss=await ctx.newCDPSession(p);const {targetInfo}=await ss.send("Target.getTargetInfo");const bs=await b.newBrowserCDPSession();await bs.send("Browser.setDownloadBehavior",{behavior:"allow",downloadPath:dest,browserContextId:targetInfo.browserContextId,eventsEnabled:true});bs.on("Browser.downloadProgress",m=>{if(m.state!=="inProgress")console.log("downloadProgress",m);});
 const d=p.waitForEvent("download");await p.locator("#saveBtn").click();const dl=await d;
 console.log("Edge download",await dl.failure(),fs.readdirSync(dest));console.log("picker",await p.evaluate(()=>typeof showSaveFilePicker)); 
}finally{await b.close();}
})().catch(e=>{console.error(e);process.exit(1);});
