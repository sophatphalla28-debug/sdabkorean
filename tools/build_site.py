"""Make site/index.html from the app page: swap the Claude voice for recorded audio files.
python3 tools/build_site.py APP.html"""
import re,sys,pathlib
root=pathlib.Path(__file__).resolve().parent.parent
s=open(sys.argv[1],encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:70]);s=s.replace(a,b)
s,k=re.subn(r'<meta name="claude:search"[^>]*>\n?','<meta name="description" content="ស្តាប់កូរ៉េ៖ ស្ដាប់មេរៀនភាសាកូរ៉េជាភាសាខ្មែរ ត្រៀមប្រឡង KIIP (사회통합프로그램) កម្រិត ៣។ ពាក្យ វេយ្យាករណ៍ សន្ទនា រឿង និងតេស្ត។">\n<meta property="og:title" content="ស្តាប់កូរ៉េ · Sdab Korean">\n<meta property="og:description" content="ស្ដាប់មេរៀនភាសាកូរ៉េ ត្រៀមប្រឡង KIIP កម្រិត ៣ ជាភាសាខ្មែរ">\n<meta property="og:type" content="website">\n<meta name="theme-color" content="#17110d">\n<meta property="og:image" content="https://sdabkorean.com/share.png">\n<link rel="icon" href="icon.svg" type="image/svg+xml">\n<link rel="apple-touch-icon" href="icon-180.png">\n<meta name="apple-mobile-web-app-title" content="ស្តាប់កូរ៉េ">\n',s);assert k==1
r('<title>ស្តាប់កូរ៉េ</title>','<title>ស្តាប់កូរ៉េ · Sdab Korean</title>')
SHIM=r'''<script>
/* recorded audio files, with the same controls the player already uses */
const AUD=(()=>{
  const A=new Audio();A.preload='auto';
  let line=()=>{},posf=()=>{},my=0,active=false,warm=false,cur=null,speed=1;const maps={};
  const SIL={300:'silence-300.mp3',1500:'silence-1500.mp3',4000:'silence-4000.mp3',5000:'silence-5000.mp3'};
  const load=n=>maps[n]||(maps[n]=fetch('audio/lesson-'+n+'.json',{cache:'no-cache'}).then(r=>{if(r.status===404)return null;if(!r.ok)throw 0;return r.json()}).catch(()=>{delete maps[n];return undefined}));
  A.addEventListener('timeupdate',()=>{if(active)posf({ms:A.currentTime*1000})});
  function play(url,rate){return new Promise((res,rej)=>{
    const off=()=>{A.onended=A.onerror=A.onpause=null};cur=()=>{off();rej({code:'stopped',reason:'replaced'})};
    A.onended=()=>{off();res()};A.onerror=()=>{off();rej({code:'upstream_error'})};
    A.onpause=()=>{if(!A.ended&&active){off();rej({code:'stopped',reason:'viewer_stopped'})}};
    A.src=url;A.defaultPlaybackRate=rate;A.playbackRate=rate;
    A.play().catch(e=>{if(e&&e.name==='AbortError')return;off();rej({code:e&&e.name==='NotAllowedError'?'blocked':'upstream_error'})});
  })}
  const halt=()=>{my++;active=false;const c=cur;cur=null;if(c)c();A.pause()};
  return {
    onLine(f){line=f},onPosition(f){posf=f},onState(){},
    setRate(r){speed=r;if(active){A.defaultPlaybackRate=r;A.playbackRate=r}},
    time:()=>A.currentTime*1000,
    unlock(){if(warm)return;warm=true;A.src=SIL[300];A.play().catch(()=>{warm=false})},
    async stop(){halt()},
    async pause(ms){halt();const n=my;active=true;try{await play(SIL[ms]||SIL[300],1)}catch(e){if(n!==my)return;if(e.reason==='viewer_stopped')throw e}finally{if(n===my)active=false}},
    async speak(lines,opt){
      halt();const n=my,m=await load(L.n);
      if(n!==my)throw {code:'stopped',reason:'replaced'};
      if(m===null)throw {code:'not_recorded'};
      if(!m)throw {code:'upstream_error'};
      const f=lines.map(l=>{const t=m[l.language]&&m[l.language][l.text.trim()];return t?{url:'audio/'+t[0]+'.mp3',w:t[1]}:null});
      if(!f.some(Boolean))throw {code:'not_recorded'};
      active=true;speed=(opt&&opt.rate)||1;
      try{for(let i=0;i<lines.length;i++){
        if(!f[i])continue;
        for(let k=i+1;k<=i+2;k++)if(f[k])fetch(f[k].url).catch(()=>{});
        lines[i].times=f[i].w;line({line:i,id:lines[i].id,times:f[i].w});
        await play(f[i].url,speed);
        if(n!==my)throw {code:'stopped',reason:'replaced'};
      }}finally{if(n===my)active=false}
      return {};
    }};
})();
window.claude={use:async()=>AUD};
</script>
'''
i=s.index('<script>\nconst W=');s=s[:i]+SHIM+s[i:]
# real word times when a recording has them
r("lineBegin(curLines[+m[2]])","{const l=curLines[+m[2]];if(l){l.times=e.times;lineBegin(l)}}")
r("  if(l.language!=='ko'){markRange(el,at,at+l.show.length);return}\n","""  if(l.times&&l.times.length){const k=l.text.indexOf(l.show);HL.words=l.times.map(t=>({a:t[0]-Math.max(k,0),b:t[1]-Math.max(k,0),s:t[2],e:t[3]})).filter(w=>w.a>=0&&w.b<=l.show.length);
    if(HL.words.length&&(k>=0||l.show===l.text)){HL.timed=true;tickHL();hlTimer=setInterval(tickHL,60);return}HL.words=[]}
  if(l.language!=='ko'){markRange(el,at,at+l.show.length);return}
""")
r("  const now=performance.now();\n  const el=HL.pos","""  if(HL.timed){const t=AUD.time();let i=-1;HL.words.forEach((w,k)=>{if(t>=w.s-40)i=k});if(i>=0&&i!==HL.last){HL.last=i;const w=HL.words[i];markRange(HL.el,HL.at+w.a,HL.at+w.b)}return}
  const now=performance.now();
  const el=HL.pos""")
