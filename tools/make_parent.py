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
window.ALRIM_PARENT = 1; window.ALRIM_ID = '%(id)s';
(function () { var f = window.fetch; window.fetch = function (u, o) { if (o && String(o.method || '').toUpperCase() === 'POST') return Promise.resolve(new Response('')); return f.apply(this, arguments); }; })();
setInterval(function () { if (!document.hidden) location.reload(); }, 3600000);   /* 매 시간 자동 새로고침 */
document.addEventListener('visibilitychange', function () { if (!document.hidden && Date.now() - (window.__pt || 0) > 3600000) location.reload(); }); window.__pt = Date.now();
</script>
<style>
#studentView > .row, .skin-row, #skinBox, #calBox, #cycleBox, #toTeacher, #navMsg, .nb-act, .nb-foot, .nb-prog, #mTop, #sCal { display: none !important; }
#nb { pointer-events: none; }
.nb-go::before { content: none !important; }
.nb-go .t { text-decoration: none !important; }
.p-when { font-family: var(--font-display); font-size: 1.35rem; color: var(--accent); margin: 2px 0 0; font-variant-numeric: tabular-nums; }
.p-when small { font-family: var(--font-body); font-size: .85rem; color: var(--muted); margin-left: 8px; }
</style>
"""

# 학생 앱 코드에서 바꿀 곳 (정확히 1번씩 있어야 해요)
PATCHES = [
    # 위쪽: 수업 날짜(회차)
    ("""    $('sSub').textContent = SEED && SEED.updated ? '과제 ' + fmtTime(SEED.updated) + ' 업데이트' : '';""",
     """    $('sSub').textContent = SEED && SEED.updated ? '과제 ' + fmtTime(SEED.updated) + ' 업데이트' : '';
    if (window.ALRIM_PARENT) { const cd = studentDates().cur, ps = (state.cls && cd) ? sessionAt(state.cls, cd) : null; let pw = $('pWhen'); if (!pw) { pw = el('p', 'p-when'); pw.id = 'pWhen'; $('sTitle').after(pw); }
      pw.textContent = cd ? '수업 날짜 ' + kLong(cd) + (ps ? ' (' + ps.k + '회차)' : '') : '아직 수업 기록이 없어요';
      if (ps) pw.append(el('small', null, ps.n + '번째 수업')); $('sTitle').textContent = (state.cls ? state.cls + ' ' : '') + '과제 · 학부모용'; }"""),
    # 날짜는 늘 가장 최근 수업의 과제로 고정 (앞으로의 과제는 안 보여요)
    ("""  function setDate(d, auto) { state.date = d;""",
     """  function setDate(d, auto) { if (window.ALRIM_PARENT) { d = studentDates().cur || todayStr(); auto = true; } state.date = d;"""),
    # 완료 표시: 학생이 누른 '완료'를 결과 시트에서 읽어요
    ("""      const old = WT_ROWS ? wtTotal() : null; WT_ROWS = rows;""",
     """      const old = WT_ROWS ? wtTotal() : null; WT_ROWS = rows; if (window.ALRIM_PARENT) { parentDone(rows); setTimeout(refresh, 0); }"""),
    ("""  async function wtLoad() {""",
     """  function parentDone(rows) {   /* 학부모 앱: 시트의 '완료' 기록(1=완료, 0=취소)을 시간 순서대로 적용 */
    DONE = {};
    rows.filter(r => (r[1] || '').trim() === state.cls && (r[2] || '').trim() === '완료').map(r => [tsMs(r[0]), r]).sort((a, b) => a[0] - b[0])
      .forEach(([, r]) => { const id = String(r[4] || '').split('|')[0].trim(); if (!id) return; if ((r[3] || '').trim() === '0') delete DONE[id]; else DONE[id] = 1; });
  }
  async function wtLoad() {"""),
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
    import re; src = re.sub(r'github-sync\.js\?v=[\w-]+', 'github-sync.js?v=20261216-p1', src)
    (ROOT / f'parent-{sid}.html').write_text(src, encoding='utf-8')
    print('made', f'parent-{sid}.html', len(src))


for sid, name in PAGES.items():
    build(sid, name)
