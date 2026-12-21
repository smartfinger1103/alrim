(() => {
'use strict';
const app = window.alrimSync;
if (!app || window.ALRIM_PREVIEW) return;   /* 교사 앱 안의 학부모 미리보기: 교사 앱이 직접 과제를 넣어 줘요 */
const teacher = location.pathname.endsWith('/teacher.html');
/* 안전장치: 교사 앱을 열자마자 이 기기의 임시저장본을 따로 보관해요 (최근 8개). 올리지 않은 과제가 사라지지 않게 */
if (teacher) { try { const now = new Date().toISOString();
  ['alrim2:draft', 'alrim2:saved'].forEach(k => { const v = localStorage.getItem(k); if (!v) return; const ks = Object.keys(localStorage).filter(x => x.startsWith('alrim2:bak:' + k.slice(7) + ':')).sort();
    if (ks.length && localStorage.getItem(ks[ks.length - 1]) === v) return; localStorage.setItem('alrim2:bak:' + k.slice(7) + ':' + now, v); ks.slice(0, Math.max(0, ks.length - 7)).forEach(x => localStorage.removeItem(x)); });
} catch (_) {} }
const endpoint = 'https://api.github.com/repos/smartfinger1103/alrim/contents/data/homework.json';
const dataUrl = new URL('data/homework.json', location.href);
const roster = { gyumin: '김규민', sua: '조수아', hyena: '유혜나' };
const status = document.createElement('p');
status.className = 'hint';
status.setAttribute('role', 'status');
const decode = value => JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(value.replace(/\s/g,'')), c => c.charCodeAt(0))));
const encode = value => { let s=''; for(const b of new TextEncoder().encode(JSON.stringify(value))) s+=String.fromCharCode(b); return btoa(s); };
function validate(body) {
  for (const [id,name] of Object.entries(roster)) {
    const s=body.students && body.students[id], d=s && JSON.parse(s.data);
    if (!s) { if (!teacher && (window.ALRIM_ID||location.pathname.split('/').pop().replace('.html',''))===id) throw new Error('과제 자료 형식이 맞지 않아요.'); continue; }
    if (!d || s.fixed!==name || !d.students.some(x=>x.name===name)) throw new Error('과제 자료 형식이 맞지 않아요.');
  }
  return body;
}
if (!teacher) {
  const id=(window.ALRIM_ID||location.pathname.split('/').pop().replace('.html',''));
  document.getElementById('studentView').append(status);
  let last=JSON.parse(document.getElementById('seed').textContent).updated, busy=false, n=0;
  async function refresh() {
    if (busy || document.hidden) return;
    busy=true;
    try {
      let body;
      const viaApi=async()=>{ const response=await fetch(endpoint+'?ref=main&t='+Date.now(), {cache:'no-store',headers:{Accept:'application/vnd.github+json'}}); if (!response.ok) throw new Error(); return validate(decode((await response.json()).content)); };
      const viaPages=async()=>{ const response=await fetch(dataUrl.href+'?t='+Date.now(), {cache:'no-store'}); if (!response.ok) throw new Error(); return validate(await response.json()); };
      /* 화면을 열거나 다시 볼 때는 GitHub에서 바로 읽어 방금 올린 과제도 곧바로 보여요. 1분마다 하는 자동 확인은 게시된 사본으로 해요(조회 한도 때문). */
      const direct=(n++%3===0);   /* 3분마다는 GitHub에서 바로 읽어요 (게시 사본이 늦어도 곧 보이게) */
      try { body=await (direct?viaApi():viaPages()); } catch (_) { body=await (direct?viaPages():viaApi()); }
      const seed=body.students[id];
      if(seed.updated>last) { app.receive(seed); last=seed.updated; window.alrimBase=seed.updated; }   /* 더 예전 사본으로는 절대 되돌아가지 않아요 */
      status.textContent='최신 과제를 확인했어요. · 1분마다 자동 확인';
    } catch (_) { status.textContent='최신 과제를 불러오지 못했어요. 현재 표시된 과제를 유지하고 다시 연결할게요.'; }
    finally { busy=false; }
  }
  refresh(); setInterval(refresh,60000);
  document.addEventListener('visibilitychange',()=>{if(!document.hidden){ n=0; refresh(); }});
  return;
}
document.title='교사용 알림장';
const panel=document.createElement('section'); panel.className='step';
panel.innerHTML='<h2>학생 링크에 과제 저장</h2><p class="hint">여기서 수정하고 저장하면 학생의 휴대폰 링크에 반영돼요. 게시까지 보통 몇 분 걸릴 수 있어요.</p><details><summary>처음 한 번: GitHub 저장 권한 준비</summary><p>GitHub에서 이 저장소만 선택한 Fine-grained personal access token을 만드세요. Repository access: Only select repositories → alrim, Repository permissions: Contents → Read and write로 설정하세요. 유효 기간이 끝나면 새로 연결하면 됩니다.</p><a href="https://github.com/settings/personal-access-tokens/new" target="_blank" rel="noopener">GitHub 권한 만들기</a><p class="hint">아래 입력란에 넣으세요. 권한 값은 이 브라우저에 저장되어 다음 접속 때 자동으로 연결돼요. 연결 해제를 누르면 삭제돼요.</p></details><label>GitHub 저장 권한<input id="githubToken" type="password" autocomplete="off" spellcheck="false" placeholder="GitHub에서 만든 권한 값"></label>';
panel.append(status);
const tokenInput=panel.querySelector('#githubToken');
const tokenKey='alrim:github-save-token';
const tokenStatus=document.createElement('p'); tokenStatus.className='hint';
function rememberToken() {
  try {
    const value=tokenInput.value.trim();
    if(value) localStorage.setItem(tokenKey,value); else localStorage.removeItem(tokenKey);
    tokenStatus.textContent=value?'이 브라우저에 저장했어요. 다음 접속 때 자동으로 불러와요.':'GitHub 저장 권한을 입력하면 이 브라우저에 기억해요.';
  } catch (_) { tokenStatus.textContent='브라우저가 저장을 차단했어요. 일반 창에서 저장을 허용해 주세요.'; }
}
try { tokenInput.value=localStorage.getItem(tokenKey)||''; } catch (_) {}
tokenInput.addEventListener('input',rememberToken);
const disconnect=document.createElement('button'); disconnect.type='button'; disconnect.textContent='GitHub 연결 해제';
disconnect.onclick=()=>{tokenInput.value='';rememberToken();tokenInput.focus();};
panel.append(tokenStatus,disconnect); rememberToken();