# story stays Korean voice only
r("if(S.km&&q.km&&q.tag!=='រូបមន្ត')","if(S.km&&q.km&&q.sec!=='s'&&q.tag!=='រូបមន្ត')")
# silent files instead of timers, so the lesson keeps going with the screen off
r("pos=b.next;await sleep(b.pause);","pos=b.next;try{await T.pause(b.pause)}catch(e){if(live())stop();return}")
r("  try{if(navigator.wakeLock)lock=await navigator.wakeLock.request('screen')}catch(e){}\n","")
r("$('play').onclick=()=>{unlockPhone();","$('play').onclick=()=>{AUD.unlock();")
r("  run();\n}\nfunction stop(m){","  media();run();\n}\nfunction stop(m){")
r("function show(){\n  const q=queue[idx];\n","function show(){\n  const q=queue[idx];if(playing)media();\n")
r("let shownSec=null,ansOpen=false,ansFor=null;\n","""let shownSec=null,ansOpen=false,ansFor=null;
function media(){const m=navigator.mediaSession,q=queue[idx];if(!m||!q)return;
  try{m.metadata=new MediaMetadata({title:(q.short||q.ko).slice(0,80),artist:'ស្តាប់កូរ៉េ · '+lname(L)});m.playbackState=playing?'playing':'paused'}catch(e){}}
try{const m=navigator.mediaSession;if(m){m.setActionHandler('play',()=>{if(!playing)start()});m.setActionHandler('pause',()=>{if(playing)stop()});m.setActionHandler('nexttrack',()=>jump(idx+1));m.setActionHandler('previoustrack',()=>jump(idx-1))}}catch(e){}
""")
r("const M_CL='កំពុងអាន... (សំឡេង Claude)';","const M_CL='កំពុងអាន...';")
r("        if(c==='not_granted'){","""        if(c==='not_recorded'){stop('មេរៀននេះមិនទាន់មានសំឡេងទេ។ សូមជ្រើសរើសមេរៀនផ្សេង។');return}
        if(c==='blocked'){stop('សូមចុច «ចាប់ផ្ដើមស្ដាប់» ម្ដងទៀត។');return}
        if(c==='not_granted'){""")
