// Deterministic DOM-contract smoke for native cockpit code; no network, SDK or audio.
import assert from "node:assert/strict";
import fs from "node:fs";
import vm from "node:vm";
class Element {
  constructor(){this.hidden=true;this.style={};this.children=[];this.disabled=false;this.attrs={};this.textContent="";this.classList={add(){}};}
  setAttribute(k,v){this.attrs[k]=v;}
  replaceChildren(){this.children=[];}
  appendChild(el){this.children.push(el);}
  querySelectorAll(){return this.children;}
}
const response=(state,ok=true)=>({ok,json:async()=>state});
const lanes=["auto","voicestudio","grok","openai","rime","elevenlabs"].map(lane=>({lane,label:lane.toUpperCase(),ready:lane==="auto",note:lane==="auto"?"Legacy fallback":"Not configured"}));
const state=lane=>({...lanes.find(x=>x.lane===lane),lanes});
for(const path of ["agent/index.html","index.html","static/index.html"]){
  const html=fs.readFileSync(new URL("../"+path,import.meta.url),"utf8");
  const ui=html.slice(html.indexOf("let voiceLaneState="),html.indexOf('$("#setClose").onclick'));
  const rtc=html.slice(html.indexOf("async function startRealtime()"),html.indexOf("function stopRealtime()"));
  const elements=new Map();let calls=[],messages=[],pending=[];
  const window={__barsDemoMode:false};
  const context=vm.createContext({
    window,$(id){if(!elements.has(id))elements.set(id,new Element());return elements.get(id);},
    document:{createElement:()=>new Element()},
    fetch(path,opts){calls.push({path,opts});assert.ok(pending.length,"unexpected API request");return pending.shift();},
    tx:(_who,message)=>messages.push(message),rtcLive:false,
  });
  vm.runInContext(ui+rtc,context);
  const pill=context.$("#voiceLaneBtn"),group=context.$("#voiceLaneGroup"),note=context.$("#voiceLaneNote");
  assert.equal(pill.hidden,true);
  pending.push(Promise.resolve(response(null,false)));
  await vm.runInContext("loadVoiceLanes()",context);
  assert.equal(pill.hidden,true,"unsupported API stays hidden");
  window.__barsDemoMode=true;
  const before=calls.length;
  await vm.runInContext("loadVoiceLanes()",context);
  assert.equal(calls.length,before,"public demo does not fetch owner voice state");
  window.__barsDemoMode=false;
  pending.push(Promise.resolve(response(state("auto"))));
  await vm.runInContext("loadVoiceLanes()",context);
  assert.equal(pill.hidden,false);
  assert.match(pill.textContent,/AUTO/);
  assert.equal(group.children.length,6);
  let finish;
  pending.push(new Promise(resolve=>{finish=resolve;}));
  const grok=group.children.find(el=>el.textContent==="GROK");
  const openai=group.children.find(el=>el.textContent==="OPENAI");
  const selecting=grok.onclick();
  assert.ok(group.children.every(el=>el.disabled));
  const selectingCalls=calls.length;
  await openai.onclick();
  assert.equal(calls.length,selectingCalls,"only one pending switch");
  assert.deepEqual(JSON.parse(calls.at(-1).opts.body),{lane:"grok"});
  finish(response(state("grok")));await selecting;
  assert.match(pill.textContent,/GROK/);
  assert.match(note.textContent,/SET KEY/);
  assert.ok(group.children.every(el=>!el.disabled));
  const rtBefore=calls.length;
  await vm.runInContext("startRealtime()",context);
  assert.equal(calls.length,rtBefore,"browser refuses Grok waveform token mint");
  pending.push(Promise.resolve(response(state("openai"))));
  await group.children.find(el=>el.textContent==="OPENAI").onclick();
  pending.push(Promise.resolve(response({provider:"grok",transport:"websocket",value:"inert-test-token"})));
  await vm.runInContext("startRealtime()",context);
  assert.deepEqual(JSON.parse(calls.at(-1).opts.body),{provider:"openai"});
  assert.match(messages.at(-1),/OpenAI WebRTC token not confirmed/);
  pending.push(Promise.resolve(response(null,false)));
  await vm.runInContext("loadVoiceLanes()",context);
  assert.equal(pill.hidden,true,"API unavailable hides stale status");
  console.log(path+": hidden unavailable/demo, single-flight switch, provider-bound realtime safe");
}