{ const dt=document.createElement('details'); const sm=document.createElement('summary'); sm.textContent='⚙ GitHub 저장 연결 (처음 한 번만 설정 · 평소엔 안 열어도 돼요)'; sm.style.cssText='cursor:pointer;font-weight:600'; dt.append(sm); [...panel.childNodes].forEach(n=>{ if(n!==dt) { if(n.tagName==='H2') n.remove(); else dt.append(n); } }); panel.append(dt); }
document.querySelector('#teacherView .steps').append(panel);
const publish=document.getElementById('publish');
publish.textContent='두 학생 과제 저장하기';
document.getElementById('exportOne').hidden=true;
document.getElementById('exportMsg').textContent='학생 파일을 다시 내려받거나 올리지 않아도 돼요. 위 저장 버튼을 사용하세요.';
const oldStatus=document.getElementById('pubStatus');
let sha=null, ready=false, dirty=false, saving=false;
document.getElementById('teacherView').addEventListener('input',e=>{if(e.target.id!=='githubToken') dirty=true;});
function combine(body) {
  const seeds=Object.values(body.students), result={...seeds[0],fixed:'',updated:seeds.map(x=>x.updated).sort().pop()};
  const d={students:[],entries:[],miss:{},notes:[]},words={},notesData={};
  for(const s of seeds) {
    const one=JSON.parse(s.data); d.students.push(...one.students);
    d.entries.push(...one.entries); Object.assign(d.miss,one.miss||{});
    d.notes.push(...(one.notes||[])); Object.assign(words,JSON.parse(s.words||'{}')); Object.assign(notesData,s.notesData||{});
  }
  d.entries=[...new Map(d.entries.map(x=>[x.id,x])).values()];
  return {...result,data:JSON.stringify(d),words:JSON.stringify(words),notesData};
}
async function readRemote() {
  const tk=(document.getElementById('githubToken')||{}).value||'', h={Accept:'application/vnd.github+json'}; if(tk.trim()) h.Authorization='Bearer '+tk.trim();
  try {
    let response=await fetch(endpoint+'?ref=main&t='+Date.now(),{cache:'no-store',headers:h});
    if(!response.ok && h.Authorization) response=await fetch(endpoint+'?ref=main&t='+Date.now(),{cache:'no-store',headers:{Accept:'application/vnd.github+json'}});
    if(!response.ok) throw new Error();
    const file=await response.json(); sha=file.sha; return validate(decode(file.content));
  } catch(_) { /* GitHub 조회 한도(시간당 60번)를 넘으면 게시된 사본에서 읽어요 */
    const response=await fetch(dataUrl.href+'?t='+Date.now(),{cache:'no-store'});
    if(!response.ok) throw new Error('과제를 불러오지 못했어요. 잠시 후 새로고침해 주세요.');
    return validate(await response.json());
  }
}
/* 화면 맨 위 띠: 저장소에 올라가 있는 과제의 날짜를 보여 주고, 한 번에 다시 불러올 수 있어요 */
const bar=document.createElement('div'); bar.id='ghBar'; bar.style.cssText='position:sticky;top:0;z-index:60;display:flex;flex-wrap:wrap;gap:8px;align-items:center;padding:6px 12px;background:#fffbe6;border-bottom:1.5px solid #e2c044;font-size:.92rem';
const barTx=document.createElement('span'); const barBt=document.createElement('button'); barBt.type='button'; barBt.textContent='🔄 저장소에서 다시 불러오기'; barBt.style.cssText='padding:4px 10px;border-radius:8px;border:1.5px solid #b08900;background:#fff;cursor:pointer;font:inherit';
const dlBt=document.createElement('button'); dlBt.type='button'; dlBt.textContent='📥 지금 과제를 파일로 받기'; dlBt.style.cssText=barBt.style.cssText; dlBt.title='이 브라우저에 있는 과제를 파일로 내려받아요 (선생님께 보낼 때 써요)';
dlBt.onclick=(ev,auto)=>{ try{ const out={at:new Date().toISOString(),draft:localStorage.getItem('alrim2:draft'),snapshot:app.snapshot()}; const blob=new Blob([JSON.stringify(out)],{type:'application/json'}); const a=document.createElement('a'); a.href=URL.createObjectURL(blob); const t=new Date(), p=n=>String(n).padStart(2,'0'); a.download='alrim-homework-'+t.getFullYear()+'-'+p(t.getMonth()+1)+'-'+p(t.getDate())+'_'+p(t.getHours())+p(t.getMinutes())+'.json'; document.body.appendChild(a); a.click(); setTimeout(()=>{URL.revokeObjectURL(a.href); a.remove();},1000); dlBt.textContent=auto?'✅ 자동 백업 '+p(t.getHours())+':'+p(t.getMinutes())+' (다운로드 폴더)':'✅ 받았어요 (다운로드 폴더)'; }catch(e){ dlBt.textContent='❌ 받지 못했어요'; } };
/* 과제 백업 파일: 처음 검증할 때 저장할 곳을 한 번 고르면, 그 파일 하나를 계속 덮어써서 최신으로 유지해요 (크롬·엣지).
   파일 고르기를 못 하는 브라우저는 다운로드 폴더에 시각 붙은 파일로 받아요. */
