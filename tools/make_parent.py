#!/usr/bin/env python3
"""학부모 앱 만들기: 학생 앱(gyumin.html, sua.html)을 그대로 복사해서
버튼만 숨기고, 맨 위에 수업 날짜(회차)를 보여 주고, 완료 표시는 결과 시트에서 읽어요.
사용법: python3 tools/make_parent.py [학생파일을 읽을 git 커밋, 기본 HEAD]"""
import subprocess, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
REV = sys.argv[1] if len(sys.argv) > 1 else None
PAGES = {'gyumin': '김규민', 'sua': '조수아'}

HEAD_JS = """<script>
/* 학부모 앱: 학생 화면과 똑같고 버튼만 없어요. 아무것도 보내지 않아요. */
window.ALRIM_PARENT = 1; (function () { var m = document.querySelector('meta[name=viewport]'); if (m) m.setAttribute('content', 'width=device-width, initial-scale=1, minimum-scale=1, maximum-scale=5, user-scalable=yes, viewport-fit=cover'); })(); window.ALRIM_ID = '%(id)s'; window.ALRIM_PREVIEW = /preview/.test(location.search);
(function () { var f = window.fetch; window.fetch = function (u, o) { if (o && String(o.method || '').toUpperCase() === 'POST') return Promise.resolve(new Response('')); return f.apply(this, arguments); }; })();
setInterval(function () { if (!document.hidden) location.reload(); }, 3600000);   /* 매 시간 자동 새로고침 */
document.addEventListener('visibilitychange', function () { if (!document.hidden && Date.now() - (window.__pt || 0) > 3600000) location.reload(); }); window.__pt = Date.now();
/* 학부모 꾸미기: 톱니바퀴 → 글씨체 · 배경색 · 종이 색 (이 기기에만 저장) */
(function () {
  var K = 'alrim-parent-skin:%(id)s';
  var FONTS = [['Poor Story', '푸어스토리'], ['IBM Plex Sans KR', '고딕'], ['Jua', '주아체'], ['Gaegu', '개구쟁이'], ['Hi Melody', '하이멜로디'], ['Gowun Dodum', '고운돋움'], ['Nanum Pen Script', '나눔펜']];
  var BGS = [['#FBF2F5', '핑크'], ['#FFFFFF', '흰색'], ['#F4F1EA', '베이지'], ['#EEF4FB', '하늘'], ['#EDF7F2', '민트'], ['#FBF7E6', '레몬'], ['#F3F0FA', '보라'], ['#EFEFEF', '회색']];
  var PPS = [['#FFF9FB', '#F1DCE2', '핑크'], ['#FFFFFF', '#E4E4E4', '흰색'], ['#FFFDF3', '#EDE4C8', '크림'], ['#F7FAFF', '#D8E4F2', '하늘'], ['#F6FBF8', '#D3EADC', '민트'], ['#FFFDEB', '#EEE6B2', '레몬'], ['#FBF9FF', '#E0DAF0', '보라']];
  function get() { try { return JSON.parse(localStorage.getItem(K) || '{}') || {}; } catch (e) { return {}; } }
  function font(f) { var id = 'pkf-' + f.replace(/ /g, ''); if (document.getElementById(id)) return; var l = document.createElement('link'); l.id = id; l.rel = 'stylesheet'; l.href = 'https://fonts.googleapis.com/css2?family=' + f.replace(/ /g, '+') + '&display=swap'; document.head.appendChild(l); }
  function apply() { var o = get(), R = document.documentElement.style, f = o.f || 'Poor Story', pp = PPS.filter(function (p) { return p[0] === o.pp; })[0] || PPS[0];
    font(f); R.setProperty('--pk-f', '"' + f + '"'); R.setProperty('--pk-bg', o.bg || BGS[0][0]); R.setProperty('--pk-pp', pp[0]); R.setProperty('--pk-ln', pp[1]); draw(); }
  function set(k, v) { var o = get(); o[k] = v; try { localStorage.setItem(K, JSON.stringify(o)); } catch (e) {} apply(); }
  function row(box, title, list, cur, key, mk) { var h = document.createElement('b'); h.textContent = title; box.appendChild(h); var w = document.createElement('div'); w.className = 'pk-row'; list.forEach(function (it) { var b = document.createElement('button'); b.type = 'button'; mk(b, it); if (it[0] === cur) b.classList.add('on'); b.onclick = function () { set(key, it[0]); }; w.appendChild(b); }); box.appendChild(w); }
  function draw() { var box = document.getElementById('pkBox'); if (!box || box.hidden) return; var o = get(); box.textContent = '';
    row(box, '글씨체', FONTS, o.f || 'Poor Story', 'f', function (b, it) { font(it[0]); b.textContent = it[1]; b.style.fontFamily = '"' + it[0] + '", sans-serif'; });
    row(box, '배경색', BGS, o.bg || BGS[0][0], 'bg', function (b, it) { b.className = 'sw'; b.title = it[1]; b.setAttribute('aria-label', it[1]); b.style.background = it[0]; });
    row(box, '종이 색', PPS, o.pp || PPS[0][0], 'pp', function (b, it) { b.className = 'sw'; b.title = it[2]; b.setAttribute('aria-label', it[2]); b.style.background = 'repeating-linear-gradient(' + it[0] + ' 0 7px, ' + it[1] + ' 7px 8px)'; });
    var r = document.createElement('button'); r.type = 'button'; r.className = 'pk-reset'; r.textContent = '처음대로'; r.onclick = function () { try { localStorage.removeItem(K); } catch (e) {} apply(); }; box.appendChild(r); }
  apply();
  document.addEventListener('DOMContentLoaded', function () {
    var g = document.createElement('button'); g.type = 'button'; g.id = 'pkGear'; g.textContent = '⚙'; g.setAttribute('aria-label', '꾸미기: 글씨체, 배경색, 종이 색'); g.setAttribute('aria-expanded', 'false');
    var box = document.createElement('div'); box.id = 'pkBox'; box.hidden = true;
    g.onclick = function () { box.hidden = !box.hidden; g.setAttribute('aria-expanded', String(!box.hidden)); draw(); };
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !box.hidden) { box.hidden = true; g.setAttribute('aria-expanded', 'false'); g.focus(); } });
    document.body.appendChild(g); document.body.appendChild(box);
  });
})();
/* 학부모 앱: 과제 목록 아래 '최신 입시 소식' (data/briefing-ms.json, 매일 갱신) */
(function () {
  function mk(t, c, x) { var e = document.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; }
  function draw(j) { var nb = document.getElementById('nb'); if (!nb || !j || !(j.items || []).length) return; var old = document.getElementById('pNews'); if (old) old.remove();
    var sec = mk('section', 'p-news'); sec.id = 'pNews'; sec.setAttribute('aria-labelledby', 'pNewsH');
    var h = mk('h3', null, '📰 최신 입시 소식'); h.id = 'pNewsH'; sec.appendChild(h);
    if (j.date) { var dt = new Date(j.date + 'T00:00:00'); sec.appendChild(mk('small', 'p-news-d', (dt.getMonth() + 1) + '월 ' + dt.getDate() + '일 소식 · 눌러서 자세히 보기')); }
    (j.items || []).slice(0, 6).forEach(function (it) { var d = mk('details', 'p-news-it'), sm = mk('summary'); if (it.tag) sm.appendChild(mk('span', 'p-news-tag', it.tag)); sm.appendChild(mk('span', 'p-news-t', it.t || '')); d.appendChild(sm);
      if (it.s) d.appendChild(mk('p', null, it.s)); var src = mk('small', 'p-news-src', '출처 · ' + (it.src || '')); if (it.url && /^https:/.test(it.url)) { var a = mk('a', null, '기사 보기'); a.href = it.url; a.target = '_blank'; a.rel = 'noopener'; src.appendChild(document.createTextNode(' · ')); src.appendChild(a); } d.appendChild(src); sec.appendChild(d); });
    nb.after(sec); }
  var J = null;
  document.addEventListener('DOMContentLoaded', function () {
    fetch('data/briefing-ms.json?_=' + Date.now(), { cache: 'no-store' }).then(function (r) { return r.ok ? r.json() : null; }).then(function (j) { J = j; draw(J); }).catch(function () {});
    setInterval(function () { if (J && !document.getElementById('pNews')) draw(J); }, 1500);
  });
})();
</script>
<style>
.p-news { margin: 18px 0 8px; padding: 14px 16px; border-radius: 14px; background: rgba(255,255,255,.7); border: 1px solid var(--pk-ln, #F1DCE2); }
.p-news h3 { margin: 0 0 2px; font-family: var(--font-display); font-weight: 400; font-size: 1.2rem; color: #2b2b2b; }
.p-news .p-news-d { display: block; color: #888; font-size: .78rem; margin-bottom: 8px; }
.p-news-it { border-top: 1px dashed rgba(0,0,0,.14); padding: 8px 0; }
.p-news-it summary { cursor: pointer; list-style: none; display: flex; gap: 8px; align-items: baseline; line-height: 1.4; }
.p-news-it summary::-webkit-details-marker { display: none; }
.p-news-it summary::after { content: "▼"; margin-left: auto; color: #aaa; font-size: .7rem; flex: none; }
.p-news-it[open] summary::after { content: "▲"; }
.p-news-tag { flex: none; padding: 0 7px; border-radius: 8px; background: #F8DCE5; color: #8a2f52; font-size: .74rem; }
.p-news-t { font-weight: 600; font-size: .95rem; color: #222; }
.p-news-it p { margin: 6px 0 4px; font-size: .92rem; line-height: 1.6; color: #333; }
.p-news-src { color: #888; font-size: .78rem; } .p-news-src a { color: #b0466a; }
#pkGear { position: fixed; top: calc(env(safe-area-inset-top, 0px) + 10px); right: 12px; z-index: 50; width: 40px; height: 40px; border-radius: 50%%; border: 1px solid rgba(0,0,0,.12); background: #fff !important; color: #555; font-size: 22px; line-height: 1; padding: 0 !important; cursor: pointer; font-family: system-ui, sans-serif !important; }
#pkBox { position: fixed; top: calc(env(safe-area-inset-top, 0px) + 58px); right: 12px; z-index: 50; width: min(320px, calc(100vw - 24px)); background: #fff; border: 1px solid rgba(0,0,0,.12); border-radius: 14px; padding: 12px 14px; display: flex; flex-direction: column; gap: 6px; box-shadow: 0 8px 24px rgba(0,0,0,.12); }
html body #sPrev:has(.p-tabst):not(#_a):not(#_b):not(#_c) { white-space: normal !important; line-height: 1.35; padding-top: 4px !important; padding-bottom: 4px !important; }
html body .p-tabst { display: inline-block; margin: 3px 0 0 4px; white-space: nowrap; padding: 0 5px; border: 1.5px solid #C62828; border-radius: 3px; color: #C62828; font-size: .72rem; font-weight: 700; line-height: 1.45; transform: rotate(-4deg); vertical-align: 1px; background: rgba(255,255,255,.6); }
/* 줄 간격 좁게 (선생님 요청) */
html body #nb.nb:not(#_a) { padding-top: 14px !important; padding-bottom: 16px !important; line-height: 1.45; }
html body #nb .nb-g:not(#_a) { margin-top: 12px !important; padding-top: 0 !important; }
html body #nb .nb-item:not(#_a) { padding: 3px 0 !important; gap: 6px !important; min-height: 0 !important; line-height: 1.45 !important; }
html body #nb .nb-item .nb-t small, html body #nb .nb-item small { line-height: 1.35 !important; margin-top: 1px !important; }
html body #nb .nb-sub:not(#_a) { margin: 0 0 4px !important; padding-bottom: 0 !important; line-height: 1.25 !important; }
html body #nb .wg-links:not(#_a) { margin: 2px 0 !important; gap: 0 10px !important; } html body #nb .wg-ln { line-height: 1.45; } html body #nb .wg-top:not(#_a) { margin: 0 0 2px !important; }
html body #nb .wg-links .wg-go:not(#_a) { padding: 1px 0 !important; }
.p-sum { line-height: 1.5; } .p-sum p { margin: 2px 0 !important; } .p-sum .p-good { margin-top: 4px !important; padding-top: 4px !important; }
.p-news-it { padding: 5px 0; } .p-news-it p { line-height: 1.5; margin: 4px 0 2px; }
html { touch-action: manipulation; -webkit-text-size-adjust: 100%%; }
html body #nb .nb-act.wg-top:not(#_a):not(#_b) { display: flex !important; }   /* 학부모도 '전체 단어 0/86 (외운 단어/전체 단어)' 보기 */
/* 학부모: 단어 목록은 안 열려요 → '단어 암기' 글자 없이 숫자만, 전체 단어도 버튼이 아닌 글자로 */
html body #nb .wg-ln .wg-go:not(#_a) b { display: none !important; }
html body #nb .wg-ln .wg-go:not(#_a) { text-decoration: none !important; cursor: default; }
html body #nb .wg-ln .wg-go:not(#_a) span { font-weight: 600 !important; font-size: .85em !important; }
html body #nb .wg-ln:not(#_a) { display: block !important; } html body #nb .wg-ln .wg-go:not(#_a) { display: inline !important; margin-left: 6px; white-space: nowrap; }
html body #nb .wg-top .nb-btn:not(#_a):not(#_b) { background: transparent !important; border: 0 !important; box-shadow: none !important; padding: 0 !important; font-weight: 700 !important; transform: none !important; cursor: default; }
#pkBox[hidden] { display: none; } #pkBox b { font-size: .9rem; color: #333; margin-top: 4px; }
#pkBox .pk-row { display: flex; flex-wrap: wrap; gap: 6px; }
#pkBox .pk-row button { padding: 5px 10px; border-radius: 999px; border: 1px solid #ddd; background: #fff; color: #333; font-size: .9rem; cursor: pointer; }
#pkBox .pk-row button.sw { width: 30px; height: 30px; padding: 0; border-radius: 50%%; border: 1px solid #ccc; }
#pkBox .pk-row button.on { outline: 2px solid #E38FA6; outline-offset: 2px; font-weight: 600; }
#pkBox .pk-reset { align-self: flex-end; margin-top: 4px; padding: 4px 10px; border-radius: 8px; border: 1px solid #ddd; background: #fff; color: #777; font-size: .8rem; cursor: pointer; }
#sCal, #skinBtn, .skin-row, #skinBox, #calBox, #cycleBox, #toTeacher, #navMsg, .nb-act, .rc-row, .nb-foot, .nb-prog, #mTop, #sCal { display: none !important; }
#nb { pointer-events: none; }
.nb-go::before { content: none !important; }
.nb-go .t { text-decoration: none !important; }
.p-when { font-family: var(--font-display); font-size: 1.35rem; color: var(--accent); margin: 2px 0 0; font-variant-numeric: tabular-nums; }
.p-stamp { grid-column: 3; grid-row: 1 / span 3; align-self: center; width: 56px; height: 32px; transform: rotate(var(--rot, -4deg)); mix-blend-mode: multiply; margin: -6px 0 -6px 4px; opacity: .92; }
.p-stamp svg { width: 100%%; height: 100%%; display: block; overflow: visible; }
.p-stamp.none { display: flex; flex-direction: column; align-items: center; justify-content: center; color: #8A8A8A; width: auto; min-width: 56px; height: auto; transform: none; line-height: 1.15; text-align: center; mix-blend-mode: normal; } .p-stamp.none b { font-size: .78rem; font-weight: 700; } .p-stamp.none span { font-size: .68rem; }
@media (prefers-color-scheme: dark) { .p-stamp { mix-blend-mode: normal; } }
.nb-item:has(.p-stamp) { grid-template-columns: 16px minmax(0, 1fr) auto; }
#nb .nb-item { padding: 3px 0; }
html.sk body #sPrev:not(#_a):not(#_b), html.sk body #sCur:not(#_a):not(#_b), html body #sPrev:not(#_a):not(#_b), html body #sCur:not(#_a):not(#_b) { font-size: .82rem !important; white-space: nowrap !important; padding-left: 8px !important; padding-right: 8px !important; }
/* 학부모 앱 글씨체는 푸어스토리 (학생 앱 기본과 같음) */
html body, html.sk body:not(#_p1):not(#_p2):not(#_p3), html.sk body *:not(#_p1):not(#_p2):not(#_p3), .p-stamp svg text { font-family: var(--pk-f, "Poor Story"), "IBM Plex Sans KR", "Apple SD Gothic Neo", "Malgun Gothic", system-ui, sans-serif !important; }
#nb small.nb-lv { display: none !important; } #nb .nb-item .t, #nb .nb-item .nb-t { color: #1f1f1f; } #nb .nb-item.done .t, #nb .nb-item.done .nb-go .t { text-decoration: none !important; color: #9a9a9a !important; } #nb .nb-item.done .nb-t small:not(.wt-line):not(.p-wt) { color: #9a9a9a; } #nb .p-wt { display: block; font-weight: 700; color: #333; }
.wt-line[data-live="1"]::after { content: attr(data-upd); font-weight: 400; opacity: .75; }
.p-sum .p-good { margin-top: 8px; padding-top: 8px; border-top: 1px dashed rgba(0,0,0,.15); } .p-sum .p-good b { color: #1f7a45; margin-right: 4px; } .p-sum .p-emo { font-size: 1.15em; margin-right: 2px; }
.p-sum .p-tmsg { margin-top: 10px; padding: 10px 12px; border-radius: 10px; background: rgba(255,255,255,.75); border-left: 4px solid #E38FA6; } .p-sum .p-tmsg b { display: block; font-size: .9em; color: #b0466a; margin-bottom: 2px; } .p-sum .p-tmsg p { margin: 0; white-space: pre-wrap; }
/* 학부모 앱은 핑크 노트 (학생 화면과 한눈에 구별) */
html.sk body, body { background: var(--pk-bg, #FBF2F5) !important; }
html.sk #nb.nb, #nb.nb { --p-bg: var(--pk-pp, #FFF9FB); --p-line: var(--pk-ln, #F1DCE2); --p-margin: #E38FA6; background-color: var(--pk-pp, #FFF9FB) !important; background-image: repeating-linear-gradient(rgba(0,0,0,0) 0px, rgba(0,0,0,0) 29px, var(--pk-ln, #F1DCE2) 29px, var(--pk-ln, #F1DCE2) 30px) !important; }
#nb .nb-g { margin-top: 0; padding-top: 2px; }
.p-sum { background: transparent; border: 0; border-radius: 0; padding: 4px 2px 6px; color: #2b2b2b; }
.p-sum h3 { margin: 0 0 4px; font-family: var(--font-display); font-weight: 400; font-size: 1.15rem; color: #2b2b2b; }
.p-sum p { margin: 0; line-height: 1.65; font-size: 1rem; }
.p-sum b.g { color: #1E8449; } .p-sum b.o { color: #C25E00; } .p-sum b.r { color: #C62828; }
@media (prefers-color-scheme: dark) { .p-sum { background: transparent; color: #F0E6CF; } .p-sum h3 { color: #F0E6CF; } }
.p-when small { font-family: var(--font-body); font-size: .85rem; color: var(--muted); margin-left: 8px; }
</style>
"""

