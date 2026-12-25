"use strict";
// Hermetic DOM and YouTube API doubles; no network, no browser binary. Tests actual cinema.js logic.
const assert=require("node:assert/strict"),vm=require("node:vm"),fs=require("node:fs"),path=require("node:path");
let checks=0;function ok(x,msg){checks++;assert(x,msg);}
const ids=new Map(),placed=[],calls=[];let observer;
const noop=()=>{};
class Elem {
 constructor(tag){this.tagName=tag;this.hidden=false;this.disabled=false;this.listeners={};this.children=[];this.clientWidth=640;this.clientHeight=360;}
 set id(v){this._id=v;ids.set(v,this)} get id(){return this._id}
 addEventListener(name,fn){this.listeners[name]=fn}
 click(){if(!this.disabled)this.listeners.click?.()}
 getBoundingClientRect(){return {width:this.clientWidth,height:this.clientHeight}}
 getContext(){return new Proxy({}, {get:()=>noop,set:()=>true});}
 replaceChildren(...children){this.children=children;}
 append(n){this.children.push(n);if(n.src)placed.push(n.src)}
 remove(){ids.delete(this.id)}
}
for(const id of ["stage","standby","playerArea","consent","status","art","player"]){
 const e=new Elem("div");e.id=id;
}
ids.get("playerArea").hidden=true;ids.get("consent").disabled=true;
const document={getElementById:k=>ids.get(k)||null,createElement:t=>new Elem(t),head:new Elem("head")};
const ctx=vm.createContext({document,location:{origin:"http://127.0.0.1:12345"},console,requestAnimationFrame:noop,ResizeObserver:class{constructor(cb){observer=cb;}observe(){}},mockCalls:calls});
ctx.window=ctx;
vm.runInContext(fs.readFileSync(path.join(__dirname,"../web/cinema.js"),"utf8"),ctx);
const evaljs=s=>vm.runInContext(s,ctx);
const valid={videoId:"NekoTest001",revision:1,playing:false,basePositionMs:2500,sampledAtMs:5};
const recv=v=>evaljs("NekoCinema.receive("+JSON.stringify(v)+")");
ok(placed.length===0);ok(ids.get("consent").disabled);
for(const v of [{...valid,videoId:"http://evil"},{...valid,videoId:"<script>"},{...valid,revision:-1},{...valid,playing:"true"},{...valid,basePositionMs:7200001},{...valid,sampledAtMs:null},{...valid,url:"http://evil"}])ok(!recv(v));
ok(recv(valid));ok(!recv(valid));ok(placed.length===0);
ids.get("stage").clientWidth=320;ids.get("stage").clientHeight=240;
ids.get("consent").click();ok(placed.length===0);
ids.get("stage").clientWidth=640;ids.get("stage").clientHeight=360;
ids.get("consent").click();ok(placed.join()==="https://www.youtube.com/iframe_api");
evaljs(`window.YT={Player:class {
 constructor(id,opt){this.opt=opt;mockCalls.push(["new",opt.playerVars]);window.mockPlayer=this;}
 cueVideoById(v){mockCalls.push(["cue",v]);}
 pauseVideo(){mockCalls.push(["pause"]);}
 destroy(){mockCalls.push(["destroy"]);}
}};window.onYouTubeIframeAPIReady();window.mockPlayer.opt.events.onReady();`);
ok(evaljs("NekoCinema.detail().ready"));ok(calls[0][1].controls===1&&calls[0][1].autoplay===0&&calls[0][1].origin==="http://127.0.0.1:12345");
ok(calls[1][1].videoId===valid.videoId&&calls[1][1].startSeconds===2.5);
ok(ids.get("standby").hidden&&!ids.get("playerArea").hidden);
ok(evaljs("NekoCinema.setVisible(true)"));ok(ids.get("standby").hidden);
recv({...valid,revision:2,playing:true});recv({...valid,revision:3,playing:false});
ok(calls.map(x=>x[0]).join()==="new,cue,pause");
ok(evaljs("NekoCinema.setVisible(false)"));ok(calls.at(-1)[0]==="destroy");ok(!evaljs("NekoCinema.detail().enabled"));
ok(evaljs("NekoCinema.setVisible(true)"));ids.get("consent").click();evaljs("window.mockPlayer.opt.events.onReady()");
ids.get("stage").clientWidth=300;ids.get("stage").clientHeight=200;observer();
ok(!evaljs("NekoCinema.detail().enabled"));evaljs("NekoCinema.disconnect()");ok(ids.get("consent").disabled);
const out={checks,status:"PASS",method:"Node VM with mocked DOM/YouTube API; actual JS executed; no network. Browser visual/runtime not tested."};
fs.writeFileSync(path.join(__dirname,"../QA-Web-Model.json"),JSON.stringify(out,null,2));console.log(JSON.stringify(out));
