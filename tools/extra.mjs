// Records the extra Korean lines of the TikTok videos with MiniMax: node tools/extra.mjs  (list: tools/extra.json)
// The key comes only from the environment. It is never written or printed. Lines already in video-audio/ are skipped.
import fs from 'node:fs';import path from 'node:path';
const ROOT=path.resolve(import.meta.dirname,'..'),OUT=path.join(ROOT,'video-audio'),L=JSON.parse(fs.readFileSync(path.join(ROOT,'tools/extra.json'),'utf8'));
const CFG=JSON.parse(fs.readFileSync(path.join(ROOT,'config.json'),'utf8')),key=(process.env.MINIMAX_API_KEY||'').trim();
if(!key){console.error('STOPPED: the secret MINIMAX_API_KEY is missing');process.exit(1)}
const total=L.reduce((a,l)=>a+l.text.length,0);if(L.length>40||total>1200){console.error('STOPPED: too many lines for one run');process.exit(1)}
fs.mkdirSync(OUT,{recursive:true});let used=0,bad=0;
for(const l of L){
  const f=path.join(OUT,l.id.replace(/[^\w-]/g,'')+'.mp3');if(fs.existsSync(f)){console.log('Already there: '+l.id);continue}
  for(let i=0;i<4;i++){
    try{
      const r=await fetch('https://api.minimax.io/v1/t2a_v2',{method:'POST',signal:AbortSignal.timeout(90000),headers:{Authorization:'Bearer '+key,'Content-Type':'application/json'},body:JSON.stringify({model:CFG.ko.model,text:l.text,stream:false,language_boost:'Korean',output_format:'hex',voice_setting:{voice_id:l.voice||CFG.ko.voice,speed:l.speed||1,vol:1,pitch:0},audio_setting:{sample_rate:32000,bitrate:128000,format:'mp3',channel:1}})});
      const j=await r.json(),c=j.base_resp?.status_code;if(c!==0||!j.data?.audio)throw new Error('MiniMax code '+c+' '+(j.base_resp?.status_msg||''));
      fs.writeFileSync(f,Buffer.from(j.data.audio,'hex'));used+=j.extra_info?.usage_characters||0;console.log('Recorded: '+l.id);break;
    }catch(e){console.log(l.id+': '+e.message);if(i===3)bad++;else await new Promise(r=>setTimeout(r,5000*(i+1)))}}
  await new Promise(r=>setTimeout(r,1200))}
console.log('MiniMax characters: '+used);if(bad)process.exitCode=1;
