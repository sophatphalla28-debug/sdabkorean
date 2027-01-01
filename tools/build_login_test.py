#!/usr/bin/env python3
"""Makes site/login-test.html: the real page plus a pretend login, payment chat and Approve button. Nothing is real in it."""
import pathlib
root=pathlib.Path(__file__).resolve().parents[1]
s=(root/'site/index.html').read_text(encoding='utf-8')
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:70]);s=s.replace(a,b)
r('<title>SdabKorean</title>','<title>SdabKorean (TEST)</title>\n<meta name="robots" content="noindex,nofollow">')
s=s.replace("'kiipTest'","'kiipLoginTest'")
r('  <div class="lvl" id="lvl"','  <div id="acct"></div>\n  <div class="lvl" id="lvl"')
r('<main>','<div id="testbar"><span><b>TEST</b> · សាកល្បងប៉ុណ្ណោះ មិនមែនបង់ប្រាក់ពិតទេ</span><button type="button" id="tReset">ចាប់ផ្ដើមឡើងវិញ</button></div>\n<main>')
r('<div id="soon" hidden>','<div id="gate" hidden></div>\n<div id="soon" hidden>')
css='''<style>
#testbar{display:flex;justify-content:space-between;align-items:center;gap:10px;background:#7a2e12;color:#fff;padding:8px 14px;padding-top:calc(8px + env(safe-area-inset-top));font-size:13px;line-height:1.5}
#testbar button{background:#fff;color:#5c210c;border:0;border-radius:999px;padding:7px 12px;font-size:13px;white-space:nowrap}
#acct{display:flex;align-items:center;gap:10px;margin-top:14px;padding:8px 8px 8px 14px;border:1px solid var(--edge);border-radius:999px;background:var(--card);font-size:14px;line-height:1.5;text-align:left}
#acct .who{flex:1;min-width:0}#acct .who b{display:block;font-weight:600}#acct .who small{display:block;font-size:12.5px;color:var(--muted)}
#acct .av{flex:none;width:36px;height:36px;border-radius:50%;background:var(--logo);color:var(--bg);display:grid;place-items:center;font-weight:700;margin-left:-6px}
#acct button{flex:none;border-radius:999px;padding:9px 16px;font-size:14px;border:1px solid var(--edge);background:none;color:var(--ink)}
#acct button.main{background:var(--accent);color:var(--accent-ink);border-color:var(--accent);font-weight:600}
main.lock .tabs,main.lock .view,main.lock #soon{display:none}
#gate{background:var(--card);border:1px solid var(--edge);border-radius:14px;padding:24px 16px;text-align:center;line-height:1.7}
#gate[hidden]{display:none}
#gate h2{font-size:19px;margin:0 0 6px;line-height:1.5}#gate p{margin:0 0 14px;font-size:15px;color:var(--muted)}
#gate .lk1{font-size:34px;line-height:1.2;margin-bottom:8px}
#gate .go{display:block;width:100%;background:var(--accent);color:var(--accent-ink);border:1px solid var(--accent);border-radius:999px;padding:13px 16px;font-size:16px;font-weight:600;margin-top:10px}
#gate .alt{display:block;width:100%;background:none;color:var(--ink);border:1px solid var(--edge);border-radius:999px;padding:12px 16px;font-size:15px;margin-top:10px}
#gate .fine{font-size:13px;margin:14px 0 0}
#gate .plan{display:flex;width:100%;align-items:center;gap:12px;text-align:left;background:var(--bg);border:1px solid var(--edge);border-radius:14px;padding:13px 14px;margin-top:10px;color:var(--ink);font-size:16px}
#gate .plan span{flex:1;min-width:0}#gate .plan small{display:block;font-size:13px;color:var(--muted)}#gate .plan b{white-space:nowrap;font-size:17px}
#gate .plan.best{border:2px solid var(--logo)}#gate .plan.best small{color:var(--logo)}
#gate .chat{display:flex;flex-direction:column;gap:8px;text-align:left;margin-top:12px}
#gate .msg{max-width:88%;background:var(--soft);border-radius:14px 14px 14px 4px;padding:10px 13px;font-size:15px}
#gate .msg.me{align-self:flex-end;border-radius:14px 14px 4px 14px;background:var(--accent);color:var(--accent-ink)}
#gate .msg .row{display:flex;justify-content:space-between;gap:12px;border-top:1px solid var(--edge);padding:5px 0}
#gate .pic{display:grid;place-items:center;height:92px;border:1px dashed currentColor;border-radius:10px;font-size:13px;margin:6px 0;text-align:center}
#gate .own{border:2px solid var(--logo);border-radius:14px;padding:14px;margin-top:16px;text-align:left;font-size:15px}
#gate .own h3{margin:0 0 8px;font-size:15px;color:var(--logo)}
#gate .two{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:12px}
#gate .two button{border:0;border-radius:12px;padding:13px 6px;font-size:16px;font-weight:600;color:#fff;background:#1c7c43}#gate .two button+button{background:#b3392c}
#gate .warn{font-size:13.5px;color:var(--muted);margin:10px 0 0}
</style>
'''
js=r'''<script>
(()=>{
const KEY='sdabLoginTest',FREE=3,PRICE={3:29000,4:39000,5:49000,all:99000},USER={name:'Sok Dara',mail:'sokdara@example.com'};
let T={in:false,own:[],step:'',plan:null,want:null};try{T=Object.assign(T,JSON.parse(localStorage.getItem(KEY)||'{}'))}catch(e){}
const keep=()=>{try{localStorage.setItem(KEY,JSON.stringify(T))}catch(e){}};
const won=n=>n.toLocaleString('en-US')+' វ៉ុន';
const has=v=>T.in&&T.own.includes(v);
const open=l=>has(lvOf(l))||(lvOf(l)===3&&l.n<=FREE);
const cost=p=>p==='all'?PRICE.all-T.own.reduce((a,v)=>a+PRICE[v],0):PRICE[p];
const pname=p=>p==='all'?'គ្រប់កម្រិត (3 + 4 + 5)':'កម្រិត '+p;
const load0=loadLesson,pick0=pickLevel,nav0=renderNav,main=document.querySelector('main'),G=$('gate');
function acct(){const a=$('acct');
  if(!T.in)a.innerHTML='<div class="who"><b>មេរៀន 1-3 រៀនឥតគិតថ្លៃ</b><small>ចូលគណនី ដើម្បីរៀនមេរៀនទាំងអស់</small></div><button class="main" type="button">ចូលគណនី</button>';
  else a.innerHTML='<div class="av">S</div><div class="who"><b>'+USER.name+'</b><small>'+(T.own.length?'បានទិញ៖ កម្រិត '+T.own.join(', ')+' ✓':'គណនីឥតគិតថ្លៃ')+'</small></div><button type="button">ចេញ</button>';
  a.querySelector('button').onclick=()=>{if(T.in){T.in=false;T.step='';keep();acct();renderNav();if(!open(L)||main.classList.contains('lock'))load0w(0);return}T.step='login';keep();gate()}}
function shut(){main.classList.remove('lock');G.hidden=true}
function load0w(i){shut();load0(i)}
function title(){const w=T.want;return !w?'':w.n?'កម្រិត '+w.lv+' · មេរៀន '+w.n:'កម្រិត '+w.lv}
function gate(){
  if(playing)stop();closeDD();soon(false);main.classList.add('lock');G.hidden=false;
  if(!T.in)T.step='login';else if(!T.step||T.step==='login')T.step='plans';keep();
  const on=(q,f)=>G.querySelectorAll(q).forEach(b=>b.onclick=()=>f(b));
  const back='<button class="alt" type="button" data-b>ត្រឡប់ទៅមេរៀនឥតគិតថ្លៃ</button>';
  if(T.step==='login'){
    G.innerHTML='<div class="lk1" aria-hidden="true">🔒</div><h2>'+(title()?title()+' ត្រូវការគណនី':'ចូលគណនី SdabKorean')+'</h2><p>ចូលគណនីម្ដង រួចរៀនបន្តបានគ្រប់ទូរស័ព្ទ។ មិនចាំបាច់បង្កើតពាក្យសម្ងាត់ថ្មីទេ។</p><button class="go" type="button" data-g>បន្តជាមួយ Google</button>'+back+'<p class="fine">យើងរក្សាទុកតែឈ្មោះ និងអ៊ីមែលរបស់អ្នកប៉ុណ្ណោះ។</p>';
    on('[data-g]',()=>{T.in=true;T.step='';keep();acct();renderNav();if(T.want)gate();else load0w(S.lesson&&open(LESSONS[S.lesson])?S.lesson:0)});
  }else if(T.step==='plans'){
    const ps=[3,4,5].filter(v=>!has(v)).concat(T.own.length<2?['all']:[]);
    G.innerHTML='<div class="lk1" aria-hidden="true">🔒</div><h2>'+(title()?'បើក '+title():'ជ្រើសរើសកម្រិត')+'</h2><p>បង់ម្ដង រៀនបានគ្មានថ្ងៃផុតកំណត់ ដរាបណា SdabKorean នៅបើកដំណើរការ។</p>'+ps.map(p=>{const c=cost(p),sep=[3,4,5].filter(v=>!has(v)).reduce((a,v)=>a+PRICE[v],0);return '<button type="button" class="plan'+(p==='all'?' best':'')+'" data-p="'+p+'"><span>'+pname(p)+'<small>'+(p==='all'?'ចំណេញ '+won(sep-c):'មេរៀន និងតេស្តទាំងអស់')+'</small></span><b>'+won(c)+'</b></button>'}).join('')+back+'<p class="fine">មេរៀននេះសម្រាប់ហាត់រៀនប៉ុណ្ណោះ មិនជំនួសថ្នាក់ផ្លូវការរបស់ 사회통합프로그램 ទេ។</p>';
    on('[data-p]',b=>{T.plan=b.dataset.p==='all'?'all':+b.dataset.p;T.step='chat';keep();gate();G.scrollIntoView({block:'start'})});
  }else{
    const st=T.step,sent=st!=='chat'&&st!=='no',c=cost(T.plan);
    const price=st==='ok'?T.paid:c;
    G.innerHTML='<h2>✈ បង់ប្រាក់តាម Telegram</h2><p>នេះជារបៀបដែល bot ឆ្លើយដោយស្វ័យប្រវត្តិ</p><div class="chat">'
     +'<div class="msg">សួស្ដី '+USER.name+' 👋<br>អ្នកបានជ្រើស៖ <b>'+pname(T.plan)+'</b><br>តម្លៃ៖ <b>'+won(price)+'</b></div>'
     +'<div class="msg">សូមផ្ទេរប្រាក់មក៖<div class="row"><span>ធនាគារ</span><b>TEST BANK</b></div><div class="row"><span>លេខគណនី</span><b>000-000-000000</b></div><div class="row"><span>ឈ្មោះ</span><b>TEST</b></div><div class="pic">KHQR របស់ ACLEDA<br>នឹងនៅទីនេះ</div></div>'
     +'<div class="msg">បន្ទាប់ពីផ្ទេរប្រាក់ សូមផ្ញើរូបភាពបង់ប្រាក់ និងឈ្មោះអ្នកផ្ទេរ។</div>'
     +(st==='no'?'<div class="msg">❌ យើងរកមិនឃើញប្រាក់ទេ។ សូមពិនិត្យ ហើយផ្ញើរូបភាពម្ដងទៀត។</div>':'')
     +(sent?'<div class="msg me"><div class="pic">🖼 រូបភាពបង់ប្រាក់<br>(ឧទាហរណ៍)</div>ឈ្មោះអ្នកផ្ទេរ៖ SOK DARA</div><div class="msg">បានទទួលហើយ 🙏 យើងនឹងពិនិត្យក្រោយម៉ោង 6 ល្ងាច។</div>':'')
     +(st==='ok'?'<div class="msg">🎉 '+pname(T.plan)+' របស់អ្នកបើកហើយ! សូមរីករាយក្នុងការរៀន។</div>':'')+'</div>'
     +(!sent?'<button class="go" type="button" data-s>🖼 ផ្ញើរូបភាពបង់ប្រាក់ (សាកល្បង)</button><button class="alt" type="button" data-k>ប្ដូរកម្រិត</button>':'')
     +(st==='wait'?'<div class="own"><h3>👤 អ្វីដែលអ្នក (ម្ចាស់) ឃើញក្នុង Telegram</h3><b>'+USER.name+'</b> · '+USER.mail+'<br>'+pname(T.plan)+' · <b>'+won(price)+'</b><br>ឈ្មោះអ្នកផ្ទេរ៖ SOK DARA<div class="two"><button type="button" data-y>✅ Approve</button><button type="button" data-n>❌ Reject</button></div><p class="warn">⚠ មើលប្រាក់ក្នុង app ធនាគារជាមុនសិន មុនចុច Approve។</p></div>':'')
     +(st==='ok'?'<button class="go" type="button" data-l>▶ ចាប់ផ្ដើមរៀន</button>':'');
    const to=(x)=>{T.step=x;keep();gate();const z=G.querySelector('.own,[data-l],[data-s]');if(z)z.scrollIntoView({block:'center',behavior:'smooth'})};
    on('[data-s]',()=>to('wait'));on('[data-k]',()=>{T.step='plans';keep();gate()});on('[data-n]',()=>to('no'));
    on('[data-y]',()=>{T.paid=c;T.own=(T.plan==='all'?[3,4,5]:T.own.concat(T.plan)).sort();to('ok');acct();renderNav()});
    on('[data-l]',()=>{const w=T.want,p=T.plan;T.step='';T.want=null;keep();
      let i=w&&w.n?LESSONS.findIndex(l=>lvOf(l)===w.lv&&l.n%100===w.n):-1;if(i<0||!open(LESSONS[i]))i=-1;
      if(i>=0)load0w(i);else if(p!=='all'&&p>3)pickLevel(p);else load0w(has(3)?FREE:0);scrollTo(0,0)});
  }
  if(T.want){const l=T.want.n&&LESSONS.find(l=>lvOf(l)===T.want.lv&&l.n%100===T.want.n);$('ddTxt').textContent='🔒 '+(l?lname(l):'កម្រិត '+T.want.lv)}
  on('[data-b]',()=>{T.step='';T.want=null;keep();load0w(0)});
}
loadLesson=function(i){const l=LESSONS[i]||LESSONS[0];if(open(l)){T.want=null;if(T.step!=='wait')T.step='';keep();load0w(i);return}
  T.want={lv:lvOf(l),n:l.n%100};T.step='';keep();LV=lvOf(l);renderLevels();$('ddTxt').textContent='🔒 '+lname(l);$('ltitle').lastChild.textContent='កម្រិត '+LV+' · មេរៀន '+(l.n%100);gate()};
pickLevel=function(v){if(v===3||has(v)){shut();T.want=null;keep();if(v===3){const k=S.last&&S.last[3];load0w(k&&open(LESSONS[k])?k:0)}else pick0(v);return}
  T.want={lv:v};T.step='';keep();LV=v;renderLevels();$('ddTxt').textContent='🔒 កម្រិត '+v;$('ltitle').lastChild.textContent='កម្រិត '+v;gate()};
renderNav=function(){nav0();const ls=LESSONS.filter(l=>lvOf(l)===LV);[...$('ddList').children].forEach((b,i)=>{if(ls[i]&&!open(ls[i]))b.textContent='🔒 '+b.textContent})};
$('tReset').onclick=()=>{try{localStorage.removeItem(KEY);localStorage.removeItem('kiipLoginTest')}catch(e){}location.reload()};
T.step='';T.want=null;if(!open(L))load0w(0);acct();renderNav();
})();
</script>
'''
i=s.rindex('</body>') if '</body>' in s else len(s)
s=s[:i]+js+s[i:]
j=s.index('<div id="testbar">');s=s[:j]+css+s[j:]
(root/'site/login-test.html').write_text(s,encoding='utf-8');print('site/login-test.html',len(s))
