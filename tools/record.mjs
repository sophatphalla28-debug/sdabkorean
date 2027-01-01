// Records lesson audio with MiniMax (Korean) and Kiri TTS (Khmer).
// Keys come only from the environment: MINIMAX_API_KEY, KIRI_API_KEY. They are never written or printed.
// node tools/record.mjs sample            -> site/samples/ (4 Korean voices + the Khmer voice)
// node tools/record.mjs lessons 1 16      -> site/audio/   (only lines that are not recorded yet)
import fs from 'node:fs';import path from 'node:path';import crypto from 'node:crypto';import os from 'node:os';
import {execFile} from 'node:child_process';import {promisify} from 'node:util';
const run=promisify(execFile),sleep=ms=>new Promise(r=>setTimeout(r,ms));
const ROOT=path.resolve(import.meta.dirname,'..'),OUT=path.join(ROOT,'site/audio');
const CFG=JSON.parse(fs.readFileSync(path.join(ROOT,'config.json'),'utf8'));
const MM=process.env.MINIMAX_URL||'https://api.minimax.io',KI=process.env.KIRI_URL||'https://api.kiritts.com';
const GAP=process.env.GAP_MS?+process.env.GAP_MS:null;
const key=n=>{const v=(process.env[n]||'').trim();if(!v)throw new Error('The secret '+n+' is missing. Add it in Settings > Secrets and variables > Actions.');return v};
class Fatal extends Error{}
let used={ko:0,km:0};

