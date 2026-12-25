"use strict";
const assert=require("node:assert/strict"), {spawn}=require("node:child_process"), fs=require("node:fs"), path=require("node:path");
const { chromium }=require("playwright");
let checks=0;
function check(v,m){++checks;assert(v,m)}
const sleep=(n)=>new Promise(r=>setTimeout(r,n));
(async()=>{
 const srv=spawn(process.execPath,[path.join(__dirname,"../web/serve.mjs")],{stdio:["ignore","pipe","inherit"]});
 let browser;
 try {
  const url=await new Promise((ok,fail)=>{srv.stdout.once("data",d=>ok(String(d).trim()));srv.on("error",fail);});
  browser=await chromium.launch({executablePath:"/usr/bin/chromium",headless:true,args:["--no-sandbox"]});
  const page=await browser.newPage({viewport:{width:640,height:360}});
  const outside=[],errors=[];page.on("pageerror",e=>errors.push(String(e)));
  const mock=`window.calls=[];window.YT={Player:class {
     constructor(id,options){this.options=options;calls.push(['new',options.playerVars]);const frame=document.createElement('iframe');frame.title="Mock official player (no media)";frame.src="https://www.youtube.com/embed/NekoTest001";document.getElementById(id).replaceWith(frame);this.frame=frame;setTimeout(()=>options.events.onReady(),5)}
     cueVideoById(v){calls.push(['cue',v]);}
     pauseVideo(){calls.push(['pause']);}
     destroy(){calls.push(['destroy']);this.frame.remove()}
  }};window.onYouTubeIframeAPIReady();`;
  await page.route("**/*",route=>{
    const u=route.request().url();
    if(u.startsWith(url+"/"))return route.continue();
    outside.push(u);
    if(u==="https://www.youtube.com/iframe_api")return route.fulfill({contentType:"text/javascript",body:mock});
    if(u.startsWith("https://www.youtube.com/embed/"))return route.fulfill({contentType:"text/html",body:"<p>Mock iframe — not actual YouTube</p>"});
    return route.abort();
  });
  await page.goto(url);await page.waitForTimeout(100);
  check(outside.length===0,"preconsent internet requests");
  check(await page.locator("#consent").isDisabled(),"consent before video");
  const valid={videoId:"NekoTest001",revision:1,playing:false,basePositionMs:2500,sampledAtMs:5};
  for(const bad of [{...valid,videoId:"https://bad.test"},{...valid,revision:-1},{...valid,basePositionMs:7200001},{...valid,basePositionMs:0.1},{...valid,sampledAtMs:NaN},{...valid,playing:"true"},{...valid,url:"http://x"},{...valid,videoId:"<script>"}])check(!(await page.evaluate(v=>NekoCinema.receive(v),bad)),"malformed accepted");
  check(await page.evaluate(v=>NekoCinema.receive(v),valid),"correct snapshot accepted");
  check(!(await page.evaluate(v=>NekoCinema.receive(v),valid)),"duplicate revision accepted");
  check(outside.length===0,"network before click");
  await page.screenshot({path:path.join(__dirname,"../Vista-Cinema-Probe.png")});
  await page.locator("#consent").click();await page.waitForFunction(()=>NekoCinema.detail().ready);
  check(outside.length===2,"unexpected requests in mock");
  const calls=await page.evaluate(()=>window.calls);
  check(calls[0][1].controls===1&&calls[0][1].autoplay===0&&calls[0][1].origin===url,"official player controls/identification");
  check(calls[1][1].videoId===valid.videoId&&calls[1][1].startSeconds===2.5,"cue id/time");
  check(await page.locator("#standby").isHidden(),"overlay visible over player");
  check(await page.locator("#playerArea iframe").evaluate(el=>el.clientWidth>=480&&el.clientHeight>=270),"player sizing");
  check(await page.evaluate(()=>NekoCinema.setVisible(true)),"visible update");
  check(await page.locator("#standby").isHidden(),"same visibility hides active player");
  await page.evaluate(v=>NekoCinema.receive(v),{...valid,revision:2,playing:true});
  await page.evaluate(v=>NekoCinema.receive(v),{...valid,revision:3,playing:false});
  check((await page.evaluate(()=>calls.map(x=>x[0]))).join()==="new,cue,pause","remote resume/autoplay or pause mismatch");
  check(await page.evaluate(()=>NekoCinema.setVisible(false)),"hide");
  check(await page.locator("#playerArea iframe").count()===0,"background player retained");
  check(await page.evaluate(()=>!NekoCinema.detail().enabled),"consent still active after hide");
  await page.evaluate(()=>NekoCinema.setVisible(true));
  check(await page.locator("#consent").isVisible(),"no reconsent");
  await page.setViewportSize({width:320,height:240});
  await page.locator("#consent").click();
  check(await page.evaluate(()=>!NekoCinema.detail().enabled),"undersized player loaded");
  await page.setViewportSize({width:640,height:360});await page.locator("#consent").click();await page.waitForFunction(()=>NekoCinema.detail().ready);
  await page.setViewportSize({width:300,height:200});await page.waitForFunction(()=>!NekoCinema.detail().enabled);
  check(await page.locator("#playerArea iframe").count()===0,"resize did not close player");
  await page.evaluate(()=>NekoCinema.disconnect());
  check(await page.locator("#consent").isDisabled(),"disconnect failed");
  check(errors.length===0,errors.join(";"));
  const out={checks,status:"PASS",network:"All external routes intercepted; no YouTube bytes fetched",browser:await browser.version(),runtime:"Real local Chromium rendering of original page; IFrame API mocked; not Minecraft/JCEF or actual video"};
  fs.writeFileSync(path.join(__dirname,"../QA-Web.json"),JSON.stringify(out,null,2));console.log(JSON.stringify(out));
 } finally {if(browser)await browser.close();srv.kill();}
})().catch(err=>{console.error(err);process.exitCode=1;});