const BK={h:null,last:'',at:0};
const idb=(mode,fn)=>new Promise((ok,no)=>{ const r=indexedDB.open('alrim-backup',1); r.onupgradeneeded=()=>r.result.createObjectStore('kv'); r.onerror=()=>no(r.error); r.onsuccess=()=>{ const tx=r.result.transaction('kv',mode), st=tx.objectStore('kv'), q=fn(st); tx.oncomplete=()=>ok(q&&q.result); tx.onerror=()=>no(tx.error); }; });
idb('readonly',st=>st.get('file')).then(h=>{ if(h) BK.h=h; }).catch(()=>{});
const bkData=()=>JSON.stringify({at:new Date().toISOString(),draft:localStorage.getItem('alrim2:draft'),snapshot:app.snapshot()});
const bkSig=()=>{ try{ return app.snapshot().data; }catch(_){ return ''; } };
async function bkWrite(force){ if(!BK.h) return false; try{ if((await BK.h.queryPermission({mode:'readwrite'}))!=='granted') return false; const sig=bkSig(); if(!force && sig===BK.last) return true;
  const w=await BK.h.createWritable(); await w.write(bkData()); await w.close(); BK.last=sig; BK.at=Date.now(); const t=new Date(), p=n=>String(n).padStart(2,'0'); dlBt.textContent='✅ 과제 백업 파일 최신 '+p(t.getHours())+':'+p(t.getMinutes()); dlBt.title='백업 파일: '+BK.h.name+' (검증·저장할 때와 30초마다 자동으로 덮어써요)'; return true; }catch(_){ return false; } }