// a "too many requests" answer waits a full minute and is tried many times; other errors a few times
async function retry(f){for(let i=0;;i++){try{return await f()}catch(e){const busy=/429|code 1002|too many/i.test(e.message);if(e instanceof Fatal||i>=(busy?20:6))throw e;await sleep(GAP===null?(busy?60000+Math.random()*15000:4000*2**i):5)}}}
async function minimax(text,voice){
  const r=await fetch(MM+'/v1/t2a_v2',{method:'POST',signal:AbortSignal.timeout(90000),headers:{Authorization:'Bearer '+key('MINIMAX_API_KEY'),'Content-Type':'application/json'},
    body:JSON.stringify({model:CFG.ko.model,text,stream:false,language_boost:'Korean',output_format:'hex',subtitle_enable:true,subtitle_type:'word',
      voice_setting:{voice_id:voice,speed:CFG.ko.speed||1,vol:1,pitch:0},audio_setting:{sample_rate:32000,bitrate:128000,format:'mp3',channel:1}})});
  if(r.status===401||r.status===403)throw new Fatal('MiniMax refused the key (HTTP '+r.status+'). Check MINIMAX_API_KEY.');
  if(!r.ok)throw new Error('MiniMax HTTP '+r.status);
  const j=await r.json(),c=j.base_resp?.status_code;
  if([1004,2049].includes(c))throw new Fatal('MiniMax refused the key (code '+c+'). Check MINIMAX_API_KEY.');
  if(c===1008)throw new Fatal('MiniMax: the balance is empty. Add money, then run again. Finished lines are kept.');
  if([2013,2054,1042].includes(c))throw new Fatal('MiniMax refused the request (code '+c+': '+j.base_resp.status_msg+') for: '+text);
  if(c!==0||!j.data?.audio)throw new Error('MiniMax code '+c+' '+(j.base_resp?.status_msg||''));
  used.ko+=j.extra_info?.usage_characters||0;
  let tok=[];
  if(j.data.subtitle_file)try{tok=tokens(await (await fetch(j.data.subtitle_file,{signal:AbortSignal.timeout(30000)})).json())}catch{}
  return {audio:Buffer.from(j.data.audio,'hex'),tok};
}
async function kiri(text,voice){
  const H={Authorization:'Bearer '+key('KIRI_API_KEY'),'Content-Type':'application/json'};
  const r=await fetch(KI+'/v1/audio/speech',{method:'POST',signal:AbortSignal.timeout(90000),headers:H,body:JSON.stringify({model:CFG.km.model,input:text,voice,response_format:'mp3'})});
  if(!r.ok){const b=await r.json().catch(()=>({})),m=b.error?.message||'';
    if([400,401,402,403,404,422].includes(r.status)||(r.status===429&&/credit/i.test(m)))throw new Fatal('Kiri stopped (HTTP '+r.status+'): '+m);
    throw new Error('Kiri HTTP '+r.status+' '+m)}
  const audio=Buffer.from(await r.arrayBuffer()),id=r.headers.get('x-speech-id');used.km+=text.length;
  let tok=[];
  if(id)try{const w=await fetch(KI+'/v1/audio/speech/'+encodeURIComponent(id)+'/word-timestamps',{method:'POST',headers:H,body:'{}',signal:AbortSignal.timeout(60000)});if(w.ok)tok=tokens(await w.json())}catch{}
  return {audio,tok};
}
// any nested shape -> [[word,startMs,endMs]]
export function tokens(j){
  const out=[];
  (function walk(o){
    if(Array.isArray(o))return o.forEach(walk);
    if(!o||typeof o!=='object')return;
    const t=o.word??(o.timestamped_words||o.words?undefined:o.text);
    if(typeof t==='string'){
      if(typeof o.time_begin==='number')return void out.push([t,o.time_begin,o.time_end]);
      if(typeof o.start==='number')return void out.push([t,o.start*1000,o.end*1000])}
    Object.values(o).forEach(walk);
  })(j);
  return out;
}
// put timed words on the text: [[from,to,startMs,endMs]]
export function align(text,tok,lang){
  let at=0,hit=[];
  for(const [w0,s,e] of tok){const w=w0.trim();if(!w||!/[\p{L}\p{N}]/u.test(w))continue;const i=text.indexOf(w,at);if(i<0||i-at>25)continue;hit.push([i,i+w.length,s,e]);at=i+w.length}
  if(!hit.length)return [];
  if(lang!=='ko')return hit;
  const out=[];for(const m of text.matchAll(/\S+/g)){const a=m.index,b=a+m[0].length,h=hit.filter(x=>x[0]<b&&x[1]>a);if(h.length)out.push([a,b,h[0][2],h.at(-1)[3]])}
  // a whole sentence as one token is no word timing
  return hit.length===1&&out.length>1?[]:out;
}
// cut silence at both ends, same loudness for both voices, small mono mp3
async function finish(buf,file,tok){
  const tmp=path.join(os.tmpdir(),'rec-'+process.pid+'-'+path.basename(file));fs.writeFileSync(tmp,buf);
  try{
    const probe=await run('ffmpeg',['-hide_banner','-i',tmp,'-af','silencedetect=n=-45dB:d=0.12,volumedetect','-f','null','-']);
    const t=probe.stderr,num=(re)=>{const m=re.exec(t);return m?+m[1]:null};
    const d=/Duration: (\d+):(\d+):([\d.]+)/.exec(t),dur=d?d[1]*3600+d[2]*60+ +d[3]:0;
    if(dur<0.15||(num(/max_volume: (-?[\d.]+)/)??-91)<-60)throw new Error('the recording is empty');
    const st=[...t.matchAll(/silence_start: (-?[\d.]+)/g)].map(m=>+m[1]),en=[...t.matchAll(/silence_end: ([\d.]+)/g)].map(m=>+m[1]);
    let from=0,to=dur;
    if(st.length&&st[0]<0.05&&en.length)from=Math.max(0,en[0]-0.06);
    if(st.length&&(en.length<st.length||en.at(-1)>dur-0.06)&&st.at(-1)>from+0.1)to=Math.min(dur,st.at(-1)+0.15);
    const mean=num(/mean_volume: (-?[\d.]+)/),max=num(/max_volume: (-?[\d.]+)/),gain=Math.min(-19-mean,-1-max);
    fs.mkdirSync(path.dirname(file),{recursive:true});
    await run('ffmpeg',['-hide_banner','-loglevel','error','-y','-i',tmp,'-af',`atrim=${from}:${to},asetpts=PTS-STARTPTS,volume=${gain.toFixed(1)}dB,apad=pad_dur=0.12`,'-ac','1','-ar','32000','-b:a','64k','-map_metadata','-1','-f','mp3',file+'.tmp']);fs.renameSync(file+'.tmp',file);
    return tok.map(([a,b,s,e])=>[a,b,Math.max(0,Math.round(s-from*1000)),Math.max(0,Math.round(e-from*1000))]);
  }finally{fs.rmSync(tmp,{force:true})}
}
const voiceOf=g=>g==='ko'?CFG.ko.voice:CFG.km.voice;
const idOf=(g,t)=>crypto.createHash('sha1').update([g,CFG[g].model,voiceOf(g),CFG[g].speed||1,t].join('|')).digest('hex').slice(0,14);
const make=async(g,t,voice,file)=>{const r=await (g==='ko'?minimax:kiri)(t,voice);return finish(r.audio,file,align(t,r.tok,g))};