r("'សំឡេង Claude មានបញ្ហាបណ្ដោះអាសន្ន ('+c+')។","'អ៊ីនធឺណិត ឬសំឡេងមានបញ្ហា។")
s=re.sub(r"const mWait=ms=>.*\n","const mWait=()=>'';\n",s)
# voice choice is gone: one recorded voice per language
s,k=re.subn(r'  <div class="row" id="voices">.*?</div>\n  <p id="vnote"[^\n]*\n','',s,flags=re.S);assert k==1
s,k=re.subn(r"\$\('voices'\)\.onclick=async.*?\n\n(?=/\* ---- quiz)",'\n',s,flags=re.S);assert k==1
r("if(!playing&&$('quizView').hidden)speak([{text:'이 속도로 읽어요.',language:'ko',lang:'ko-KR',rate:S.rate}]).catch(()=>{})","")
r("function oSay(t,el){if(playing)stop();","function oSay(t,el){if(playing)stop();AUD.unlock();")
# the site's own logo, on the left of the name; the texts stay centred
s,k=re.subn(r'<svg class="towers".*?</svg>','',s,count=1,flags=re.S);assert k==1
r('<div class="hspace" aria-hidden="true"></div>','')
r('<h1>ស្តាប់កូរ៉េ</h1>','<img class="logo" src="logo.svg" width="92" height="98" alt="">\n  <h1>ស្តាប់កូរ៉េ</h1>')
r('header .site{','header .hrow{position:relative}\nheader .logo{position:absolute;left:max(0px,calc(50% - 176px));top:22px;width:min(82px,21vw);height:auto}\nheader .site{')
r('font-size:32px;margin:0;padding-top:8px;','font-size:32px;margin:0;padding-top:8px;')
r("artist:'ស្តាប់កូរ៉េ · '+lname(L)","artwork:[{src:'icon-512.png',sizes:'512x512',type:'image/png'}],artist:'ស្តាប់កូរ៉េ · '+lname(L)")
# 2027-01-02: new name, day/night button, centred texts, no lesson title in the header
r('<title>ស្តាប់កូរ៉េ · Sdab Korean</title>','<title>SdabKorean</title>')
r('content="ស្តាប់កូរ៉េ · Sdab Korean"','content="SdabKorean"')
r('content="ស្តាប់កូរ៉េ៖ ','content="SdabKorean៖ ')
r('name="apple-mobile-web-app-title" content="ស្តាប់កូរ៉េ"','name="apple-mobile-web-app-title" content="SdabKorean"')
r("artist:'ស្តាប់កូរ៉េ · '+lname(L)","artist:'SdabKorean · '+lname(L)")
r('<img class="logo" src="logo.svg" width="92" height="98" alt="">\n  <h1>ស្តាប់កូរ៉េ</h1>',"""<span class="logo" aria-hidden="true"></span>
  <button id="modeBtn" type="button"><svg class="sun" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4.5"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.900 4.900l2.100 2.100M17 17l2.100 2.100M4.900 19.100L7 17M17 7l2.100-2.100"/></svg><svg class="moon" viewBox="0 0 24 24" aria-hidden="true"><path d="M20 14.500A8.500 8.500 0 0 1 9.500 4a8.500 8.500 0 1 0 10.500 10.500z"/></svg></button>
  <h1>SdabKorean</h1>""")