window.alrimBackupNow=async()=>{   /* 검증·저장 버튼을 누를 때 (사용자 클릭이 있어야 파일을 고르거나 권한을 다시 받을 수 있어요) */
  try{
    if(!BK.h && window.showSaveFilePicker){ const t=new Date(); BK.h=await window.showSaveFilePicker({suggestedName:'알림장 과제 백업.json',types:[{description:'과제 백업',accept:{'application/json':['.json']}}]}); await idb('readwrite',st=>st.put(BK.h,'file')); }
    if(BK.h){ if((await BK.h.queryPermission({mode:'readwrite'}))!=='granted') await BK.h.requestPermission({mode:'readwrite'}); if(await bkWrite(true)) return true; }
  }catch(_){}
  if(Date.now()-autoDlAt<60000) return false; autoDlAt=Date.now(); try{ dlBt.onclick(null,true); }catch(_){} return false; };
let autoDlAt=0; const autoBackup=()=>{ window.alrimBackupNow(); };
setInterval(()=>{ if(BK.h) bkWrite(false); },30000);   /* 과제를 고치면 30초 안에 백업 파일도 최신으로 */
bar.append(barTx,barBt); document.getElementById('teacherView').prepend(bar);
dlBt.id='dlBt'; dlBt.style.cssText='position:fixed;right:14px;bottom:14px;z-index:99999;padding:12px 16px;border-radius:12px;border:2px solid #e2c044;background:#fff3b0;color:#1D2A26;font-weight:700;font-size:15px;box-shadow:0 4px 14px rgba(0,0,0,.25);cursor:pointer'; document.body.appendChild(dlBt);
const kt=iso=>{ try{ const d=new Date(iso); return (d.getMonth()+1)+'/'+d.getDate()+' '+String(d.getHours()).padStart(2,'0')+':'+String(d.getMinutes()).padStart(2,'0'); }catch(_){ return '?'; } };
const pubMap={};
/* 왼쪽 학생 카드에 학생 화면에 올라간 마지막 과제 날짜를 보여 줘요 (읽기만 해요) */
function pubApply(){ const W='일월화수목금토'; for(const id of Object.keys(roster)){ const b=document.querySelector('#stuTabs .stab[data-stu="'+id+'"]'), m=pubMap[id]; if(!b||!m) continue; let t='마지막 과제: 없음'; if(m.last){ const d=new Date(m.last+'T00:00:00'); t='마지막 과제: '+(d.getMonth()+1)+'/'+d.getDate()+'('+W[d.getDay()]+')'; } if(b.dataset.pub!==t) b.dataset.pub=t; b.classList.remove('no'); } }
setInterval(pubApply,1000);
function barShow(body,note){ const last=id=>{ try{ const ds=JSON.parse(body.students[id].data).entries.map(e=>e.date).sort(); const t=ds.pop(); return t?(+t.slice(5,7))+'/'+(+t.slice(8,10)):'-'; }catch(_){ return '-'; } };
  try{ for(const id of Object.keys(roster)){ if(!body.students[id]) continue; const es=JSON.parse(body.students[id].data).entries.map(e=>e.date).sort(); pubMap[id]={at:kt(body.students[id].updated),last:es.pop()||''}; } pubApply(); }catch(_){}
  barTx.textContent='저장소 과제 · '+Object.entries(roster).map(([id,name])=>name.slice(1)+' 마지막 과제 '+last(id)+' (저장 '+kt(body.students[id].updated)+')').join(' · ')+(note?' · '+note:''); }
