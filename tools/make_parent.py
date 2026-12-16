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
window.ALRIM_PARENT = 1; window.ALRIM_ID = '%(id)s'; window.ALRIM_PREVIEW = /preview/.test(location.search);
(function () { var f = window.fetch; window.fetch = function (u, o) { if (o && String(o.method || '').toUpperCase() === 'POST') return Promise.resolve(new Response('')); return f.apply(this, arguments); }; })();
setInterval(function () { if (!document.hidden) location.reload(); }, 3600000);   /* 매 시간 자동 새로고침 */
document.addEventListener('visibilitychange', function () { if (!document.hidden && Date.now() - (window.__pt || 0) > 3600000) location.reload(); }); window.__pt = Date.now();
</script>
<style>
#sCal, #skinBtn, .skin-row, #skinBox, #calBox, #cycleBox, #toTeacher, #navMsg, .nb-act, .nb-foot, .nb-prog, #mTop, #sCal { display: none !important; }
#nb { pointer-events: none; }
.nb-go::before { content: none !important; }
.nb-go .t { text-decoration: none !important; }
.p-when { font-family: var(--font-display); font-size: 1.35rem; color: var(--accent); margin: 2px 0 0; font-variant-numeric: tabular-nums; }
.p-when small { font-family: var(--font-body); font-size: .85rem; color: var(--muted); margin-left: 8px; }
</style>
"""

# 학생 앱 코드에서 바꿀 곳 (정확히 1번씩 있어야 해요)
PATCHES = [
    # 탭: [숙제 검사 결과] (선생님이 검사 저장한 과제)  [새로 낸 과제] (그 뒤에 낸 과제가 있으면)
    ("""  function studentDates() {""",
     """  function pW(d) { return ((D && D.entries) || []).map(e => e && e.chkW && e.chkW[state.cls]).filter(w => w && (!d || w.d === d)); }
  function pDate() { const sd = studentDates(); return (state.date && [sd.prev, sd.cur].includes(state.date)) ? state.date : (sd.prev || sd.cur || todayStr()); }
  function studentDates() {
    if (window.ALRIM_PARENT) { const c = pW().map(w => w.d).sort().pop() || '', ps = allAssignDates().filter(d => d <= todayStr()), last = ps[ps.length - 1] || ''; return (c && last > c) ? { prev: c, cur: last } : { prev: '', cur: c || last }; }"""),
    ("""      $('sPrev').textContent = '지난 과제' + (sd.prev ? ' · ' + kShort(sd.prev) : '');""",
     """      $('sPrev').textContent = '지난 과제' + (sd.prev ? ' · ' + kShort(sd.prev) : '');
      if (window.ALRIM_PARENT) { if (sd.prev) $('sPrev').textContent = '숙제 검사 결과 · ' + kShort(sd.prev); $('sCur').textContent = (pW(sd.cur).length ? '숙제 검사 결과 · ' : '새로 낸 과제 · ') + kShort(sd.cur); }"""),
    # 위쪽: 수업 날짜 (3/8) · 선생님 검사 저장 시각
    ("""    $('sSub').textContent = SEED && SEED.updated ? '과제 ' + fmtTime(SEED.updated) + ' 업데이트' : '';""",
     """    $('sSub').textContent = SEED && SEED.updated ? '과제 ' + fmtTime(SEED.updated) + ' 업데이트' : '';
    if (window.ALRIM_PARENT) { const cd = state.date, ps = (state.cls && cd) ? sessionAt(state.cls, cd) : null; let pw = $('pWhen'); if (!pw) { pw = el('p', 'p-when'); pw.id = 'pWhen'; $('sTitle').after(pw); }
      pw.textContent = cd ? '수업 날짜 ' + kLong(cd) + (ps ? ' (' + ps.k + '/' + CYCLE + ')' : '') : '아직 수업 기록이 없어요'; $('sTitle').textContent = (state.cls ? state.cls + ' ' : '') + '과제 · 학부모용';
      const at = pW(cd).map(w => w.at).sort().pop(); if (at) $('sSub').textContent = '선생님 숙제 검사 ' + fmtTime(at) + ' 저장'; }"""),
    ("""    if (state.mode === 'student') return studentDates().cur || todayStr();""",
     """    if (window.ALRIM_PARENT) return pDate();
    if (state.mode === 'student') return studentDates().cur || todayStr();"""),
    ("""  function setDate(d, auto) {""",
     """  function setDate(d, auto) { if (window.ALRIM_PARENT) { const sd = studentDates(); if (!(d && [sd.prev, sd.cur].includes(d))) d = sd.prev || sd.cur || todayStr(); }"""),
    # 완료 = 선생님 숙제 검사의 '했음'
    ("""const isDone = (it) => !!DONE[doneKey(it)];""",
     """const pChk = (it) => (it && it.chk && it.chk[state.cls]) || '';
  const isDone = (it) => window.ALRIM_PARENT ? pChk(it) === 'done' : !!DONE[doneKey(it)];"""),
    # 과제마다 검사 결과 · 수업 단어 시험 틀린 개수
    ("""const tx = el('div', 'nb-t'); tx.append(taskSpan(tl.length > 1 ? tl[0] : it.task));""",
     """const tx = el('div', 'nb-t'); tx.append(taskSpan(tl.length > 1 ? tl[0] : it.task));
        if (window.ALRIM_PARENT && (pChk(it) || pW(state.date).length)) { const L = ({ done: ['✅ 했음', '#15803d'], part: ['🔶 일부만 했음', '#b45309'], no: ['❌ 안 했음', '#dc2626'], skip: ['➖ 검사에서 제외', '#6b7280'] })[pChk(it)] || ['· 검사 표시 없음', '#6b7280']; const ck = el('small', 'p-chk', L[0]); ck.style.cssText = 'display:block;font-weight:700;color:' + L[1]; tx.append(ck); }
        if (window.ALRIM_PARENT && it.wtR && it.wtR[state.cls]) { const wr = it.wtR[state.cls], wx = el('small', 'p-wt', '📝 수업 단어 시험 ' + wr.n + '개 중 틀림 ' + wr.x + '개' + (wr.h ? ' · △ ' + wr.h + '개' : '') + (wr.x || wr.h ? '' : ' · 모두 맞힘')); wx.style.cssText = 'display:block;font-weight:700;color:' + (wr.x ? '#dc2626' : '#15803d'); tx.append(wx); }"""),
    # 단어 학습 시간: 선생님이 검사 저장한 그때의 시간 (실시간 아님)
    ("""function wtLines() { document.querySelectorAll('.wt-line').forEach(x => { const v = wtSince(x.dataset.from || ''), ok = v >= WT_MIN;""",
     """function wtLines() { document.querySelectorAll('.wt-line').forEach(x => { if (window.ALRIM_PARENT) { const fz = pW(state.date).pop(); if (!fz) { x.hidden = true; return; } x.hidden = false; const ok = fz.ws >= WT_MIN; x.style.color = ok ? '#15803d' : '#dc2626'; x.textContent = (ok ? '✅ ' : '⏱ ') + '단어 학습 ' + wtFmtS(fz.ws) + (ok ? ' · 최소 30분 채움' : ' / 최소 30분') + ' (검사 때 기록)'; return; }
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
    import re; src = re.sub(r'github-sync\.js\?v=[\w-]+', 'github-sync.js?v=20261216-p2', src)
    (ROOT / f'parent-{sid}.html').write_text(src, encoding='utf-8')
    print('made', f'parent-{sid}.html', len(src))


for sid, name in PAGES.items():
    build(sid, name)