s,k=re.subn(r'  <p id="lsub">.*?</p>\n','',s);assert k==1
s,k=re.subn(r"  \$\('lsub'\)\.innerHTML='';[^\n]*\n",'',s);assert k==1
s,k=re.subn(r'#lsub[^\n]*\n','',s);assert k==3,k
r('width:min(82px,21vw);height:auto}',"""width:min(82px,21vw);aspect-ratio:506/544;background:var(--accent);-webkit-mask:url(logo.svg) center/contain no-repeat;mask:url(logo.svg) center/contain no-repeat}
#modeBtn{position:absolute;right:max(0px,calc(50% - 176px));top:14px;width:44px;height:44px;padding:0;display:grid;place-items:center;border:1px solid var(--edge);border-radius:50%;background:var(--card);color:var(--accent);cursor:pointer}
#modeBtn svg{width:22px;height:22px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
#modeBtn .moon{fill:currentColor;stroke:none}
:root:not([data-mode="dark"]) #modeBtn .sun,:root[data-mode="dark"] #modeBtn .moon{display:none}
.now .tag{align-self:center}
.now #ko:not(.long),.now #km:not(.long),.now #count{text-align:center}
#msg{text-align:center}""")
r('header h1{font-size:32px;','header h1{font-size:clamp(23px,7.4vw,31px);')
r(':root[data-skin] header h1,:root[data-skin] .tabs button{font-family:var(--kmt);font-weight:400;letter-spacing:.01em}',':root[data-skin] .tabs button{font-family:var(--kmt);font-weight:400;letter-spacing:.01em}\n:root[data-skin] header h1{font-weight:700;letter-spacing:-.01em}')
r('header .site{margin:0;font-size:14px;line-height:1.7;opacity:.85}','header .site{margin:0;font-size:14px;line-height:1.7;color:var(--ink)}')
# day or night: night is the default, and the choice is kept on this phone
r('<meta name="theme-color" content="#17110d">','''<meta name="theme-color" content="#16110c">
<script>
(()=>{const R=document.documentElement;let t=null;try{t=localStorage.getItem('sdabMode')}catch(e){}
  if(t!=='light')t='dark';
  const put=()=>{const m=t;R.dataset.theme=R.dataset.mode=m;document.querySelector('meta[name=theme-color]').content=m==='dark'?'#16110c':'#f4ead8';
    const b=document.getElementById('modeBtn');if(b){const x=m==='dark'?'ប្ដូរទៅពណ៌ថ្ងៃ':'ប្ដូរទៅពណ៌យប់';b.setAttribute('aria-label',x);b.title=x}};
  put();
  document.addEventListener('DOMContentLoaded',()=>{put();document.getElementById('modeBtn').onclick=()=>{t=R.dataset.mode==='dark'?'light':'dark';try{localStorage.setItem('sdabMode',t)}catch(e){}put()}});
})();
</script>''')
# the number counts inside its own section, like the list below
s,k=re.subn(r"\$\('count'\)\.textContent=[^;]*;","{const own=queue.filter(x=>x.sec===q.sec);$('count').textContent=(own.indexOf(q)+1)+' / '+own.length;}",s);assert k==1,k
# the color theme in use, night and day
import sys as _s;_s.path.insert(0,str(root/'tools'))
from themes import P
css=''
for k,t in (('n','dark'),('d','light')):
    v=P[k];css+=':root[data-skin="angkor"][data-mode="%s"][data-theme="%s"]{--bg:%s;--card:%s;--ink:%s;--muted:%s;--line:%s;--accent:%s;--accent-ink:%s;--soft:%s;--blue:%s;--edge:%s;--hl:%s;--logo:%s}\n'%(t,t,*[v[x] for x in('bg','card','ink','muted','line','accent','ai','soft','blue','edge','hl','logo')])
r('.hl{color:#e5484d}','.hl{color:var(--hl,#e5484d)}')
r('background:var(--accent);-webkit-mask:url(logo.svg)','background:var(--logo,var(--accent));-webkit-mask:url(logo.svg)')
css+='#list li.head button,#list li.head button .n,#list li.head button .car{color:var(--ink)}\n#list li.head button{font-size:14px}\n#list li.head button .n{font-size:13px}\n'
j=s.index('</style>',s.rindex('#list li.head button .n{'));s=s[:j]+css+s[j:]
r('<meta name="theme-color" content="#16110c">','<meta name="theme-color" content="%s">'%P['n']['bg'])
r("m==='dark'?'#16110c':'#f4ead8'","m==='dark'?'%s':'%s'"%(P['n']['bg'],P['d']['bg']))
# levels 3, 4 and 5. Level 3 lessons have n 1-16, level 4 gets n 401-416 and level 5 n 501 and up (also used for their sound files)
r("""  <div class="lnav" id="nav1">""","""  <div class="lvl" id="lvl" role="group" aria-label="កម្រិត"></div>
  <div class="lnav" id="nav1">""")