let fromPages=false;
/* 교사 앱: 1분마다 저장소가 이 화면보다 새로 바뀌었는지 확인해요. 고치던 게 없으면 저절로 새로 불러오고, 고치던 게 있으면 알려 줘요 (예전 화면으로 덮어쓰는 실수 방지) */
setInterval(async()=>{ try{ if(!ready||saving||document.hidden||!window.alrimBase) return; const b=await readRemote(); const mx=Object.values(b.students).map(x=>x.updated).sort().pop();
  if(mx>window.alrimBase){ if(!dirty){ await loadRemote(false); } else { status.textContent='⚠ 다른 곳에서 과제가 더 새로 저장됐어요. 지금 고친 내용을 올리기 전에 새로고침해서 확인해 주세요.'; } } }catch(_){} },60000);
async function loadRemote(force){
  let body=await readRemote(); const mx=b=>Object.values(b.students).map(x=>x.updated).sort().pop();
  /* 이 기기에서 마지막으로 올린 내용의 사본을 항상 갖고 있다가, 저장소에서 읽은 것이 그보다 예전이면 사본을 써요 */
  try{ const mine=JSON.parse(localStorage.getItem('alrim2:saved')||'null'); if(mine && mine.students){ let used=false; for(const id of Object.keys(mine.students)){ if(body.students[id] && mine.students[id].updated>body.students[id].updated){ body.students[id]=mine.students[id]; used=true; } } if(used) window.alrimFromCopy=true; else window.alrimFromCopy=false; } }catch(_){}
  const seed=combine(body);
  let draft=null; try {draft=JSON.parse(localStorage.getItem('alrim2:draft'));}catch(_){}
  /* 이 기기에서 고치던 내용(임시저장)은 ① 지금 저장소 내용 위에서 고친 것이거나 ② 저장소 사본이 아직 예전 것일 때(방금 저장했는데 게시가 덜 됨)만 살려요. 그 밖에는 저장소 내용을 불러와요. */
  const v2=draft && draft.v===2 && draft.base;
  const keep=!force && v2 && ((draft.base===seed.updated && draft.savedAt>seed.updated) || draft.base>seed.updated);
  let note='';
  if(keep){ note=draft.base>seed.updated?'⚠ 저장소 사본이 아직 예전 내용이라 이 기기의 최신 내용을 보여 줘요':'이 기기에서 고치던 내용을 이어서 보여 줘요 (아직 안 올림)'; if(draft.base<=seed.updated) window.alrimBase=seed.updated; else window.alrimBase=draft.base; }
  else { if(force){ try{ localStorage.removeItem('alrim2:draft'); }catch(_){} } app.receive(seed); dirty=false; window.alrimBase=seed.updated; note=window.alrimFromCopy?'이 기기에서 마지막으로 올린 내용을 보여 줘요 (저장소 사본은 곧 따라와요)':'저장소 내용을 불러왔어요'; }
  /* 이 기기가 전에 본 것보다 예전 내용이 오면(게시가 덜 됨) 알려 주고 30초 뒤 다시 읽어요 */
  try{ const seen=localStorage.getItem('alrim2:seen')||''; if(seed.updated<seen && !keep){ note='⚠ 저장소 사본이 아직 예전 내용이에요. 30초 뒤 자동으로 다시 불러와요'; if(!dirty) setTimeout(()=>{ if(!dirty) loadRemote(false).catch(()=>{}); },30000); } else if(seed.updated>seen) localStorage.setItem('alrim2:seen',seed.updated); }catch(_){}
  barShow(body,note);
  ready=true; status.textContent='과제 연결 완료. 수정 후 GitHub 저장 권한을 입력하고 저장하세요.';
}
loadRemote(false).then(()=>setTimeout(offerRestore,800)).catch(e=>{status.textContent=e.message; barTx.textContent='⚠ 저장소 과제를 불러오지 못했어요: '+e.message;});
/* 이 기기에만 있고 저장소에는 없는 과제(올리기 전에 사라진 것)를 찾아서 되살리기 버튼을 보여 줘요 */
function offerRestore(){ try{
  const snap=app.snapshot(), cur=JSON.parse(snap.data), have=new Set(cur.entries.map(e=>e.id)), keyOf=e=>[e.date,e.who,e.subject,String(e.task||'').trim()].join('|'), haveK=new Set(cur.entries.map(keyOf));
  const cut=new Date(Date.now()-45*864e5).toISOString().slice(0,10), found=new Map();
  const scan=(txt)=>{ let o=null; try{ o=JSON.parse(txt); }catch(_){ return; } if(!o) return; const lists=[]; if(o.data) lists.push(JSON.parse(o.data).entries||[]); if(o.students) Object.values(o.students).forEach(x=>{ try{ lists.push(JSON.parse(x.data).entries||[]); }catch(_){} });
    lists.forEach(L=>L.forEach(e=>{ if(e && e.id && e.task && e.date>=cut && !have.has(e.id) && !haveK.has(keyOf(e)) && !found.has(e.id)) found.set(e.id,e); })); };
  Object.keys(localStorage).filter(k=>k.startsWith('alrim2:bak:')||k==='alrim2:draft').forEach(k=>scan(localStorage.getItem(k)));
  if(!found.size) return;
  const list=[...found.values()].sort((a,b)=>(a.date+a.who).localeCompare(b.date+b.who));
  const box=document.createElement('div'); box.setAttribute('role','alert'); box.style.cssText='position:fixed;left:50%;top:70px;transform:translateX(-50%);z-index:99999;max-width:560px;width:calc(100% - 24px);background:#fff;border:3px solid #d64545;border-radius:14px;padding:14px 16px;box-shadow:0 10px 30px rgba(0,0,0,.25);font-size:15px;line-height:1.5';
  const g={}; list.forEach(e=>{ const k=(e.who||'공통')+' '+e.date.slice(5).replace('-','/'); (g[k]=g[k]||[]).push(e); });
  box.innerHTML='<b style="color:#c62828;font-size:16px">⚠ 이 기기에만 있고 학생 화면에 안 올라간 과제 '+list.length+'개를 찾았어요</b><div style="margin:8px 0;max-height:240px;overflow:auto">'+Object.entries(g).map(([k,es])=>'<div style="margin:4px 0"><b>'+k+'</b><br>'+es.map(e=>'· ['+(e.subject||'')+'] '+String(e.task).split('\n')[0].replace(/[<>&]/g,'')).join('<br>')+'</div>').join('')+'</div>';
  const ok=document.createElement('button'); ok.textContent='되살리기'; ok.style.cssText='background:#c62828;color:#fff;border:0;border-radius:8px;padding:8px 16px;font-weight:700;margin-right:8px';
  const no=document.createElement('button'); no.textContent='나중에'; no.style.cssText='border:1px solid #999;border-radius:8px;padding:8px 14px;background:#fff';
  ok.onclick=()=>{ const s2=app.snapshot(), d2=JSON.parse(s2.data); list.forEach(e=>d2.entries.push(e)); s2.data=JSON.stringify(d2); app.receive(Object.assign({},s2,{updated:window.alrimBase||s2.updated})); dirty=true;
    try{ localStorage.setItem('alrim2:draft',JSON.stringify(Object.assign(app.snapshot(),{savedAt:new Date().toISOString(),base:window.alrimBase,v:2}))); }catch(_){}
    box.innerHTML='<b style="color:#1E8449">✅ '+list.length+'개를 되살렸어요.</b> 확인한 뒤 <b>학생 화면에 올리기</b>를 눌러 주세요.'; setTimeout(()=>box.remove(),9000); };
  no.onclick=()=>box.remove(); box.append(ok,no); document.body.append(box);
}catch(_){} }
window.alrimOfferRestore=offerRestore;
barBt.onclick=()=>{ if(dirty && !confirm('아직 올리지 않은 수정이 있으면 사라져요. 저장소 내용으로 다시 불러올까요?')) return; barBt.disabled=true; barTx.textContent='불러오는 중…'; loadRemote(true).catch(e=>{barTx.textContent='⚠ 불러오지 못했어요: '+e.message;}).finally(()=>{barBt.disabled=false;}); };