# 학생 앱 코드에서 바꿀 곳 (정확히 1번씩 있어야 해요)
PATCHES = [
    # 탭: [숙제 검사 결과] (선생님이 검사 저장한 과제)  [새로 낸 과제] (그 뒤에 낸 과제가 있으면)
    ("""  function studentDates() {""",
     """  function pW(d) { return ((D && D.entries) || []).map(e => e && e.chkW && e.chkW[state.cls]).filter(w => w && (w.pub || window.ALRIM_PREVIEW || (w.at && w.at < 1797475500000)) && (!d || w.d === d) && (window.ALRIM_PREVIEW || (pDue(w.d) && !(w.at && typeof nextLessonT === 'function' && w.at < nextLessonT(state.cls, w.d))))); }   /* 다음 수업 날 전에 저장한 확인(실수)은 학부모에게 안 보여요 */
  /* 넘겨 받은(이월) 과제는 넘겨 받은 날의 검사로 확인돼요: 그 과제에 찍힌 제출 기록이 유효하면 확인한 것으로 봐요 */
  function pOk(it) { if (!it) return false; if (pW(it.date).length) return true; const w = it.chkW && it.chkW[state.cls]; return !!(w && w.d && w.d !== it.date && pW(w.d).some(x => x.d === w.d && x.at === w.at)); }
  function pDue(d) {   /* 숙제 확인 날(다음 수업)이 와야 결과를 보여요: 그 뒤 과제를 이미 냈거나, 오늘이 다음 수업 요일 이후 */
    const t0 = todayStr(); if (allAssignDates().some(x => x > d && x <= t0)) return true;
    const ds = lessonDates(state.cls); if (!ds.length) return true; const wd = new Set(ds.slice(-8).map(x => new Date(x + 'T00:00:00').getDay())), t = new Date(d + 'T00:00:00');
    for (let i = 1; i <= 14; i++) { t.setDate(t.getDate() + 1); if (wd.has(t.getDay())) { const n = t.getFullYear() + '-' + String(t.getMonth() + 1).padStart(2, '0') + '-' + String(t.getDate()).padStart(2, '0'); return t0 >= n; } } return true; }   /* 12/17 오전까지 저장한 검사는 이미 보냈던 것으로 */   /* 선생님이 '최종 제출'한 검사만 (미리보기는 모두) */
  function hwParts(task) { const L = String(task || '').split(String.fromCharCode(10)).map(x => x.trim()).filter(Boolean), re = /^([(]?[0-9]{1,2}[ ]*[).]|[①-⑳])/;
    if (L.filter(x => re.test(x)).length < 2) return null; const g = [], lineOf = [];
    L.forEach(x => { if (re.test(x)) g.push([x]); else if (g.length) g[g.length - 1].push(x); lineOf.push(re.test(x) ? g.length - 1 : -1); });
    return { parts: g, lineOf }; }
  function pDot(it, li, d) {   /* 빨간 체크: 번호 과제는 번호 줄에만 (그 번호 결과대로), 번호 없는 과제는 그대로 */
    const P = hwParts(it.task); if (!P) return d; const k = P.lineOf[li]; if (k < 0) return false;
    const L = (pOk(it) && (it.chkL || {})[state.cls]) || null; return L ? L[k] === 'done' : d; }
  function pLineStamp(it, li) {   /* 1) 2)로 나뉜 과제는 번호 줄마다 도장 */
    const at = (pW(state.date).pop() || {}).at, P = hwParts(it.task), L = ((it.chkL || {})[state.cls]) || null;
    if (!P) return li === 0 ? pStamp(pChk(it), at) : null;
    const k = P.lineOf[li]; return k >= 0 ? pStamp(L ? L[k] || '' : pChk(it), at) : null; }   /* 1) 2) 번호 줄마다 도장 (번호별 검사가 없던 과제는 전체 결과를 줄마다) */
  /* 다음 수업 날짜: 지난 수업 요일로 짐작해요 (예: 월·수 수업이면 수요일 다음은 월요일) */
  function pNext() { const ds = lessonDates(state.cls), cur = studentDates().cur || todayStr(); if (!ds.length) return '';
    const wd = new Set(ds.slice(-8).map(d => new Date(d + 'T00:00:00').getDay())); const t = new Date(cur + 'T00:00:00'), y = new Date(todayStr() + 'T00:00:00'); y.setDate(y.getDate() - 1); if (t < y) t.setTime(y.getTime());   /* 이미 지난 날짜는 빼고 오늘부터 */
    for (let i = 1; i <= 14; i++) { t.setDate(t.getDate() + 1); if (wd.has(t.getDay())) return t.getFullYear() + '-' + String(t.getMonth() + 1).padStart(2, '0') + '-' + String(t.getDate()).padStart(2, '0'); } return ''; }
  const pMD = (d) => { const t = new Date(d + 'T00:00:00'); return (t.getMonth() + 1) + '.' + t.getDate() + '(' + '일월화수목금토'[t.getDay()] + ')'; };
  function pStamp(c, at) {   /* 선생님 숙제 검사 도장 */
    const S = ({ done: ['완료', '#1E8449'], part: ['일부만 완료', '#D9730D'], no: ['안 함', '#C62828'], skip: ['제외', '#7A7A7A'] })[c];
    const w = document.createElement('div'); w.className = 'p-stamp' + (S ? '' : ' none'); w.setAttribute('role', 'img');
    if (!S) { const nx = pNext(); w.innerHTML = '<b>확인 예정</b>' + (nx ? '<span>' + pMD(nx) + '</span>' : ''); w.setAttribute('aria-label', '확인 예정' + (nx ? ' ' + kShort(nx) : '')); return w; }
    const d = at ? new Date(at) : null, ds = d ? (d.getMonth() + 1) + '.' + d.getDate() : '';
    w.setAttribute('aria-label', '과제 확인 ' + S[0]); if (S[0].length > 4) w.style.width = '72px'; w.style.setProperty('--sc', S[1]); w.style.setProperty('--rot', (c === 'done' ? -5 : c === 'part' ? 4 : -3) + 'deg');
    const id = 'pa' + Math.random().toString(36).slice(2, 8), big = S[0].length > 4 ? 9 : S[0].includes(' ') ? 21 : 25;
    w.innerHTML = `<svg viewBox="0 0 120 68" aria-hidden="true"><g fill="var(--sc)">
      <text x="60" y="40" font-size="${big + 9}" font-weight="900" text-anchor="middle" font-family="Jua, 'Poor Story', sans-serif">${S[0]}</text>
      <text x="60" y="58" font-size="11" font-weight="700" text-anchor="middle" letter-spacing="1" opacity=".8">${ds ? '확인 ' + ds : '숙제 확인'}</text></g></svg>`;
    return w;
  }
  function pSummary() {   /* 숙제 검사 결과를 학부모가 읽기 쉬운 문장으로 요약 (결과 자료로 자동 작성) */
    let box = $('pSum'); const sv = $('studentView'); if (!sv) return;
    if (!box) { box = el('section', 'p-sum'); box.id = 'pSum'; box.setAttribute('aria-live', 'polite'); const nb = $('nb'); nb.parentNode.insertBefore(box, nb); }
    const W = pW(state.date); if (!W.length) { box.hidden = true; return; } box.hidden = false;
    { const cs = W.map(w => w.sum).filter(Boolean).pop(); if (cs) {   /* 선생님이 고친 요약이 있으면 그대로 (태그는 b·p·span·br만) */
      const tp = document.createElement('template'); tp.innerHTML = cs; tp.content.querySelectorAll('*').forEach(n => { if (!['B', 'P', 'SPAN', 'BR', 'DIV'].includes(n.tagName)) { n.replaceWith(document.createTextNode(n.textContent)); return; } [...n.attributes].forEach(at => { if (at.name !== 'class' && at.name !== 'aria-label') n.removeAttribute(at.name); }); });
      box.textContent = ''; box.append(el('h3', null, '과제 확인 요약'), tp.content); return; } }
    const its = currentItems(), who = state.cls || '학생', plain = (t) => String(t || '').split(String.fromCharCode(10))[0].replace(/[{]([^{}:]{1,6}):([^{}]+?)[}]/g, '$2').trim();
    const c = { done: [], part: [], no: [], skip: [] }; its.forEach(it => { const P = hwParts(it.task), L = (it.chkL || {})[state.cls]; if (P && L) P.parts.forEach((pt, k) => { if (c[L[k]]) c[L[k]].push({ task: (it.subject ? it.subject + ' ' : '') + pt.join(' ') }); }); else { const k = pChk(it); if (c[k]) c[k].push(it); } });
    const N = c.done.length + c.part.length + c.no.length + its.filter(it => !pChk(it)).length, S = [];
    if (!N) S.push(`이번에 확인할 과제가 없었어요.`);
    else if (c.done.length === N) S.push(`${who} 학생은 지난 숙제 ${N}개를 <b class="g">모두 해 왔어요</b>. 아주 잘했어요!`);
    else {   /* 몇 개 중 몇 개가 아니라, 무엇을 다 했고 무엇을 일부만 했고 무엇을 못 끝냈는지 과제 이름으로 */
      const nm = (x) => { const t = plain(x.task); return '‘' + (x.subject && t.indexOf(x.subject) !== 0 ? x.subject + ' ' : '') + t + '’'; },   /* '듣기 듣기 19-20회'처럼 과목 이름이 두 번 나오지 않게 */ ls = (a) => a.length > 3 ? a.slice(0, 3).map(nm).join(', ') + ` 등 ${a.length}개` : a.map(nm).join(', ');
      const un = its.filter(it => !pChk(it)), cl = [];
      if (c.done.length) cl.push(['g', ls(c.done) + '는 다 했', '고', '어요']);
      if (c.part.length) cl.push(['o', ls(c.part) + '는 일부만 했', '고', '어요']);
      if (c.no.length) cl.push(['r', ls(c.no) + '는 과제를 끝내지 못했', '고', '어요']);
      if (un.length) cl.push(['', ls(un) + '는 아직 확인 전이', '고', '에요']);
      S.push(`${who} 학생은 ` + cl.map((x, i) => { const t = x[1] + (i < cl.length - 1 ? x[2] : x[3]); return x[0] ? `<b class="${x[0]}">${t}</b>` : t; }).join(', ') + '.'); }
    if (its.some(it => it.words && !isPron(it))) { const v = Math.floor(wtSince(state.date)), m = Math.floor(v / 60), gap = Math.ceil((WT_MIN - v) / 60);
      S.push(v >= WT_MIN ? `단어 학습은 <b class="g">${m}분</b>으로 목표 30분을 채웠어요.` : `단어 학습은 <b class="r">${m}분</b>으로 목표 30분까지 ${gap}분이 모자랐어요.`); }
    const T = its.map(it => it.wtR && it.wtR[state.cls]).filter(Boolean).pop();
    if (T) S.push(T.x || T.h ? `수업 단어 시험은 ${T.n}개 중 <b class="r">${T.x}개를 틀렸어요</b>` + (T.h ? ` (반만 맞은 단어 ${T.h}개)` : '') + '.' : `수업 단어 시험은 ${T.n}개를 <b class="g">모두 맞혔어요</b>.`);
    const left = [...c.no, ...c.part].map(it => '‘' + plain(it.task) + '’');
    if (left.length) S.push(`다음 수업 전까지 ${left.slice(0, 3).join(', ')}${left.length > 3 ? ` 등 ${left.length}개` : ''}를 마무리하도록 챙겨 주세요.`);
    const sd = studentDates(); if (sd.prev && state.date === sd.prev) S.push('오늘 새로 낸 과제는 위의 ‘새로 낸 과제’ 탭에서 볼 수 있어요.');
    /* 잘하고 있는 점 하나 (결과 자료로 자동) */
    let G = ''; const tx = T && T.n ? (T.x || 0) / T.n : null, wv = its.some(it => it.words && !isPron(it)) ? wtSince(state.date) : -1;
    if (T && !T.x && !T.h) G = '수업 단어 시험을 하나도 틀리지 않을 만큼 단어를 꼼꼼히 외워 왔어요.';
    else if (wv >= WT_MIN) G = '단어 학습 시간을 목표만큼 꾸준히 채우고 있어요.';
    else if (tx !== null && tx <= 0.15) G = '수업 단어 시험에서 대부분을 맞힐 만큼 단어를 잘 외워 왔어요.';
    else if (c.done.length) G = '‘' + plain(c.done[0].task) + '’' + (c.done.length > 1 ? ` 등 ${c.done.length}개 과제를` : ' 과제를') + ' 빠짐없이 해 왔어요.';
    else if (c.part.length) G = '‘' + plain(c.part[0].task) + '’ 과제를 끝까지는 못 했지만 스스로 시작했어요.';
    box.innerHTML = '<h3>과제 확인 요약</h3><p>' + S.join(' ') + '</p>' + (G ? '<p class="p-good"><span class="p-emo" aria-label="칭찬">😊👍</span> ' + G + '</p>' : '');
  }
  function pDate() { const sd = studentDates(); return (state.date && [sd.prev, sd.cur].includes(state.date)) ? state.date : (sd.prev || sd.cur || todayStr()); }
  function studentDates() {
    if (window.ALRIM_PARENT) { const cs = pW().map(w => w.d).sort(), c = cs[cs.length - 1] || '', ps = allAssignDates().filter(d => d <= todayStr()), last = ps[ps.length - 1] || '';
      if (c && last > c) return { prev: c, cur: last };   /* 학생 화면처럼 늘 탭 2개: 지난 과제(확인 결과) · 이번 과제 */
      const cur = c || last, prv = cs.filter(d => d < cur).pop() || ps.filter(d => d < cur).pop() || ''; return { prev: prv, cur }; }"""),
    ("""      $('sPrev').textContent = '지난 과제' + (sd.prev ? ' · ' + kShort(sd.prev) : '');""",
     """      $('sPrev').textContent = '지난 과제' + (sd.prev ? ' · ' + kShort(sd.prev) : '');
      if (window.ALRIM_PARENT) { if (sd.prev) { $('sPrev').textContent = '과제 확인 결과 · ' + kShort(sd.prev); if (pW(sd.prev).length) { const ts = el('span', 'p-tabst', '과제 확인 완료'); ts.setAttribute('aria-label', '과제 확인 완료'); $('sPrev').append(ts); } } $('sCur').textContent = (pW(sd.cur).length ? '과제 확인 결과 · ' : '새로 낸 과제 · ') + kShort(sd.cur); }"""),
    # 위쪽: 수업 날짜 (3/8) · 선생님 검사 저장 시각
    ("""    $('sSub').textContent = SEED && SEED.updated ? '과제 ' + fmtTime(SEED.updated) + ' 업데이트' : '';""",
     """    $('sSub').textContent = SEED && SEED.updated ? '과제 ' + fmtTime(SEED.updated) + ' 업데이트' : '';
    if (window.ALRIM_PARENT) { const cd = state.date, ps = (state.cls && cd) ? sessionAt(state.cls, cd) : null; let pw = $('pWhen'); if (!pw) { pw = el('p', 'p-when'); pw.id = 'pWhen'; $('sTitle').after(pw); }
      pw.textContent = cd ? '수업 날짜 ' + kLong(cd) + (ps ? ' (' + ps.k + '/' + CYCLE + ')' : '') : '아직 수업 기록이 없어요'; $('sTitle').textContent = (state.cls ? state.cls + ' ' : '') + '과제';
      const at = pW(cd).map(w => w.pubAt || w.at).sort().pop(); if (at) $('sSub').textContent = '선생님 숙제 확인 ' + fmtTime(at); else { const nx = pNext(); if (nx) $('sSub').textContent = '확인 예정 ' + kShort(nx) + ' (다음 수업)'; } setTimeout(pSummary, 0); }"""),
    ("""    if (state.mode === 'student') return studentDates().cur || todayStr();""",
     """    if (window.ALRIM_PARENT) return pDate();
    if (state.mode === 'student') return studentDates().cur || todayStr();"""),
    ("""  function setDate(d, auto) {""",
     """  function setDate(d, auto) { if (window.ALRIM_PARENT) { const sd = studentDates(); if (!(d && [sd.prev, sd.cur].includes(d))) d = sd.prev || sd.cur || todayStr(); }"""),
    ("""  function wtRender() {""",
     """  function wtRender() { if (window.ALRIM_PARENT) setTimeout(pSummary, 0);"""),
    # 완료 = 선생님 숙제 검사의 '했음'
    ("""const isDone = (it) => !!DONE[doneKey(it)];""",
     """const pChk = (it) => (it && it.chk && it.chk[state.cls] && pOk(it) && it.chk[state.cls]) || '';
  const isDone = (it) => window.ALRIM_PARENT ? pChk(it) === 'done' : !!DONE[doneKey(it)];"""),
    # 과제마다 검사 결과 · 수업 단어 시험 틀린 개수
    ("""const tx = el('div', 'nb-t'); tx.append(taskSpan(hasN ? fixN(t00) : cn(++no) + ' ' + t00));""",
     """const tx = el('div', 'nb-t'); tx.append(taskSpan(hasN ? fixN(t00) : cn(++no) + ' ' + t00));
        if (window.ALRIM_PARENT && (pChk(it) || pW(state.date).length)) { const st = pLineStamp(it, 0); if (st) row.append(st); }
        else if (window.ALRIM_PARENT) row.append(pStamp('', 0));   /* 새로 낸 과제: 확인 예정 (다음 수업 날짜) */
        if (window.ALRIM_PARENT) { const dt = row.querySelector('.nb-dot'); if (dt && !pDot(it, 0, d)) dt.textContent = ''; }"""),
    ("""tl.slice(1).forEach(t2 => { const r2 = el('div', 'nb-item' + (d ? ' done' : '')); r2.append(el('span', 'nb-dot', d ? '✓' : '')); const t3 = el('div', 'nb-t'); t3.append(taskSpan(hasN ? fixN(t2) : t2)); r2.append(t3); sec.append(r2); });""",
     """tl.slice(1).forEach((t2, li) => { const r2 = el('div', 'nb-item' + (d ? ' done' : '')); r2.append(el('span', 'nb-dot', pDot(it, li + 1, d) ? '✓' : '')); const t3 = el('div', 'nb-t'); t3.append(taskSpan(hasN ? fixN(t2) : t2)); r2.append(t3); if (window.ALRIM_PARENT && (pChk(it) || pW(state.date).length)) { const st = pLineStamp(it, li + 1); if (st) r2.append(st); } sec.append(r2); });"""),
    # 단어 학습 시간: 학생 앱과 같은 계산 (구간 끝 = 선생님이 숙제 검사를 저장한 때)
    # 단어 학습 기록을 마지막으로 불러온 시각 (새 과제 탭 '업데이트' 표시)
    ("""WT_ROWS = rows;""", """WT_ROWS = rows; window.__wtAt = Date.now();"""),
    # 학부모: 과목 동그라미는 체크 대신 번호로
    ("""sec.append(el('span', 'nb-num', g.items.every(isDone) ? '✓' : String(gi + 1)));""", """sec.append(el('span', 'nb-num', window.ALRIM_PARENT ? String(gi + 1) : g.items.every(isDone) ? '✓' : String(gi + 1)));"""),
    # 학부모 앱은 핑크 노트로 (교사가 학생 화면과 한눈에 구별)
    ("""  function skinGet() { try {""", """  function skinGet() { if (window.ALRIM_PARENT) return { h: 340, k: 1 }; try {"""),
    ("""function wtLines() { document.querySelectorAll('.wt-line').forEach(x => { const v = wtSince(x.dataset.from || ''), ok = v >= WT_MIN;""",
     """function wtLines() { document.querySelectorAll('.wt-line').forEach(x => { if (window.ALRIM_PARENT) {   /* 학부모: 총 학습시간 + 단어시험 오답률만 */
      const fr = x.dataset.from || '', chk = pW(fr).length; if (!chk && fr !== studentDates().cur) { x.hidden = true; return; } x.hidden = false;
      if (WT_ROWS === null) { x.style.color = '#888'; x.textContent = '총 학습시간: 불러오는 중…'; return; }
      const v = wtSince(fr), t = new Date(window.__wtAt || Date.now()), upd = chk ? '' : ` · 업데이트 ${t.getMonth() + 1}/${t.getDate()} ${String(t.getHours()).padStart(2, '0')}:${String(t.getMinutes()).padStart(2, '0')}`;
      x.style.color = v >= WT_MIN ? '#15803d' : '#dc2626'; x.textContent = '총 학습시간: ' + wtFmtS(v) + upd;
      let pw = x.nextElementSibling; if (!pw || !pw.classList.contains('p-wt')) { pw = el('small', 'p-wt'); x.after(pw); }
      const R = items().filter(e => e.date === fr && e.wtR && e.wtR[state.cls]).map(e => e.wtR[state.cls]).pop();
      pw.hidden = !(R && R.n); if (R && R.n) pw.textContent = '단어시험: 오답 ' + Math.round((R.x || 0) / R.n * 100) + '%';
      return; }
    const v = wtSince(x.dataset.from || ''), ok = v >= WT_MIN;"""),
]


def build(sid, name):
    src = subprocess.run(['git', 'show', f'{REV}:{sid}.html'], cwd=ROOT, capture_output=True, text=True, check=True).stdout if REV \
        else (ROOT / f'{sid}.html').read_text(encoding='utf-8')
    cut = src.index('</script>', src.index('window.__TEMPLATE__')) + 9   # 템플릿 문자열은 건드리지 않아요
    pre, body = src[:cut], src[cut:]
    for old, new in PATCHES:
        n = body.count(old)
        assert n == 1, (sid, n, old[:60])
        body = body.replace(old, new)
    src = pre + body
    mark = '<!-- ================= 학생 화면 ================= -->'
    assert src.count(mark) == 1
    src = src.replace(mark, HEAD_JS % {'id': sid} + mark)
    src = src.replace('<title>', '<title>[학부모] ', 1) if '<title>' in src.split('<script>window.__TEMPLATE__')[0] else src
    import re; src = re.sub(r'github-sync\.js\?v=[\w-]+', 'github-sync.js?v=20261221-p1', src)
    (ROOT / f'parent-{sid}.html').write_text(src, encoding='utf-8')
    print('made', f'parent-{sid}.html', len(src))


for sid, name in PAGES.items():
    build(sid, name)
