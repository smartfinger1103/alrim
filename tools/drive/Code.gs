/* 알림장 제출함: 학생앱의 녹음·과제 사진을 선생님 구글 드라이브에 저장해요. (파일은 비공개, 선생님만 볼 수 있어요)
   권한은 '이 스크립트가 만든 파일만'(drive.file) 써요. 드라이브의 다른 파일은 볼 수 없어요. appsscript.json 도 함께 바꿔야 해요. */
var TEACHER_PAGE = 'https://smartfinger1103.github.io/alrim/teacher.html';

/* ① 맨 처음 한 번만 실행하세요. 아래 '실행 로그'에 나오는 주소를 선생님 컴퓨터에서 한 번 열면 끝이에요. */
function setup() {
  var P = PropertiesService.getScriptProperties();
  if (!P.getProperty('FOLDER')) P.setProperty('FOLDER', newFolder_('알림장 제출함', null));
  if (!P.getProperty('TKEY')) P.setProperty('TKEY', (Utilities.getUuid() + Utilities.getUuid()).replace(/-/g, ''));
  Logger.log('이 주소는 비밀번호와 같아요. 다른 사람에게 보내지 말고, 선생님 컴퓨터에서 한 번 열어 주세요:\n\n' + TEACHER_PAGE + '#rec=' + P.getProperty('TKEY'));
}

function newFolder_(name, parent) { var r = { name: name, mimeType: 'application/vnd.google-apps.folder' }; if (parent) r.parents = [parent]; return Drive.Files.create(r, null, { fields: 'id' }).id; }

function doGet() { return ContentService.createTextOutput('알림장 제출함이 켜져 있어요.'); }

function doPost(e) {
  var r;
  try { r = handle_(JSON.parse(e.postData.contents)); } catch (x) { r = { ok: false, err: 'server' }; console.error(x); }
  return ContentService.createTextOutput(JSON.stringify(r)).setMimeType(ContentService.MimeType.JSON);
}

function handle_(b) {
  var P = PropertiesService.getScriptProperties(), isT = !!b.t && b.t === P.getProperty('TKEY');
  if (b.op === 'up') return up_(P, b);
  if (b.op === 'del') return del_(P, b, isT);
  if (!isT) return { ok: false, err: 'key' };
  if (b.op === 'list') return list_(P, b);
  /* 교사앱이 파일을 바로 내려받는 1시간짜리 열쇠 (이 스크립트가 만든 파일만 열려요) */
  if (b.op === 'tok') return { ok: true, tok: ScriptApp.getOAuthToken() };
  return { ok: false, err: 'op' };
}

function txt_(s, n) { return String(s == null ? '' : s).replace(/[\u0000-\u001f]/g, ' ').slice(0, n); }
function cid_(s) { return /^[A-Za-z0-9]{24,40}$/.test(s || '') ? s : ''; }

function up_(P, b) {
  var cid = cid_(b.cid), m = b.m || {}, ext = { 'audio/mpeg': 'mp3', 'audio/mp4': 'm4a', 'audio/wav': 'wav', 'image/jpeg': 'jpg' }[b.mime];
  if (!cid || !ext || typeof b.data !== 'string') return { ok: false, err: 'bad' };
  if (P.getProperty('f_' + cid)) return { ok: true };          /* 이미 받은 파일 (다시 보내기) */
  if (b.data.length > 28000000) return { ok: false, err: 'big' };
  var who = txt_(m.who, 12).replace(/[^가-힣A-Za-z ]/g, ''); if (!who) return { ok: false, err: 'bad' };
  var C = CacheService.getScriptCache(), hk = 'n' + Math.floor(Date.now() / 3600000), cnt = +(C.get(hk) || 0); if (cnt > 400) return { ok: false, err: 'many' }; C.put(hk, String(cnt + 1), 3700);
  /* 학생별 폴더 */
  var dk = 'd_' + who, dir = P.getProperty(dk); if (!dir) { var K = LockService.getScriptLock(); K.waitLock(20000); try { dir = P.getProperty(dk); if (!dir) { dir = newFolder_(who, P.getProperty('FOLDER')); P.setProperty(dk, dir); } } finally { K.releaseLock(); } }
  var day = txt_(m.hw, 10).slice(5), nm = [who, day, m.kind === 'rec' ? txt_(m.name, 60) : txt_(m.subj, 20) + ' 사진'].join('_').replace(/[\\\/:*?"<>|]/g, ' ') + '.' + ext;
  var f = Drive.Files.create({ name: nm, mimeType: b.mime, parents: [dir] }, Utilities.newBlob(Utilities.base64Decode(b.data), b.mime, nm), { fields: 'id' });
  P.setProperty('f_' + cid, JSON.stringify({ id: f.id, who: who, kind: m.kind === 'rec' ? 'rec' : 'photo', subj: txt_(m.subj, 20), task: txt_(m.task, 80), hw: txt_(m.hw, 10), name: txt_(m.name, 60), sec: +m.sec || 0, shot: txt_(m.shot, 16), at: +m.at || Date.now(), mime: b.mime }));
  return { ok: true };
}

/* 삭제: 학생은 자기 폰에만 있는 파일 번호(cid)를 알아야 지울 수 있어요. 드라이브 휴지통으로 가요 (30일 뒤 완전히 삭제) */
function del_(P, b, isT) {
  (b.cids || []).slice(0, 60).forEach(function (c) {
    if (!cid_(c)) return; var v = P.getProperty('f_' + c);
    if (v) { try { Drive.Files.update({ trashed: true }, JSON.parse(v).id); } catch (x) { console.warn(x); } P.deleteProperty('f_' + c); }
  });
  return { ok: true };
}

function list_(P, b) {
  var all = P.getProperties(), out = [];
  Object.keys(all).forEach(function (k) { if (k.slice(0, 2) !== 'f_') return; var o = JSON.parse(all[k]); if (b.who && o.who !== b.who) return; o.cid = k.slice(2); out.push(o); });
  out.sort(function (x, y) { return x.at - y.at; });
  return { ok: true, items: out };
}