/* 저장 권한(열쇠) 점검: 이 브라우저에 권한이 없거나 만료됐으면 화면 맨 위에 빨간 띠로 알려요. 과제를 쓰기 전에 먼저 알 수 있어요 */
const tkBar=document.createElement('div'); tkBar.id='tkBar'; tkBar.hidden=true;
tkBar.style.cssText='position:sticky;top:0;z-index:100000;padding:12px 14px;background:#c62828;color:#fff;font-weight:700;font-size:15px;line-height:1.5;display:flex;flex-wrap:wrap;gap:8px;align-items:center';
const tkTx=document.createElement('span'), tkIn=document.createElement('input'), tkBt=document.createElement('button');
tkIn.type='password'; tkIn.placeholder='여기에 GitHub 저장 권한(토큰)을 붙여넣기'; tkIn.style.cssText='flex:1 1 260px;min-width:200px;padding:8px 10px;border-radius:8px;border:0;font-size:14px';
tkBt.type='button'; tkBt.textContent='연결하기'; tkBt.style.cssText='padding:8px 16px;border-radius:8px;border:0;background:#fff;color:#c62828;font-weight:800;cursor:pointer';
tkBar.append(tkTx,tkIn,tkBt); document.body.prepend(tkBar);
let tkChecking=false;
async function checkToken(){
  if(tkChecking) return; tkChecking=true;
  try{
    const t=tokenInput.value.trim();
    if(!t){ tkTx.textContent='⚠ 이 컴퓨터는 아직 학생 화면에 올릴 수 있는 권한이 없어요. 지금 과제를 써도 학생에게 가지 않아요. (과제는 이 컴퓨터에만 남아요)'; tkBar.hidden=false; return; }
    const r=await fetch('https://api.github.com/repos/smartfinger1103/alrim',{cache:'no-store',headers:{Accept:'application/vnd.github+json',Authorization:'Bearer '+t}});
    if(r.status===401||r.status===403||r.status===404){ tkTx.textContent='⚠ 저장 권한이 만료되었거나 맞지 않아요. 새 권한을 붙여넣어 주세요. 그전에는 학생 화면에 올라가지 않아요.'; tkBar.hidden=false; return; }
    if(r.ok){ const j=await r.json(); if(j.permissions && j.permissions.push===false){ tkTx.textContent='⚠ 이 권한은 읽기만 돼요. 저장소(alrim) 내용 쓰기 권한이 있는 새 권한이 필요해요.'; tkBar.hidden=false; return; } }
    tkBar.hidden=true;
  }catch(_){ /* 인터넷 문제면 띠를 바꾸지 않아요 */ }
  finally{ tkChecking=false; }
}
tkBt.onclick=()=>{ const v=tkIn.value.trim(); if(!v) return; tokenInput.value=v; rememberToken(); tkIn.value=''; tkTx.textContent='확인하는 중…'; checkToken(); };
tkIn.addEventListener('keydown',e=>{ if(e.key==='Enter') tkBt.click(); });
tokenInput.addEventListener('input',()=>{ setTimeout(checkToken,300); });
checkToken(); setInterval(checkToken,10*60*1000);
window.addEventListener('focus',checkToken);
async function save(only){
  if(saving)return;
  if(ready) autoBackup();
  if(!ready){status.textContent='아직 과제를 불러오지 못했어요. 새로고침해 주세요.';return;}
  const token=document.getElementById('githubToken').value.trim();
  if(!token){status.textContent='처음 한 번 GitHub 저장 권한을 만들어 위 입력란에 넣어 주세요.';document.getElementById('githubToken').focus();checkToken();return;}
  const snap=app.snapshot(), d=JSON.parse(snap.data), words=JSON.parse(snap.words||'{}'), students={};
  for(const [id,name] of Object.entries(roster)){
    if(!d.students.some(x=>x.name===name)){status.textContent=name+' 학생이 목록에 없어요. 학생을 복원한 후 저장해 주세요.';return;}
    students[id]={...snap,fixed:name,updated:new Date().toISOString(),
      data:JSON.stringify({students:d.students.filter(x=>x.name===name),entries:d.entries.filter(x=>!x.who||x.who===name),miss:{[name]:(d.miss||{})[name]||{}},notes:(d.notes||[]).filter(x=>!x.who||x.who===name)}),
      words:JSON.stringify(Object.fromEntries(Object.entries(words).filter(([key])=>!key||key===name))),
      notesData:(JSON.parse(document.getElementById('seed').textContent).notesData||{})};
  }
  const label=only?roster[only]+' 과제':'모든 학생 과제';
  saving=true;publish.disabled=true;status.textContent=oldStatus.textContent=label+'를 저장하는 중…';
  try {
    let out=students;
    if(only){ /* 한 학생만: 저장본을 새로 읽어 그 학생 것만 바꿔 넣어요 */
      const r=await fetch(endpoint+'?ref=main&t='+Date.now(),{cache:'no-store',headers:{Accept:'application/vnd.github+json',Authorization:'Bearer '+token}});
      if(!r.ok) throw new Error('저장본을 불러오지 못했어요. 잠시 후 다시 눌러 주세요.');
      const file=await r.json(); sha=file.sha; const body=validate(decode(file.content));
      out={...body.students,[only]:students[only]};
    }
    const response=await fetch(endpoint,{method:'PUT',headers:{Accept:'application/vnd.github+json',Authorization:'Bearer '+token,'Content-Type':'application/json'},body:JSON.stringify({message:'교사 앱에서 '+label+' 업데이트',content:encode({version:1,students:out}),sha,branch:'main'})});
    if(!response.ok) {
      if(response.status===409||response.status===422)throw new Error('다른 곳에서 과제가 바뀌었어요. 작성 내용을 복사해 둔 뒤 새로고침하고 다시 저장해 주세요.');
      if(response.status===401||response.status===403){checkToken();}
      if(response.status===401||response.status===403)throw new Error('GitHub 권한을 확인해 주세요. alrim 저장소의 Contents 읽기·쓰기 권한이 필요해요.');
      throw new Error('저장하지 못했어요. 연결을 확인하고 다시 눌러 주세요.');
    }
    const result=await response.json();sha=result.content.sha;if(!only)dirty=false;window.alrimBase=Object.values(out).map(x=>x.updated).sort().pop();if(only){ try{ const dr=JSON.parse(localStorage.getItem('alrim2:draft')||'null'); if(dr){ dr.base=window.alrimBase; dr.savedAt=new Date().toISOString(); localStorage.setItem('alrim2:draft',JSON.stringify(dr)); } }catch(_){} }try{ localStorage.setItem('alrim2:seen',window.alrimBase); barShow({students:out},'방금 저장했어요'); }catch(_){} try{ localStorage.setItem('alrim2:saved',JSON.stringify({students:out})); }catch(_){}
    status.textContent=oldStatus.textContent='✅ '+label+'를 GitHub에 저장했어요. 게시가 끝나면 학생 링크에 자동 반영돼요. 보통 몇 분 걸릴 수 있어요.';
  }catch(e){status.textContent=oldStatus.textContent=e.message;}
  finally{saving=false;publish.disabled=false;}
}
publish.onclick=()=>save(null);
window.alrimSaveOne=async id=>{await save(id);return status.textContent;};
/* 학생 화면에 올리기: 고른 학생만이 아니라, 저장소와 다른(안 올린) 학생을 모두 올려요.
   저장소 쪽이 이 기기가 본 것보다 더 새로우면(다른 기기에서 고침) 덮어쓰지 않고 알려요. */