r("""<div class="tabs">
  <button id="tabL\"""","""<div id="soon" hidden><b id="soonT"></b><p>មេរៀនថ្មីៗនឹងមកដល់ឆាប់ៗនេះ។ ពេលនេះ អ្នកអាចរៀនកម្រិត 3 សិន។</p><button type="button" id="soonGo">រៀនកម្រិត 3</button></div>
<div class="tabs">
  <button id="tabL\"""")
r("const KH=n=>String(n).replace(/\\d/g,d=>'០១២៣៤៥៦៧៨៩'[d]);","const KH=n=>String(n);\nconst lvOf=l=>l.n>100?Math.floor(l.n/100):3;const LEVELS=[3,4,5];let LV=3;")
r("const lname=(l)=>'មេរៀន '+KH(l.n)+","const lname=(l)=>'មេរៀន '+(l.n%100)+")
r("  $('ltitle').lastChild.textContent='កម្រិត ៣ · មេរៀន '+KH(L.n);\n","  LV=S.lv=lvOf(L);S.last=S.last||{};S.last[LV]=i;save();soon(false);\n  $('ltitle').lastChild.textContent='កម្រិត '+LV+' · មេរៀន '+(L.n%100);\n")
r("  LESSONS.forEach((l,i)=>{const b=document.createElement('button');","  LESSONS.forEach((l,i)=>{if(lvOf(l)!==LV)return;const b=document.createElement('button');")
r("function renderNav(){\n","""function soon(on){document.querySelector('main').classList.toggle('soon',on);$('soon').hidden=!on}
function pickLevel(v){
  const first=LESSONS.findIndex(l=>lvOf(l)===v);closeDD();
  if(first>=0){const k=S.last&&S.last[v];loadLesson(k!==undefined&&LESSONS[k]&&lvOf(LESSONS[k])===v?k:first);return}
  if(playing)stop();LV=v;$('soonT').textContent='មេរៀនកម្រិត '+v+' កំពុងរៀបចំ';$('ltitle').lastChild.textContent='កម្រិត '+v;soon(true);renderLevels();
}
function renderLevels(){const g=$('lvl');g.textContent='';LEVELS.forEach(v=>{const b=document.createElement('button');b.type='button';b.textContent='កម្រិត '+v;b.setAttribute('aria-pressed',v===LV);b.onclick=()=>{if(v!==LV)pickLevel(v)};g.appendChild(b)})}
$('soonGo').onclick=()=>pickLevel(3);
function renderNav(){
  renderLevels();
""")
css="""#ko,#qko,#omodel,#qpass{word-break:keep-all}
.lvl{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));margin-top:10px;border-bottom:1px solid var(--edge)}
.lvl button{border:0;border-bottom:3px solid transparent;margin-bottom:-1px;background:none;border-radius:0;min-height:46px;padding:8px 2px;font-size:17px;color:var(--muted)}
.lvl button[aria-pressed="true"]{color:var(--ink);border-bottom-color:var(--logo);font-weight:600}
.lvl+.lnav{margin-top:14px}
main.soon .tabs,main.soon .view,main.soon #nav1{display:none}
#soon{background:var(--card);border:1px solid var(--edge);border-radius:14px;padding:26px 18px;text-align:center}
#soon[hidden]{display:none}
#soon b{font-size:18px}
#soon p{margin:8px 0 16px;color:var(--muted)}
#soon button{background:var(--accent);color:var(--accent-ink);border:0;border-radius:999px;padding:11px 22px;font-size:16px;font-weight:600}
"""
j=s.index('</style>',s.rindex('#list li.head button .n{'));s=s[:j]+css+s[j:]
# numbers are written 1 2 3, not with Khmer digits. Old recordings are listed with Khmer digits, so look for both
s=s.translate({0x17E0+d:str(d) for d in range(10)})
r("const t=m[l.language]&&m[l.language][l.text.trim()];","const q=m[l.language]||{},x=l.text.trim(),t=q[x]||q[x.replace(/\\d/g,d=>String.fromCharCode(0x17E0+ +d))];")
r('<meta property="og:type" content="website">','<meta property="og:type" content="website">\n<meta property="og:url" content="https://sdabkorean.com/">\n<link rel="canonical" href="https://sdabkorean.com/">')
# the user's own website name, Facebook and TikTok at the bottom (2027-01-02)
r('<p class="disc">','<nav id="own" aria-label="SdabKorean"><a class="site" href="https://sdabkorean.com/">sdabkorean.com</a><a href="https://www.facebook.com/sdabkorean" target="_blank" rel="noopener" aria-label="Facebook: sdabkorean"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="#0866ff" d="M9.101 23.691v-7.98H6.627v-3.667h2.474v-1.58c0-4.085 1.848-5.978 5.858-5.978.401 0 .955.042 1.468.103a8.68 8.68 0 0 1 1.141.195v3.325a8.623 8.623 0 0 0-.653-.036 26.805 26.805 0 0 0-.733-.009c-.707 0-1.259.096-1.675.309a1.686 1.686 0 0 0-.679.622c-.258.42-.374.995-.374 1.752v1.297h3.919l-.386 2.103-.287 1.564h-3.246v8.245C19.396 23.238 24 18.179 24 12.044c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.628 3.874 10.35 9.101 11.647Z"/></svg></a><a href="https://www.tiktok.com/@sdabkorean" target="_blank" rel="noopener" aria-label="TikTok: sdabkorean"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12.525.02c1.31-.02 2.61-.01 3.91-.02.08 1.53.63 3.09 1.75 4.17 1.12 1.11 2.7 1.62 4.24 1.79v4.03c-1.44-.05-2.89-.35-4.2-.97-.57-.26-1.1-.59-1.62-.93-.01 2.92.01 5.84-.02 8.75-.08 1.4-.54 2.79-1.35 3.94-1.31 1.92-3.58 3.17-5.91 3.21-1.43.08-2.86-.31-4.08-1.03-2.02-1.19-3.44-3.37-3.65-5.71-.02-.5-.03-1-.01-1.49.18-1.9 1.12-3.72 2.58-4.96 1.66-1.44 3.98-2.13 6.15-1.72.02 1.48-.04 2.96-.04 4.44-.99-.32-2.15-.23-3.02.37-.63.41-1.11 1.04-1.36 1.75-.21.51-.15 1.07-.14 1.61.24 1.64 1.82 3.02 3.5 2.87 1.12-.01 2.19-.66 2.77-1.61.19-.33.4-.67.41-1.06.1-1.79.06-3.57.07-5.36.01-4.03-.01-8.05.02-12.07z"/></svg></a></nav>\n<p class="disc">')
own="""#own{display:flex;flex-wrap:wrap;justify-content:center;gap:16px;margin-top:22px;text-align:center}
#own a{display:grid;place-items:center;width:60px;height:60px;border:1px solid var(--edge);border-radius:50%;background:var(--card);color:var(--ink);text-decoration:none}
#own svg{width:30px;height:30px;display:block}
#own .site{width:100%;height:auto;border:0;background:none;color:var(--logo);font-size:19px;font-weight:600;padding:4px;margin-bottom:-4px}
"""
j=s.index('</style>',s.rindex('#list li.head button .n{'));s=s[:j]+own+s[j:]
assert 'Claude' not in re.sub(r'/\*.*?\*/','',s),[m.group(0) for m in re.finditer('.{30}Claude.{30}',s)]
(root/'site/index.html').write_text(s,encoding='utf-8')
print('site/index.html',len(s))