async function lessons(from,to){
  if(!CFG.ko.voice)throw new Error('Choose the Korean voice first: put its name in config.json');
  const all=JSON.parse(fs.readFileSync(path.join(ROOT,'tools/lines.json'),'utf8')),idx=path.join(OUT,'index.json');
  const db=fs.existsSync(idx)?JSON.parse(fs.readFileSync(idx,'utf8')):{};
  const todo={ko:new Map(),km:new Map()};
  for(const l of all)if(l.n>=from&&l.n<=to){const id=idOf(l.lang,l.text);if(!db[id]||!fs.existsSync(path.join(OUT,id+'.mp3')))todo[l.lang].set(id,l.text)}
  console.log(`To record: Korean ${todo.ko.size} lines, Khmer ${todo.km.size} lines`);
  let fatal=null,done=0;const failed=[];
  const put=(f,t)=>{fs.writeFileSync(f+'.tmp',t);fs.renameSync(f+'.tmp',f)},save=()=>put(idx,JSON.stringify(db));
  async function lane(g){ // starts are spaced to stay under 60 requests a minute, a few run together
    const gap=GAP??(CFG[g].gapMs||1100),jobs=[...todo[g]],live=new Set();
    for(const [id,text] of jobs){
      if(fatal)break;
      while(live.size>=4)await Promise.race(live);
      const p=retry(()=>make(g,text,voiceOf(g),path.join(OUT,id+'.mp3'))).then(w=>{db[id]=w;if(++done%25===0)save();if(done%50===0)console.log(new Date().toISOString().slice(11,16)+' '+done+' lines done')},
        e=>{if(e instanceof Fatal)fatal=fatal||e;else failed.push(g+': '+text+' ('+e.message+')')}).finally(()=>live.delete(p));
      live.add(p);await sleep(gap)}
    await Promise.all(live);
  }
  fs.mkdirSync(OUT,{recursive:true});
  await Promise.all([lane('ko'),lane('km')]);save();
  for(let n=1;n<=16;n++){ // one small list per lesson for the player
    const L=all.filter(l=>l.n===n),m={ko:{},km:{}};let miss=0;
    for(const l of L){const id=idOf(l.lang,l.text);if(db[id])m[l.lang][l.text]=[id,db[id]];else miss++}
    if(miss<L.length)put(path.join(OUT,'lesson-'+n+'.json'),JSON.stringify(m));
    if(n>=from&&n<=to)console.log(`Lesson ${n}: ${L.length-miss} of ${L.length} lines ready`)}
  console.log(`Recorded now: ${done}. MiniMax characters: ${used.ko}. Kiri characters sent: ${used.km}.`);
  failed.slice(0,20).forEach(f=>console.log('Not recorded: '+f));
  if(fatal)throw fatal;
  if(failed.length)throw new Error(failed.length+' lines were not recorded. Run it again: finished lines are kept.');
}
async function sample(){
  const dir=path.join(ROOT,'site/samples');fs.rmSync(dir,{recursive:true,force:true});
  const rows=[];
  for(const v of CFG.ko.candidates){await retry(()=>make('ko',CFG.sample.ko,v,path.join(dir,v+'.mp3')));rows.push(['ko',v]);console.log('Sample ready: '+v)}
  await retry(()=>make('km',CFG.sample.km,CFG.km.voice,path.join(dir,CFG.km.voice+'.mp3')));rows.push(['km',CFG.km.voice]);
  const KH='០១២៣៤៥៦៧៨៩';
  fs.writeFileSync(path.join(dir,'index.html'),`<!DOCTYPE html><html lang="km"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>ជ្រើសរើសសំឡេង</title><style>body{font:18px/1.7 "Noto Sans Khmer",system-ui,sans-serif;max-width:520px;margin:0 auto;padding:20px;background:#17110d;color:#f4e9d2}section{border:1px solid #7a5a22;border-radius:14px;padding:14px;margin:14px 0}audio{width:100%}h2{margin:0 0 4px;font-size:19px;color:#e0b04a}p{margin:0 0 10px}</style><h1>ជ្រើសរើសសំឡេង</h1>${rows.map(([g,v],i)=>`<section><h2>${g==='ko'?'សំឡេងកូរ៉េ '+KH[i+1]:'សំឡេងខ្មែរ'} · ${v}</h2><p lang="${g}">${CFG.sample[g]}</p><audio controls preload="none" src="${v}.mp3"></audio></section>`).join('')}</html>`);
  console.log(`MiniMax characters: ${used.ko}. Kiri characters sent: ${used.km}.`);
}
if(process.argv[1]&&path.resolve(process.argv[1])===path.resolve(import.meta.filename)){
  const [mode,a,b]=process.argv.slice(2);
  try{
    key('MINIMAX_API_KEY');key('KIRI_API_KEY');
    if(mode==='sample')await sample();
    else if(mode==='lessons'){const f=+a||1,t=+b||f;if(f<1||t>16||f>t)throw new Error('Lessons must be from 1 to 16');await lessons(f,t)}
    else throw new Error('Use: sample, or lessons FROM TO');
  }catch(e){console.error('STOPPED: '+e.message);process.exitCode=1}
}