window.alrimSaveAll=async()=>{
  const body=await readRemote(); const snap=app.snapshot(), d=JSON.parse(snap.data), done=[], skip=[], fail=[];
  const pick=(o)=>JSON.stringify((o.entries||[]).filter(e=>!/^auto-/.test(String(e.id||''))).map(e=>[e.id,e.date,e.subject,e.task,e.range,e.note,e.words,e.sents,e.chk,e.chkL,e.chkW,e.wg,e.wgSrc,e.carry,e.due]).sort((a,b)=>String(a[0]).localeCompare(String(b[0]))));
  for(const [id,name] of Object.entries(roster)){
    const mine={entries:d.entries.filter(x=>!x.who||x.who===name)}; let theirs={entries:[]}; try{ theirs=JSON.parse(body.students[id].data); }catch(_){}
    if(pick(mine)===pick(theirs)) continue;
    if(body.students[id] && window.alrimBase && body.students[id].updated>window.alrimBase){ skip.push(name); continue; }
    await save(id); if(/^✅/.test(status.textContent)) done.push(name); else fail.push(name+': '+status.textContent);
  }
  const t=(done.length?'✅ '+done.join('·')+' 과제를 올렸어요.':(fail.length||skip.length?'':'✅ 올릴 새 내용이 없어요. 모든 학생이 저장소와 같아요.'))+(skip.length?' ⚠ '+skip.join('·')+'은(는) 다른 기기에서 더 새로 고쳐져 있어서 올리지 않았어요. 새로고침 후 확인해 주세요.':'')+(fail.length?' ❌ '+fail.join(' / '):'');
  status.textContent=t; return t; };
})();

