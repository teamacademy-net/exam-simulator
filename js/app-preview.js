/* ExamSim – a computer-based exam simulator (no build step, no server needed).
   PREVIEW version: Certification Exam Centre dashboard, simpler welcome step, per-exam settings and access. */
(function () {
  'use strict';

  const CFG = window.APP_CONFIG || {};
  const APP_NAME = CFG.name || 'ExamSim';
  const KEYS = {
    session: 'examsim.session.v1',
    history: 'examsim.history.v1',
    custom: 'examsim.custom.v1',
    prefs: 'examsim.prefs.v1'
  };

  // ---------------------------------------------------------------- storage
  const store = {
    get(k, d) { try { const v = localStorage.getItem(k); return v ? JSON.parse(v) : d; } catch (e) { return d; } },
    set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); return true; } catch (e) { return false; } },
    del(k) { try { localStorage.removeItem(k); } catch (e) { /* ignore */ } }
  };

  // ---------------------------------------------------------------- utils
  const $app = document.getElementById('app');
  const h = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  // ---- RICH TEXT: line breaks, `inline code`, ```code blocks``` and ![alt](image) ------
  // Every piece is escaped, so question text can never inject HTML.
  const plain = (s) => window.ExamFormat.plainText(s);
  function imgHtml(src, alt) {
    const ok = window.ExamFormat.safeImageSrc(src);
    if (!ok) return h(`![${alt}](${src})`);
    return `<span class="qimg"><img src="${h(ok)}" alt="${h(alt || 'Image')}" loading="lazy">` +
      `<button type="button" class="qimg__zoom" data-action="zoom-img" data-src="${h(ok)}" data-alt="${h(alt)}">⤢ Enlarge image</button></span>`;
  }
  function richInline(s) {
    const re = /!\[([^\]\n]*)\]\(([^)\s]*)\)|`([^`\n]+)`/g;
    let out = '', last = 0, m;
    while ((m = re.exec(s))) {
      out += h(s.slice(last, m.index)).replace(/\n/g, '<br>');
      out += m[3] !== undefined ? `<code class="icode">${h(m[3])}</code>` : imgHtml(m[2], m[1]);
      last = re.lastIndex;
    }
    return out + h(s.slice(last)).replace(/\n/g, '<br>');
  }
  // Tables:  | Column | Type |  then  |---|---|  then one line per row.
  const isRow = (l) => /^\s*\|.*\|\s*$/.test(l || '');
  const isRule = (l) => /^\s*\|(\s*:?-{3,}:?\s*\|)+\s*$/.test(l || '');
  const cells = (l) => l.trim().replace(/^\|/, '').replace(/\|$/, '').split('|').map((c) => c.trim());
  function richText(s) {
    const lines = s.split('\n');
    let out = '', buf = [];
    const flush = (beforeTable) => {
      if (beforeTable) while (buf.length && !buf[buf.length - 1].trim()) buf.pop();
      if (buf.length) out += richInline(buf.join('\n'));
      buf = [];
    };
    for (let k = 0; k < lines.length; k++) {
      if (isRow(lines[k]) && isRule(lines[k + 1])) {
        flush(true);
        const head = cells(lines[k]); const rows = [];
        k += 2;
        while (k < lines.length && isRow(lines[k])) rows.push(cells(lines[k++]));
        while (k < lines.length && !lines[k].trim()) k++;
        k--;
        out += `<span class="qtable-wrap"><table class="qtable"><thead><tr>${head.map((c) => `<th>${richInline(c)}</th>`).join('')}</tr></thead>`
          + `<tbody>${rows.map((r) => `<tr>${head.map((_, j) => `<td>${richInline(r[j] || '')}</td>`).join('')}</tr>`).join('')}</tbody></table></span>`;
      } else buf.push(lines[k]);
    }
    flush(false);
    return out;
  }
  function rich(v) {
    const s = String(v == null ? '' : v);
    const fence = /```([A-Za-z0-9_+#.-]*)[ \t]*\n?([\s\S]*?)\n?```/g;
    let out = '', last = 0, m;
    while ((m = fence.exec(s))) {
      out += richText(s.slice(last, m.index).replace(/\n+$/, ''));
      out += `<span class="codeblock">${m[1] ? `<span class="codeblock__lang">${h(m[1])}</span>` : ''}<code>${h(m[2])}</code></span>`;
      last = fence.lastIndex;
      while (s[last] === '\n') last++;
    }
    return out + richText(s.slice(last));
  }
  const pad = (n) => String(n).padStart(2, '0');
  const letter = (k) => String.fromCharCode(65 + k);
  function fmtTime(sec) {
    sec = Math.max(0, Math.floor(sec));
    return `${Math.floor(sec / 3600)}:${pad(Math.floor((sec % 3600) / 60))}:${pad(sec % 60)}`;
  }
  function fmtDuration(sec) {
    const m = Math.round(sec / 60);
    return m >= 60 ? (m % 60 ? `${Math.floor(m / 60)} h ${m % 60} min` : `${m / 60} h`) : `${m} min`;
  }
  // PRACTICE-ONLY: average seconds per question for a result
  const avgOf = (r) => (r.total ? Math.round((r.timeUsed || 0) / r.total) : 0);
  function shuffle(arr) {
    const a = arr.slice();
    for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
    return a;
  }
  const range = (a, b) => Array.from({ length: b - a + 1 }, (_, i) => a + i);
  const titleCase = (s) => String(s).replace(/[-_]/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase());
  const sameSet = (a, b) => a.length === b.length && a.every((x) => b.includes(x));
  const sameSeq = (a, b) => a.length === b.length && a.every((x, k) => x === b[k]);
  const hasResponse = (r) => Array.isArray(r) && r.some((x) => x);
  // Is a question fully answered / answered correctly? Works for every question type.
  // Question types answered row by row (one answer per row or box)
  const ROWS = ['match', 'hotspot', 'yesno', 'dragdrop'];
  function isComplete(q, r) {
    r = r || [];
    if (ROWS.includes(q.type)) return r.length === q.items.length && r.every(Boolean);
    if (q.type === 'order') return r.length === q.items.length;
    return r.length >= q.answer.length;
  }
  function isCorrect(q, r) {
    r = r || [];
    return ROWS.includes(q.type) || q.type === 'order' ? sameSeq(r, q.answer) : sameSet(r, q.answer);
  }
  function scrambled(ids) {
    let out = shuffle(ids);
    for (let n = 0; n < 10 && ids.length > 1 && sameSeq(out, ids); n++) out = shuffle(ids);
    return out;
  }

  function toast(msg) {
    const t = document.createElement('div');
    t.className = 'toast'; t.setAttribute('role', 'status'); t.textContent = msg;
    document.body.appendChild(t);
    setTimeout(() => t.classList.add('is-out'), 2600);
    setTimeout(() => t.remove(), 3000);
  }

  function closeModal() { document.querySelectorAll('.modal-backdrop').forEach((m) => m.remove()); }
  function showModal({ title, body, actions }) {
    closeModal();
    const wrap = document.createElement('div');
    wrap.className = 'modal-backdrop';
    wrap.innerHTML = `<div class="modal" role="dialog" aria-modal="true" aria-labelledby="modal-title">
      <h2 id="modal-title">${h(title)}</h2><div class="modal__body">${body}</div><div class="modal__actions"></div></div>`;
    const bar = wrap.querySelector('.modal__actions');
    (actions || [{ label: 'OK', primary: true }]).forEach((a) => {
      const b = document.createElement('button');
      b.type = 'button';
      b.className = 'btn ' + (a.primary ? 'btn--primary' : a.danger ? 'btn--danger' : 'btn--secondary');
      b.textContent = a.label;
      b.addEventListener('click', () => { closeModal(); if (a.onClick) a.onClick(); });
      bar.appendChild(b);
    });
    wrap.addEventListener('keydown', (e) => { if (e.key === 'Escape') closeModal(); });
    document.body.appendChild(wrap);
    const btns = bar.querySelectorAll('button');
    btns[btns.length - 1].focus();
  }

  // ---------------------------------------------------------------- exam bank
  // The file format and its checks live in js/exam-format.js (shared with the admin page).
  const normalizeExam = (def) => window.ExamFormat.normalize(def);

  let exams = [];
  let onlineRows = [];     // exams uploaded on the Admin page (Supabase "exams" table)
  // COURSES: null = no course rules (staff, or setup-courses.sql not run). Otherwise:
  //   { restricted: Set of exam ids that belong to a course, open: Set of exam ids of my active courses, mine: [my courses] }
  let courseInfo = null;
  const courseActive = (c) => Date.now() >= Date.parse(c.starts_at) && Date.now() < Date.parse(c.expires_at);
  // A student may see an exam if it is in no course, in one of their active courses,
  // or if they have their own active access to it (from a Shopify order).
  const mayOpen = (id) => !courseInfo || !courseInfo.restricted.has(id) || courseInfo.open.has(id) || (accessUntil[id] || 0) > Date.now();
  function loadExams() {
    exams = [];
    // paper = { simId, no, count, baseTitle } for the exams of one simulator (Exam 1, Exam 2 …)
    const add = (def, source, row, paper) => {
      try {
        const ex = applySettings(normalizeExam(def), def, row); ex.source = source; ex.published = row ? !!row.published : true;
        ex.simId = paper ? paper.simId : ex.id;
        ex.paperNo = paper ? paper.no : 1; ex.paperCount = paper ? paper.count : 1;
        ex.baseTitle = paper ? paper.baseTitle : ex.title;
        if (paper) ex.title = `${paper.baseTitle} · Exam ${paper.no}`;
        if (source !== 'custom' && !mayOpen(ex.simId)) return;   // COURSES: not in this student's courses
        exams = exams.filter((e) => e.id !== ex.id); exams.push(ex);
      } catch (err) { console.error(`Exam "${def && def.id}" skipped:`, err.message); }
    };
    // One simulator row = Exam 1 (the file) + Exam 2, 3 … ("moreExams"). All open with the simulator's access.
    const addSimulator = (r) => {
      const def = r.definition;
      if (!def || !Array.isArray(def.questions) || !def.questions.length) return;   // placeholder with no exam uploaded yet
      const more = window.ExamFormat.moreExams(def);
      const count = 1 + more.length;
      const baseTitle = String(def.title || r.title || r.id).trim();
      add(Object.assign({}, def, { id: r.id }), 'online', r, { simId: r.id, no: 1, count, baseTitle });
      more.forEach((m, i) => add(Object.assign({}, m.exam, { id: window.ExamFormat.paperId(r.id, m.key), title: `${baseTitle} · Exam ${i + 2}` }),
        'online', r, { simId: r.id, no: i + 2, count, baseTitle }));
    };
    // Built-in sample exams: only for staff (and the local file preview), so students see real exam simulators only.
    const staffView = !AUTH || AUTH.adminView || (AUTH.isStaff && AUTH.isStaff());
    if (CFG.showSampleExams !== false && staffView) (window.EXAM_BANK || []).forEach((d) => add(d, 'built-in'));
    onlineRows.forEach(addSimulator);
    store.get(KEYS.custom, []).forEach((d) => add(d, 'custom'));
  }
  const getExam = (id) => exams.find((e) => e.id === id);

  // EXAM SETTINGS: saved on the admin page (Exam Simulators tab); empty settings keep the JSON values.
  function applySettings(ex, def, row) {
    const https = (u) => (/^https:\/\/[^\s"'<>`\\]+$/i.test(String(u || '')) ? String(u) : '');
    ex.certification = String((row && row.certification) || (def && def.certification) || '').trim();
    if (row && row.category) ex.category = String(row.category);
    ex.poster = https(row && row.poster_url) || https(def && def.poster) || window.ExamFormat.safeImageSrc(def && def.poster) || '';
    if (row && row.duration_minutes) ex.durationMinutes = Number(row.duration_minutes);
    if (row && row.passing_score) ex.passingScore = Number(row.passing_score);
    if (row && row.mode === 'practice') { ex.practiceOnly = true; ex.examOnly = false; }
    if (row && row.mode === 'exam') { ex.practiceOnly = false; ex.examOnly = true; }
    ex.accessType = 'paid';
    ex.shopUrl = https(row && row.shop_url);
    return ex;
  }
  // ACCESS: until when each exam stays open for this student (exam access or a course), and ended ones.
  let accessUntil = {};     // exam id -> latest expiry (ms) of an active access
  let expiredExams = [];    // rows from my_expired_exams(): drawn as "Expired" cards with Renew
  function buildAccess(myAccess) {
    accessUntil = {};
    const note = (id, until) => { if (until > Date.now()) accessUntil[id] = Math.max(accessUntil[id] || 0, until); };
    (myAccess || []).forEach((a) => { if (Date.now() >= Date.parse(a.starts_at)) note(a.exam_id, Date.parse(a.expires_at)); });
    if (courseInfo) courseInfo.mine.filter(courseActive).forEach((c) => (c.exam_ids || []).forEach((id) => note(id, Date.parse(c.expires_at))));
  }
  const domainName = (map, key) => (map && map[key]) || titleCase(key);

  // ---------------------------------------------------------------- state
  let state = null;        // active exam session (persisted)
  let intro = null;        // pre-exam wizard
  let timerId = null;
  let viewing = null;      // { result, filter } when showing a score report

  const prefs = Object.assign({ font: 1 }, store.get(KEYS.prefs, {}));
  // fromTick = the once-a-second clock save (sent to Supabase at most once a minute)
  const save = (fromTick) => { if (state) { state.savedAt = Date.now(); store.set(KEYS.session, state); cloud.schedule(!!fromTick); } };

  // ---------------------------------------------------------------- CLOUD RESUME
  // An unfinished exam is also kept in Supabase (table exam_sessions, setup-sessions.sql),
  // so the student can sign in on another device or browser and continue.
  // Only one browser at a time works on it: the one that last pressed Start or Resume.
  const DEVICE = (() => {
    let d = store.get('examsim.device', null);
    if (!d) { d = 'd' + Math.random().toString(36).slice(2, 10) + Date.now().toString(36); store.set('examsim.device', d); }
    return d;
  })();
  const cloud = {
    on: false, timer: null, lastPush: 0, busy: false, again: false,
    snap: null,   // the latest unfinished exam waiting to be sent (kept even after leaving the exam screen)
    db() { return AUTH && AUTH.client && AUTH.user ? AUTH.client.from('exam_sessions') : null; },
    // Read this student's unfinished exam from Supabase (null if none). Turns the feature off if the table is missing.
    async fetch() {
      const t = this.db(); if (!t) return null;
      const { data, error } = await t.select('device_id, state, updated_at').eq('user_id', AUTH.user.id).maybeSingle();
      if (error) { this.on = false; console.warn('Resume on other devices is off:', error.message || error); return null; }
      this.on = true;
      return data || null;
    },
    schedule(fromTick) {
      if (!this.on || !state) return;
      this.snap = state;
      if (fromTick && Date.now() - this.lastPush < 60000) return;
      clearTimeout(this.timer);
      this.timer = setTimeout(() => this.push(), fromTick ? 0 : 2000);
    },
    // Send the latest progress. If another browser has taken the exam over, stop here.
    async push() {
      const snap = this.snap;
      if (!this.on || !snap || !this.db()) return;
      if (this.busy) { this.again = true; return; }
      this.busy = true; this.lastPush = Date.now();
      try {
        const { data, error } = await this.db().update({ exam_id: snap.examId, state: snap, updated_at: new Date().toISOString() })
          .eq('user_id', AUTH.user.id).eq('device_id', DEVICE).select('user_id');
        if (error) throw error;
        if ((!data || !data.length) && this.snap === snap) {
          const row = await this.fetch();
          if (!this.on || this.snap !== snap) return;
          if (row && row.device_id !== DEVICE) this.takenOver('moved');            // resumed in another browser
          else if (!row && snap.synced) this.takenOver('ended');                   // finished or discarded elsewhere
          else if (!row) await this.claim(snap);                                   // kept only in this browser so far
        }
      } catch (err) {
        console.warn('Could not save progress online (kept in this browser):', (err && err.message) || err);
      } finally {
        this.busy = false;
        if (this.again) { this.again = false; if (this.snap) this.push(); }
      }
    },
    // This browser starts or resumes the exam: store it and mark this browser as the one in use.
    async claim(snap) {
      snap = snap || state;
      if (!this.on || !snap || !this.db()) return;
      this.snap = snap;
      snap.synced = true;   // from now on this exam has an online copy
      const { error } = await this.db().upsert({ user_id: AUTH.user.id, exam_id: snap.examId, device_id: DEVICE, state: snap, updated_at: new Date().toISOString() }, { onConflict: 'user_id' });
      if (error) { snap.synced = false; console.warn('Could not save progress online (kept in this browser):', error.message || error); }
      if (state === snap) store.set(KEYS.session, snap);
      this.lastPush = Date.now();
    },
    // Finished or discarded: nothing left to resume anywhere.
    async clear() {
      clearTimeout(this.timer); this.snap = null;
      if (!this.on || !this.db()) return;
      const { error } = await this.db().delete().eq('user_id', AUTH.user.id);
      if (error) console.warn('Could not remove the unfinished exam online:', error.message || error);
    },
    // Another browser resumed (or finished) this exam: this one stops, so the two never overwrite each other.
    takenOver(reason) {
      clearTimeout(this.timer); this.snap = null;
      store.del(KEYS.session);
      const ended = reason === 'ended';
      if (!state) { toast(ended ? 'Your unfinished exam was finished or discarded on another device.' : 'Your unfinished exam is now continuing on another device.'); if (!intro && !viewing) renderHome(); return; }
      stopTimer(); state = null;
      showModal({ title: ended ? 'Exam finished on another device' : 'Exam continued on another device',
        body: ended ? '<p>This exam was finished or discarded in another browser or on another device.</p>'
          : '<p>You resumed this exam in another browser or on another device, so it continues there. Your answers so far are saved.</p>',
        actions: [{ label: 'OK', primary: true, onClick: () => renderHome() }] });
    }
  };
  const stopTimer = () => { if (timerId) { clearInterval(timerId); timerId = null; } };
  const startTimer = () => { stopTimer(); timerId = setInterval(tick, 1000); };

  // SUPABASE: who is signed in, and Sign out. Admin accounts also get an Admin button
  // (admin.html opens only on devices where the private admin link was opened).
  const AUTH = window.ExamAuth || null;
  function userMenu() {
    if (AUTH && AUTH.adminView) return `<span class="appbar__user"><span class="appbar__name">${h(AUTH.displayName())}</span>
      <a class="btn btn--small btn--secondary" href="admin.html">Admin</a></span>`;
    if (!AUTH || !AUTH.user) return '';
    return `<span class="appbar__user"><span class="appbar__name">${h(AUTH.displayName())}</span>
      ${AUTH.isStaff() ? '<a class="btn btn--small btn--secondary" href="admin.html">Admin</a>' : ''}
      <button class="btn btn--small btn--secondary" data-action="sign-out">Sign out</button></span>`;
  }

  function topbar(extra) {
    return `<header class="appbar"><button class="appbar__brand" data-action="home" aria-label="${h(APP_NAME)} home">
      <img class="appbar__logoimg" src="assets/team-academy-logo.png" alt="Team Academy"></button>
      <span class="appbar__tag appbar__tag--centre">Certification Exam Centre</span>${extra || ''}${userMenu()}</header>`;
  }

  // ================================================================ HOME (Certification Exam Centre)
  let showAllResults = false;
  const dayFmt = (ms) => new Date(ms).toLocaleDateString(undefined, { day: 'numeric', month: 'short', year: 'numeric' });
  const firstName = () => (AUTH && (AUTH.user || AUTH.adminView) ? String(AUTH.displayName() || '').trim().split(/\s+/)[0] : '');
  // Access pill: { cls, text }
  function accessStatus(e) {
    if (e.source === 'custom') return { cls: 'info', text: 'Preview in this browser' };
    if (e.source === 'online' && !e.published) return { cls: 'muted', text: 'Hidden from students' };
    if (AUTH && (AUTH.adminView || (AUTH.isStaff && AUTH.isStaff()))) return { cls: 'info', text: 'Staff access' };
    const until = accessUntil[e.simId || e.id];
    if (until) {
      const days = Math.ceil((until - Date.now()) / 864e5);
      return days <= 7 ? { cls: 'warn', text: `Expires in ${days} day${days === 1 ? '' : 's'}` } : { cls: 'good', text: `Active until ${dayFmt(until)} · ${days} days left` };
    }
    return { cls: 'muted', text: 'Purchase required' };
  }
  // This student's attempts at an exam (results saved on this account in this browser)
  function myAttempts(e) {
    const runs = store.get(KEYS.history, []).filter((r) => r.examId === e.id && !r.practiceOnly);
    return { count: runs.length, best: runs.reduce((m, r) => Math.max(m, r.percent), -1), last: runs[0] || null };
  }
  const fmtShort = (min) => fmtDuration(min * 60).replace(/ h/, 'h').replace(/ min/, 'm');
  // What every exam of a simulator has in common: "180 questions · 3h 50m · 2 breaks" (each), or one line per exam if they differ.
  function examFacts(e) {
    const breaks = e.practiceOnly ? 0 : (e.breaks || []).length;
    return [`${e.questions.length} questions`, e.practiceOnly ? 'no time limit' : fmtShort(e.durationMinutes),
      breaks ? `${breaks} break${breaks === 1 ? '' : 's'}` : ''].filter(Boolean).join(' · ');
  }
  // One exam of the simulator: name, the student's result so far, one button.
  function examRow(e, saved, mine, showFacts) {
    const inProgress = saved && saved.examId === e.id;
    const result = inProgress ? '<span class="sim__state sim__state--live">In progress</span>'
      : mine && mine.count ? `<span class="sim__state">Best <strong>${mine.best}%</strong> · ${mine.count} attempt${mine.count === 1 ? '' : 's'}</span>`
      : mine ? '<span class="sim__state sim__state--new">Not started</span>' : '';
    const label = inProgress ? 'Resume' : mine && mine.count ? 'Retake' : 'Start';
    return `<li class="sim__exam">
        <span class="sim__name">Exam ${e.paperNo || 1}${showFacts ? `<span class="sim__efacts">${h(examFacts(e))}</span>` : ''}</span>
        ${result}
        <span class="sim__btns">
          ${mine && mine.last && !inProgress ? `<button class="link-btn" data-action="view-result" data-id="${h(mine.last.id)}">Report</button>` : ''}
          ${inProgress ? '<button class="btn btn--primary btn--small" data-action="resume">Resume</button>'
            : `<button class="btn btn--small ${mine && mine.count ? 'btn--secondary' : 'btn--primary'}" data-action="open-exam" data-id="${h(e.id)}" aria-label="${h(label)} Exam ${e.paperNo || 1}">${label}</button>`}
        </span>
      </li>`;
  }
  // One card per simulator (one Shopify product): title, description, what each exam has, the exams (Exam 1, Exam 2 …).
  function simCard(papers, saved) {
    const e = papers[0];
    const st = accessStatus(e);
    const signedIn = !!(AUTH && AUTH.user);
    const same = papers.every((p) => examFacts(p) === examFacts(e));
    const n = papers.length;
    return `<article class="sim">
      <header class="sim__head">
        <p class="sim__cat">${h(e.category || 'Exam simulator')}</p>
        <h3 class="sim__title">${h(e.baseTitle || e.title)}</h3>
        ${e.certification ? `<p class="sim__cert">${h(e.certification)}</p>` : ''}
      </header>
      ${e.description ? `<p class="sim__desc">${h(e.description)}</p>` : ''}
      <p class="sim__facts"><strong>${n} exam${n === 1 ? '' : 's'}</strong>${same ? ` · ${h(examFacts(e))}${n > 1 ? ' each' : ''}` : ''}</p>
      <ol class="sim__exams">${papers.map((p) => examRow(p, saved, signedIn ? myAttempts(p) : null, !same)).join('')}</ol>
      <footer class="sim__foot">
        <span class="pill-status pill-status--${st.cls}">${h(st.text)}</span>
        ${e.source === 'custom' ? `<button class="link-btn" data-action="remove-custom" data-id="${h(e.id)}">Remove</button>` : ''}
      </footer>
    </article>`;
  }
  function expiredCard(x) {
    const facts = `${x.question_count || 0} questions${x.duration_minutes ? ` · ${fmtDuration(x.duration_minutes * 60)}` : ''}`;
    return `<article class="sim sim--ended">
      <header class="sim__head">
        <p class="sim__cat">Access ended</p>
        <h3 class="sim__title">${h(x.title)}</h3>
        ${x.certification ? `<p class="sim__cert">${h(x.certification)}</p>` : ''}
      </header>
      <p class="sim__facts">${h(facts)}</p>
      <footer class="sim__foot">
        <span class="pill-status pill-status--muted">Expired ${h(dayFmt(Date.parse(x.expired_at)))}</span>
        ${/^https:\/\//i.test(x.shop_url || '')
          ? `<a class="btn btn--secondary btn--small" href="${h(x.shop_url)}" target="_blank" rel="noopener">Renew access</a>`
          : '<span class="muted small">Contact Team Academy to renew.</span>'}
      </footer>
    </article>`;
  }

  // ---------------------------------------------------------------- dashboard information
  const CFG_SUPPORT = (CFG && CFG.support) || {};
  const waLink = (n) => `https://wa.me/${String(n || '').replace(/[^0-9]/g, '')}`;
  const signedInEmail = () => (AUTH && AUTH.user && AUTH.user.email) || '';
  // Store pages of the simulators this student does not have yet
  function shopLinks() {
    const owned = new Set(exams.filter((e) => e.source === 'online' && accessUntil[e.simId || e.id]).map((e) => e.simId || e.id));
    return ((CFG && CFG.shopSimulators) || []).filter((x) => x && /^https:\/\//i.test(x.url || '') && !owned.has(x.examId));
  }
  function emptyCatalog() {
    const email = signedInEmail();
    const links = shopLinks();
    return `<div class="empty-state">
      <h3>No exam simulators on this account yet</h3>
      <p>When you buy an exam simulator at teamacademy.qa, it appears here within a minute and stays active for 90 days.
        ${email ? `Buy it with the email you are signed in with: <strong>${h(email)}</strong>.` : 'Sign in with the same email you used at checkout.'}</p>
      <p class="small">Already bought one? Check that you signed in with the email from your order confirmation. If it still does not appear after a few minutes, contact us below with your order number.</p>
      ${links.length ? `<div class="empty-state__actions">${links.map((x) => `<a class="btn btn--secondary btn--small" href="${h(x.url)}" target="_blank" rel="noopener">${h(x.title)}</a>`).join('')}</div>` : ''}
    </div>`;
  }
  function helpBar() {
    const links = shopLinks();
    const wa = CFG_SUPPORT.whatsapp; const mail = CFG_SUPPORT.email;
    return `<section class="help-bar" aria-label="Help">
        <div><strong>Need help with access or a question?</strong>
          <span class="muted">Contact Team Academy${signedInEmail() ? ' and mention the email you sign in with' : ''}.</span></div>
        <div class="help-bar__actions">
          ${wa ? `<a class="btn btn--small btn--secondary" href="${h(waLink(wa))}" target="_blank" rel="noopener">WhatsApp ${h(wa)}</a>` : ''}
          ${mail ? `<a class="btn btn--small btn--secondary" href="mailto:${h(mail)}">${h(mail)}</a>` : ''}
        </div>
        ${links.length ? `<details class="help-bar__more"><summary>More exam simulators (${links.length})</summary>
          <ul>${links.map((x) => `<li><a href="${h(x.url)}" target="_blank" rel="noopener">${h(x.title)}</a></li>`).join('')}</ul></details>` : ''}
      </section>`;
  }
  function siteFooter() {
    const pol = ((CFG && CFG.policies) || []).filter((x) => /^https:\/\//i.test(x.url || ''));
    const site = CFG_SUPPORT.website && /^https:\/\//i.test(CFG_SUPPORT.website) ? CFG_SUPPORT.website : '';
    return `<footer class="sitefoot">
      <p>Team Academy Exam Simulators are practice exams written by Team Academy. All questions are original and are not taken from any official exam.
        ${CFG && CFG.trademarkNote ? h(CFG.trademarkNote) : ''}</p>
      <p class="sitefoot__links">${site ? `<a href="${h(site)}" target="_blank" rel="noopener">teamacademy.qa</a>` : ''}${pol.map((x) => `<a href="${h(x.url)}" target="_blank" rel="noopener">${h(x.label)}</a>`).join('')}</p>
    </footer>`;
  }

  function renderHome() {
    stopTimer(); state = null; intro = null; viewing = null;
    closeCalc();
    const saved = store.get(KEYS.session, null);
    const history = store.get(KEYS.history, []);
    const savedExam = saved && saved.questions ? saved : null;
    const list = simulators();
    const best = history.filter((r) => !r.practiceOnly).reduce((m, r) => Math.max(m, r.percent), -1);
    const name = firstName();

    const resume = savedExam ? `
      <section class="resume-bar" role="region" aria-label="Exam in progress">
        <p><strong>Exam in progress:</strong> ${h(savedExam.examTitle)} · ${savedExam.practiceOnly ? `${Object.keys(savedExam.checked || {}).length} of ${savedExam.questions.length} submitted`
          : `${Object.keys(savedExam.answers).length} of ${savedExam.questions.length} answered ·
        ${savedExam.timeLimit ? fmtTime(savedExam.timeLimit - savedExam.elapsed) + ' left' : fmtTime(savedExam.elapsed) + ' elapsed'}`}</p>
        <div class="resume-bar__actions"><button class="btn btn--ghost btn--small" data-action="discard">Discard</button>
        <button class="btn btn--primary" data-action="resume">Resume exam</button></div>
      </section>` : '';

    const recent = history.slice(0, showAllResults ? history.length : 5);
    const results = history.length ? `
      <div class="results-list">${recent.map((r) => `<div class="results-row">
          <span class="results-row__exam">${h(r.examTitle)}</span>
          <span class="results-row__date muted">${h(new Date(r.date).toLocaleDateString(undefined, { day: 'numeric', month: 'short', year: 'numeric' }))}</span>
          <span class="results-row__score">${r.percent}%</span>
          <span class="results-row__res">${r.practiceOnly ? '<span class="muted">Practice</span>' : `<span class="dot dot--${r.passed ? 'pass' : 'fail'}"></span>${r.passed ? 'Pass' : 'Fail'}`}</span>
          <button class="link-btn" data-action="view-result" data-id="${h(r.id)}">View report</button>
        </div>`).join('')}</div>
      <div class="results-foot">${history.length > 5 ? `<button class="link-btn" data-action="toggle-results">${showAllResults ? 'Show fewer' : `See all ${history.length}`}</button>` : ''}
        ${showAllResults ? '<button class="link-btn" data-action="clear-history">Clear history</button>' : ''}</div>`
      : '<p class="muted">Your results will appear here after your first exam.</p>';

    $app.innerHTML = `${topbar()}
      <main class="page page--centre">
        <section class="welcome">
          <div class="welcome__text">
            <h1>${name ? `Welcome back, ${h(name)}` : 'Welcome'}</h1>
            <p>${list.length ? 'Your exam simulators are ready. Each one runs like the real computer-based test.' : 'Practise for your certification exam under real exam conditions.'}</p>
            ${signedInEmail() ? `<p class="welcome__email small">Signed in as <strong>${h(signedInEmail())}</strong>. Use this email when you buy a simulator.</p>` : ''}
          </div>
          <p class="welcome__stats"><span><strong>${list.length}</strong> simulator${list.length === 1 ? '' : 's'}</span>
            <span><strong>${savedExam ? 1 : 0}</strong> in progress</span>
            <span>best score <strong>${best >= 0 ? best + '%' : '–'}</strong></span></p>
        </section>
        ${resume}
        <section class="catalog">
          <div class="catalog__head">
            <h2 class="section-title">My exam simulators</h2>
            ${list.length > 4 ? `<input type="search" id="exam-search" class="catalog__search" placeholder="Search exams" aria-label="Search exams" value="${h(catalogSearch)}">` : ''}
          </div>
          <div id="catalog"></div>
        </section>
        ${!AUTH ? `<section class="card">
          <h2 class="card__title">Preview a question bank</h2>
          <p class="muted">Try an exam file (.json) in this browser only, to check it before you publish it.</p>
          <div class="card__actions card__actions--start">
            <label class="btn btn--primary file-btn">Preview JSON<input type="file" accept=".json,application/json" id="import-file" hidden></label>
            <button class="btn btn--secondary" data-action="template">Download template</button>
          </div>
        </section>` : ''}
        <section class="recent"><h2 class="section-title">Recent results</h2>${results}</section>
        ${AUTH ? helpBar() : ''}
      </main>
      ${siteFooter()}`;

    const fi = document.getElementById('import-file');
    if (fi) fi.addEventListener('change', importFile);
    const search = document.getElementById('exam-search');
    if (search) search.addEventListener('input', () => { catalogSearch = search.value; renderCatalog(); });
    renderCatalog();
    document.title = 'Certification Exam Centre – Team Academy';
  }

  // ---------------------------------------------------------------- exam cards (with search when there are many)
  let catalogSearch = '';
  const visibleExams = () => exams.filter((e) => e.source !== 'online' || e.published || (AUTH && AUTH.isStaff()));
  // The exams grouped by simulator, Exam 1 first: [[Exam 1, Exam 2 …], …], sorted by simulator name.
  function simulators() {
    const groups = new Map();
    visibleExams().forEach((e) => { const k = e.simId || e.id; if (!groups.has(k)) groups.set(k, []); groups.get(k).push(e); });
    return [...groups.values()].map((g) => g.sort((a, b) => (a.paperNo || 1) - (b.paperNo || 1)))
      .sort((a, b) => String(a[0].baseTitle || a[0].title).localeCompare(String(b[0].baseTitle || b[0].title)));
  }
  function renderCatalog() {
    const box = document.getElementById('catalog');
    if (!box) return;
    const saved = store.get(KEYS.session, null);
    const q = catalogSearch.trim().toLowerCase();
    const list = simulators()
      .filter((g) => !q || `${g[0].baseTitle} ${g[0].certification} ${g[0].category} ${g[0].level}`.toLowerCase().includes(q));
    const ended = q ? [] : expiredExams.filter((x) => !exams.some((e) => e.simId === x.id || e.id === x.id));
    if (!list.length && !ended.length) {
      box.innerHTML = q ? '<p class="muted">No exams match your search.</p>'
        : emptyCatalog();
      return;
    }
    box.innerHTML = `<div class="sim-grid">${list.map((g) => simCard(g, saved)).join('')}${ended.map(expiredCard).join('')}</div>`;
  }

  function importFile(e) {
    const file = e.target.files && e.target.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      try {
        const def = JSON.parse(reader.result);
        const ex = normalizeExam(def);
        const custom = store.get(KEYS.custom, []).filter((d) => String(d.id) !== ex.id);
        custom.push(def);
        if (!store.set(KEYS.custom, custom)) throw new Error('Browser storage is full or unavailable.');
        loadExams(); renderHome();
        toast(`Loaded "${ex.title}" (${ex.questions.length} questions) for preview in this browser only.`);
      } catch (err) {
        showModal({ title: 'Could not import exam', body: `<p>${h(err.message)}</p>` });
      }
    };
    reader.readAsText(file);
  }

  function downloadTemplate() {
    const tpl = window.ExamFormat.template();
    const blob = new Blob([JSON.stringify(tpl, null, 2)], { type: 'application/json' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob); a.download = 'examsim-template.json';
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  }

  // ================================================================ INTRO WIZARD
  function openExam(id) {
    const ex = getExam(id);
    if (!ex) return toast('Exam not found.');
    if (store.get(KEYS.session, null)) {
      return showModal({
        title: 'Replace exam in progress?',
        body: '<p>You have an unfinished exam. Starting a new one will discard it.</p>',
        actions: [{ label: 'Cancel' }, { label: 'Discard and continue', danger: true, onClick: () => { store.del(KEYS.session); cloud.clear(); openExam(id); } }]
      });
    }
    const signedInName = AUTH && AUTH.user ? AUTH.displayName() : '';  // SUPABASE
    // Every question in the file, and the mode set on the admin page (students do not choose).
    intro = { examId: id, step: 0, mode: ex.practiceOnly ? 'practice' : 'exam', count: 'all', candidate: signedInName || store.get(KEYS.prefs, {}).candidate || '', agreed: false, signedIn: !!signedInName };
    renderIntro();
  }

  function readIntroFields() {
    const name = document.getElementById('cand-name');
    if (name) intro.candidate = name.value.trim();
    const mode = document.querySelector('input[name="mode"]:checked');
    if (mode) intro.mode = mode.value;
    const count = document.getElementById('q-count');
    if (count) intro.count = count.value;
    const agree = document.getElementById('agree');
    if (agree) intro.agreed = agree.checked;
  }

  function renderIntro() {
    const ex = getExam(intro.examId);
    const steps = ['Welcome', 'Agreement', 'Tutorial'];
    const stepper = `<ol class="stepper">${steps.map((s, i) => `<li class="${i === intro.step ? 'is-current' : i < intro.step ? 'is-done' : ''}"><span>${i + 1}</span>${s}</li>`).join('')}</ol>`;
    const counts = [10, 25, 50, 100, 150].filter((n) => n < ex.questions.length);
    const po = !!ex.practiceOnly;
    let body = '';
    if (intro.step === 0) {
      const breaks = ex.breaks.length
        ? (ex.breaks.every((b) => b.minutes === ex.breaks[0].minutes) ? `${ex.breaks.length} × ${ex.breaks[0].minutes} min` : `${ex.breaks.length}`)
        : 'None';
      const total = ex.questions.length;
      body = `<p class="eyebrow">${po ? 'Practice examination' : 'Exam simulation'}</p>
        <h1 class="intro__title">${h(ex.title)}</h1>
        ${ex.certification ? `<p class="intro__cert">${h(ex.certification)}</p>` : ''}
        <div class="tiles">
          <div class="tile"><span class="tile__v">${total}</span><span class="tile__l">Questions</span></div>
          <div class="tile"><span class="tile__v">${po ? 'No limit' : h(fmtDuration(ex.durationMinutes * 60))}</span><span class="tile__l">Duration</span></div>
          <div class="tile"><span class="tile__v">${po ? 'None' : ex.passingScore + '%'}</span><span class="tile__l">Passing score</span></div>
          <div class="tile"><span class="tile__v">${po ? 'None' : h(breaks)}</span><span class="tile__l">Scheduled breaks</span></div>
        </div>
        ${intro.signedIn ? `<p class="candidate">Candidate: <strong>${h(intro.candidate)}</strong></p>`
          : `<div class="form-grid"><label class="field"><span>Candidate name (optional)</span><input id="cand-name" type="text" maxlength="60" value="${h(intro.candidate)}" autocomplete="name"></label></div>`}`;
    } else if (intro.step === 1) {
      body = `<h1>Candidate agreement</h1>
        <p>Before you begin, please read and accept the following:</p>
        <ul class="agreement">${(CFG.agreement || []).map((t) => `<li>${h(t)}</li>`).join('')}</ul>
        <label class="check"><input type="checkbox" id="agree" ${intro.agreed ? 'checked' : ''}> I have read and accept this agreement.</label>`;
    } else {
      // Tutorial: only what a candidate needs — how the exam works, the question types in it, and the blueprint.
      const exam = !po && (ex.examOnly || intro.mode === 'exam');
      const total = ex.questions.length;
      const n = intro.count === 'all' ? total : Math.min(total, Number(intro.count));
      const timeText = fmtDuration(Math.max(60, Math.round(ex.durationMinutes * 60 * (n / total))));
      const brk = exam ? ex.breaks.filter((b) => b.afterQuestion < n) : [];
      const nSections = brk.length + 1;
      const brkMin = brk.length && brk.every((b) => b.minutes === brk[0].minutes) ? `${brk[0].minutes}-minute ` : '';
      const brkAt = brk.map((b) => b.afterQuestion);
      const brkText = brk.length === 1
        ? `After question ${brkAt[0]} you can take an optional ${brkMin}break`
        : `You can take an optional ${brkMin}break after questions ${brkAt.slice(0, -1).join(', ')} and ${brkAt[brkAt.length - 1]}`;
      const tips = po ? [
        '<strong>No time limit.</strong> Your total time is recorded.',
        '<strong>Select your answer, then Submit answer</strong> to see the correct answer and the explanation.',
        '<strong>Use Previous and Next</strong> to move between questions.',
        '<strong>Select End exam</strong> when you finish. Questions you did not submit count as unanswered.'
      ] : exam ? [
        `<strong>Time: ${h(timeText)}.</strong> The clock starts when you select Begin exam. When it reaches zero, your exam is submitted automatically.`,
        nSections > 1 ? `<strong>${nSections} sections.</strong> ${brkText}; the clock pauses during a break. After you end a section, you cannot go back to it.` : '',
        '<strong>Moving around:</strong> use Next and Previous. Select <strong>Flag for review</strong> to mark a question you want to check again.',
        nSections > 1
          ? '<strong>End of a section:</strong> after its last question the Review screen opens. Check any question, then select <strong>End section</strong> at the bottom right to continue.'
          : '<strong>Finishing:</strong> after the last question the Review screen opens. Check any question, then select <strong>Submit exam</strong> at the bottom right.',
        '<strong>Scoring:</strong> answers are saved as you go. Unanswered questions score zero.'
      ].filter(Boolean) : [
        '<strong>No time limit</strong> in practice mode.',
        '<strong>Select your answer, then Check answer</strong> to see whether it is right and read the explanation.',
        '<strong>Use Previous and Next</strong> to move, and Flag for review to mark questions to see again.',
        '<strong>Select End exam</strong> when you finish to see your score.'
      ];
      const TYPE_INFO = {
        single: ['Multiple choice', 'Select the one best answer.'],
        multiple: ['Multiple response', 'Select the number of answers the question asks for, for example “Choose two”.'],
        truefalse: ['True or false', 'Decide whether the statement is true or false.'],
        match: ['Matching', 'Choose the matching option for each row from its drop-down.'],
        hotspot: ['Drop-down (hotspot)', 'Choose a value from each drop-down list.'],
        yesno: ['Yes / No', 'Answer Yes or No for each statement.'],
        dragdrop: ['Drag and drop', 'Drag each item into the right box. You can also click an item, then click a box.'],
        order: ['Ordering', 'Put the steps in the correct order.']
      };
      const seenTypes = [];
      ex.questions.forEach((q) => { const t = q.subtype === 'truefalse' ? 'truefalse' : q.type; if (TYPE_INFO[t] && !seenTypes.includes(t)) seenTypes.push(t); });
      const typeRows = seenTypes.map((t) => `<tr><td><strong>${h(TYPE_INFO[t][0])}</strong></td><td>${h(TYPE_INFO[t][1])}</td></tr>`).join('')
        + ((ex.caseStudies || []).length ? '<tr><td><strong>Case study</strong></td><td>A scenario shown beside a group of questions. Read it before you answer them.</td></tr>' : '');
      const dCount = {};
      ex.questions.forEach((q) => { if (q.domain) dCount[q.domain] = (dCount[q.domain] || 0) + 1; });
      const dKeys = Object.keys(dCount);
      const blueprint = dKeys.length > 1 ? `<h2 class="intro__sub">Exam blueprint</h2>
        <div class="table-wrap"><table class="table table--tutorial"><thead><tr><th>Domain</th><th class="num">Share</th><th class="num">Questions</th></tr></thead><tbody>
        ${dKeys.map((k) => `<tr><td>${h((ex.domains && ex.domains[k]) || k)}</td><td class="num">${Math.round((dCount[k] / total) * 100)}%</td><td class="num">${dCount[k]}</td></tr>`).join('')}
        </tbody></table></div>` : '';
      body = `<h1>Tutorial</h1>
        <h2 class="intro__sub">How the exam works</h2>
        <ol class="tips">${tips.map((t) => `<li>${t}</li>`).join('')}</ol>
        ${typeRows ? `<h2 class="intro__sub">Question types in this exam</h2>
        <div class="table-wrap"><table class="table table--tutorial"><tbody>${typeRows}</tbody></table></div>` : ''}
        ${blueprint}
        ${ex.instructions.length ? `<h2 class="intro__sub">Good to know</h2><ul class="tips tips--plain">${ex.instructions.map((t) => `<li>${h(t)}</li>`).join('')}</ul>` : ''}`;
    }
    const isLast = intro.step === steps.length - 1;
    $app.innerHTML = `${topbar()}
      <main class="page page--narrow">
        ${stepper}
        <section class="card intro">${body}
          <div class="card__actions">
            <button class="btn btn--secondary" data-action="${intro.step === 0 ? 'home' : 'intro-back'}">${intro.step === 0 ? 'Cancel' : 'Back'}</button>
            <button class="btn btn--primary" data-action="${isLast ? 'intro-begin' : 'intro-next'}">${isLast ? 'Begin exam' : 'Next'}</button>
          </div>
        </section>
      </main>`;
    const first = $app.querySelector('.intro input, .intro .btn--primary');
    if (first) first.focus();
  }

  // ================================================================ SESSION
  function buildSession(ex) {
    const cases = ex.caseStudies || [];
    // Shuffled exams keep each case study's questions together, after the other questions.
    let qs = ex.shuffleQuestions
      ? shuffle(ex.questions.filter((q) => !q.caseStudy)).concat(cases.flatMap((c) => ex.questions.filter((q) => q.caseStudy === c.id)))
      : ex.questions.slice();
    const n = intro.count === 'all' ? qs.length : Math.min(qs.length, Number(intro.count));
    qs = qs.slice(0, n).map((q) => {
      const base = { id: q.id, domain: q.domain, text: q.text, type: q.type, subtype: q.subtype || '', answer: q.answer, explanation: q.explanation, caseStudy: q.caseStudy || '' };
      if (q.type === 'hotspot' || q.type === 'yesno') return Object.assign(base, { items: q.items, options: [] });
      if (q.type === 'dragdrop') {
        return Object.assign(base, { items: q.items, tiles: q.tiles, reuse: !!q.reuse, sequence: !!q.sequence, tilesTitle: q.tilesTitle, slotsTitle: q.slotsTitle, options: [] });
      }
      if (q.type === 'match') {
        return Object.assign(base, { items: q.items, targets: ex.shuffleOptions && !q.fixedOrder ? shuffle(q.targets) : q.targets, options: [] });
      }
      if (q.type === 'order') return Object.assign(base, { items: q.items, startOrder: scrambled(q.items.map((x) => x.id)), options: [] });
      return Object.assign(base, { options: ex.shuffleOptions && !q.fixedOrder ? shuffle(q.options) : q.options });
    });
    const isExam = !ex.practiceOnly && (ex.examOnly || intro.mode === 'exam');
    const ratio = n / ex.questions.length;
    // Breaks are scaled proportionally when a shorter exam is chosen.
    const breakPoints = isExam
      ? ex.breaks.map((b) => ({ at: Math.round(b.afterQuestion * ratio), minutes: b.minutes }))
        .filter((b) => b.at >= 1 && b.at < n)
        .filter((b, i, arr) => arr.findIndex((x) => x.at === b.at) === i)
        .sort((a, b) => a.at - b.at)
      : [];
    const sections = []; let start = 0;
    breakPoints.forEach((b) => { sections.push({ start, end: b.at - 1 }); start = b.at; });
    sections.push({ start, end: n - 1 });

    return {
      examId: ex.id, examTitle: ex.title, mode: isExam ? 'exam' : 'practice', practiceOnly: !!ex.practiceOnly, candidate: intro.candidate,
      passingScore: ex.passingScore, domains: ex.domains,
      questions: qs, answers: {}, flagged: [], struck: {}, checked: {}, seen: [],
      caseStudies: cases.filter((c) => qs.some((q) => q.caseStudy === c.id)),
      current: 0, view: 'question', reviewList: null, reviewLabel: '',
      timeLimit: isExam ? Math.max(60, Math.round(ex.durationMinutes * 60 * ratio)) : 0,
      elapsed: 0, warned: false,
      sections, sectionIndex: 0, breaks: breakPoints.map((b) => ({ minutes: b.minutes })), breakRemaining: 0,
      startedAt: new Date().toISOString()
    };
  }

  function beginExam() {
    readIntroFields();
    const ex = getExam(intro.examId);
    const p = store.get(KEYS.prefs, {}); p.candidate = intro.candidate; store.set(KEYS.prefs, Object.assign(prefs, p));
    state = buildSession(ex);
    intro = null;
    save(); cloud.claim(); startTimer(); renderSession();
  }

  async function resumeSession() {
    let local = store.get(KEYS.session, null);
    if (cloud.on) {
      const row = await cloud.fetch();
      if (cloud.on && !row && local && local.synced) {
        store.del(KEYS.session); toast('This exam was finished or discarded on another device.'); return renderHome();
      }
      if (row && row.state && (!local || (row.state.savedAt || 0) > (local.savedAt || 0))) { local = row.state; store.set(KEYS.session, local); }
    }
    state = local;
    if (!state) return renderHome();
    await cloud.claim();
    startTimer(); renderSession();
  }

  function renderSession() {
    if (!state) return renderHome();
    document.title = `${state.examTitle} – ${APP_NAME}`;
    if (state.view === 'break') return renderBreak();
    if (state.view === 'review') return renderReview();
    return renderQuestion();
  }

  const curSection = () => state.sections[state.sectionIndex];
  const isLastSection = () => state.sectionIndex >= state.sections.length - 1;
  const STATUS_LABEL = { complete: 'Answered', incomplete: 'Unanswered', unseen: 'Unseen' };
  function statusOf(i) {
    const r = state.answers[i];
    if (state.practiceOnly) return state.checked[i] ? 'complete' : hasResponse(r) || state.seen.includes(i) ? 'incomplete' : 'unseen';
    if (isComplete(state.questions[i], r)) return 'complete';
    if (hasResponse(r) || state.seen.includes(i)) return 'incomplete';
    return 'unseen';
  }
  function timerText() {
    return state.timeLimit
      ? `Time remaining <strong>${fmtTime(state.timeLimit - state.elapsed)}</strong>`
      : `Time elapsed <strong>${fmtTime(state.elapsed)}</strong>`;
  }
  const isLow = () => state.timeLimit && state.timeLimit - state.elapsed <= 300;

  function examHeader(showQ) {
    const s = state;
    return `<header class="exam-top">
      <div class="exam-top__title"><span>${h(s.examTitle)}</span>${s.candidate ? `<span class="exam-top__cand">${h(s.candidate)}</span>` : ''}</div>
      <div class="exam-top__meta">
        ${s.sections.length > 1 ? `<span>Section ${s.sectionIndex + 1} of ${s.sections.length}</span>` : ''}
        ${showQ ? `<span>Question ${s.current + 1} of ${s.questions.length}</span>` : ''}
        ${s.practiceOnly ? '' : `<span class="timer ${isLow() ? 'is-low' : ''}" id="timer">${timerText()}</span>`}
      </div></header>`;
  }

  // ---------------------------------------------------------------- question view
  // Multiple choice / multiple response / true-false
  function choiceBody(q, sel, struck, checked) {
    const multi = q.type === 'multiple';
    const opts = q.options.map((o, k) => {
      const on = sel.includes(o.id), x = struck.includes(o.id);
      let cls = 'option' + (multi ? ' option--multi' : '') + (on ? ' is-selected' : '') + (x ? ' is-struck' : '');
      if (checked) cls += q.answer.includes(o.id) ? ' is-correct' : on ? ' is-wrong' : '';
      return `<div class="${cls}" role="${multi ? 'checkbox' : 'radio'}" aria-checked="${on}" tabindex="0" data-action="select" data-opt="${h(o.id)}">
        <span class="option__control" aria-hidden="true"></span>
        <span class="option__letter">${letter(k)}.</span>
        <span class="option__text">${rich(o.text)}</span>
        ${checked ? '' : `<button type="button" class="option__strike" data-action="strike" data-opt="${h(o.id)}" aria-label="${x ? 'Remove strikethrough from' : 'Strike out'} option ${letter(k)}">${x ? 'Undo' : 'Strike'}</button>`}
      </div>`;
    }).join('');
    return `<p class="question__instr">${multi ? `Select ${q.answer.length}.` : 'Select one.'}</p>
      <div class="options" role="${multi ? 'group' : 'radiogroup'}" aria-label="Answer options">${opts}</div>`;
  }

  // Match: each item gets an answer from a drop-down (also used for Yes/No statements)
  function matchBody(q, resp, checked) {
    const tText = (id) => (q.targets.find((t) => t.id === id) || {}).text || '';
    const rows = q.items.map((it, k) => {
      const val = resp[k] || '';
      const ok = checked && val === q.answer[k];
      const mark = checked ? `<span class="mark ${ok ? 'mark--ok' : 'mark--bad'}">${ok ? '✓' : '✗'}</span>` : '';
      return `<div class="match-row ${checked ? (ok ? 'is-correct' : 'is-wrong') : ''}">
        <div class="match-row__item">${rich(it.text)}</div>
        <div class="match-row__pick">
          <select data-match-row="${k}" aria-label="Answer for: ${h(plain(it.text))}" ${checked ? 'disabled' : ''}>
            <option value="">Select…</option>
            ${q.targets.map((t) => `<option value="${h(t.id)}" ${t.id === val ? 'selected' : ''}>${h(plain(t.text))}</option>`).join('')}
          </select>${mark}
          ${checked && !ok ? `<div class="match-row__right">Correct: ${rich(tText(q.answer[k]))}</div>` : ''}
        </div>
      </div>`;
    }).join('');
    return `<p class="question__instr">Choose an answer for each row. Each answer may be used once, more than once, or not at all.</p>
      <div class="match">${rows}</div>`;
  }

  // Order: move steps up and down until they are in the right sequence
  function orderBody(q, resp, checked) {
    const order = resp.length ? resp : q.startOrder;
    const text = (id) => (q.items.find((x) => x.id === id) || {}).text || '';
    const rows = order.map((id, k) => {
      const ok = checked && id === q.answer[k];
      return `<li class="order-row ${checked ? (ok ? 'is-correct' : 'is-wrong') : ''}">
        <span class="order-row__num">${k + 1}</span>
        <span class="order-row__text">${rich(text(id))}</span>
        ${checked ? `<span class="mark ${ok ? 'mark--ok' : 'mark--bad'}">${ok ? '✓' : '✗'}</span>` : `<span class="order-row__btns">
          <button type="button" class="order-btn" data-action="order-up" data-step="${h(id)}" ${k === 0 ? 'disabled' : ''} aria-label="Move up: ${h(plain(text(id)))}">▲</button>
          <button type="button" class="order-btn" data-action="order-down" data-step="${h(id)}" ${k === order.length - 1 ? 'disabled' : ''} aria-label="Move down: ${h(plain(text(id)))}">▼</button></span>`}
      </li>`;
    }).join('');
    const confirm = !checked && !resp.length
      ? '<p class="order-hint">Use ▲ and ▼ to move the steps. If this order is already your answer, <button type="button" class="link-btn" data-action="order-confirm">use this order</button>.</p>' : '';
    return `<p class="question__instr">Put the steps in the correct order, first step at the top.</p>
      <ol class="order">${rows}</ol>${confirm}`;
  }

  const markHtml = (ok) => `<span class="mark ${ok ? 'mark--ok' : 'mark--bad'}">${ok ? '✓' : '✗'}</span>`;

  // Hotspot: an answer area with its own drop-down in each box
  function hotspotBody(q, resp, checked) {
    const rows = q.items.map((it, k) => {
      const val = resp[k] || '';
      const ok = checked && val === q.answer[k];
      const optText = (id) => (it.options.find((o) => o.id === id) || {}).text || '';
      return `<div class="match-row ${checked ? (ok ? 'is-correct' : 'is-wrong') : ''}">
        <div class="match-row__item">${rich(it.text)}</div>
        <div class="match-row__pick">
          <select data-match-row="${k}" aria-label="Answer for: ${h(plain(it.text) || `box ${k + 1}`)}" ${checked ? 'disabled' : ''}>
            <option value="">Select…</option>
            ${it.options.map((o) => `<option value="${h(o.id)}" ${o.id === val ? 'selected' : ''}>${h(plain(o.text))}</option>`).join('')}
          </select>${checked ? markHtml(ok) : ''}
          ${checked && !ok ? `<div class="match-row__right">Correct: ${rich(optText(q.answer[k]))}</div>` : ''}
        </div>
      </div>`;
    }).join('');
    return `<p class="question__instr">Select the correct option in each drop-down.</p>
      <div class="match answer-area"><p class="answer-area__title">Answer area</p>${rows}</div>`;
  }

  // Yes / No: one row per statement
  function yesnoBody(q, resp, checked) {
    const i = state.current;
    const rows = q.items.map((it, k) => {
      const val = resp[k] || '';
      const ok = checked && val === q.answer[k];
      const cell = (v) => `<td class="yn__cell"><input type="radio" name="yn-${i}-${k}" value="${v}" data-yesno-row="${k}" ${val === v ? 'checked' : ''} ${checked ? 'disabled' : ''}
        aria-label="${v === 'yes' ? 'Yes' : 'No'}: ${h(plain(it.text))}"></td>`;
      return `<tr class="${checked ? (ok ? 'is-correct' : 'is-wrong') : ''}">
        <td class="yn__text">${rich(it.text)}${checked && !ok ? `<div class="match-row__right">Correct: ${q.answer[k] === 'yes' ? 'Yes' : 'No'}</div>` : ''}</td>
        ${cell('yes')}${cell('no')}${checked ? `<td class="yn__cell">${markHtml(ok)}</td>` : ''}</tr>`;
    }).join('');
    return `<p class="question__instr">Select Yes or No for each statement.</p>
      <div class="table-wrap answer-area"><table class="yn"><thead><tr><th>Statements</th><th class="yn__head">Yes</th><th class="yn__head">No</th>${checked ? '<th></th>' : ''}</tr></thead>
      <tbody>${rows}</tbody></table></div>`;
  }

  // Drag and drop: items on the left, answer boxes on the right (or numbered steps for a sequence)
  let ddPicked = null, ddQuestion = -1;   // an item clicked/tapped, waiting to be placed in a box
  function dragdropBody(q, resp, checked) {
    const tileText = (id) => (q.tiles.find((t) => t.id === id) || {}).text || '';
    const used = new Set(resp.filter(Boolean));
    const tiles = q.tiles.map((t) => {
      const gone = !q.reuse && used.has(t.id);
      return `<button type="button" class="dd-tile ${ddPicked === t.id ? 'is-picked' : ''} ${gone ? 'is-used' : ''}" data-action="dd-pick" data-tile="${h(t.id)}"
        ${checked || gone ? 'disabled' : 'draggable="true"'} aria-pressed="${ddPicked === t.id}">${rich(t.text)}</button>`;
    }).join('');
    const rows = q.items.map((it, k) => {
      const val = resp[k] || '';
      const ok = checked && val === q.answer[k];
      const inner = val
        ? `<span class="dd-slot__text">${rich(tileText(val))}</span>${checked ? '' : `<button type="button" class="dd-slot__clear" data-action="dd-clear" data-slot="${k}" aria-label="Remove from ${h(plain(it.text))}">×</button>`}`
        : `<span class="dd-slot__empty">${ddPicked ? 'Place here' : 'Drop here'}</span>`;
      return `<div class="dd-row ${q.sequence ? 'dd-row--seq' : ''} ${checked ? (ok ? 'is-correct' : 'is-wrong') : ''}">
        <div class="dd-row__label">${q.sequence ? `<span class="dd-row__num">${h(it.text)}</span>` : rich(it.text)}</div>
        <div class="dd-slot ${val ? 'is-filled' : ''}" data-slot="${k}" ${checked ? '' : 'data-action="dd-place" tabindex="0" role="button"'}
          aria-label="${h(plain(it.text))}: ${val ? h(plain(tileText(val))) : 'empty'}">${inner}</div>
        ${checked ? markHtml(ok) : ''}
        ${checked && !ok ? `<div class="match-row__right dd-row__right">Correct: ${rich(tileText(q.answer[k]))}</div>` : ''}
      </div>`;
    }).join('');
    const how = q.sequence ? 'Move the correct actions to the answer area in the right order. Not every action is used.'
      : q.reuse ? 'Drag an item into each box. Each item may be used once, more than once, or not at all.'
        : 'Drag an item into each box. Each item can be used only once.';
    return `<p class="question__instr">${how}</p>
      ${checked ? '' : '<p class="dd-hint">You can also click an item, then click a box. Click × to empty a box.</p>'}
      <div class="dnd">
        <div class="dnd__pool answer-area"><p class="answer-area__title">${h(q.tilesTitle || 'Items')}</p><div class="dd-tiles">${tiles}</div></div>
        <div class="dnd__area answer-area"><p class="answer-area__title">${h(q.slotsTitle || 'Answer area')}</p>${rows}</div>
      </div>`;
  }

  // Case study: the shared scenario, shown beside its questions, with a tab for each part
  const caseTab = {};
  function casePanel(cs) {
    const k = Math.min(caseTab[cs.id] || 0, cs.sections.length - 1);
    return `<aside class="case" aria-label="Case study">
      <p class="case__label">Case study</p>
      <h2 class="case__title">${h(cs.title)}</h2>
      ${cs.sections.length > 1 ? `<div class="case__tabs" role="tablist">${cs.sections.map((sec, j) =>
        `<button type="button" role="tab" class="case__tab ${j === k ? 'is-on' : ''}" aria-selected="${j === k}" data-action="case-tab" data-case="${h(cs.id)}" data-tab="${j}">${h(sec.title)}</button>`).join('')}</div>` : ''}
      <div class="case__body">${rich(cs.sections[k].text)}</div>
    </aside>`;
  }

  function practiceFeedback(q, resp) {
    const ok = isCorrect(q, resp);
    const po = state.practiceOnly;
    const isChoice = !ROWS.includes(q.type) && q.type !== 'order';
    const yours = po && !ok && isChoice
      ? ` <span>· Your answer: ${h(q.options.map((o, k) => (resp.includes(o.id) ? letter(k) : null)).filter(Boolean).join(', ') || 'none')}</span>` : '';
    let right = '';
    if (ROWS.includes(q.type)) right = 'see the corrections above';
    else if (q.type === 'order') right = q.answer.map((id) => (q.items.find((x) => x.id === id) || {}).text).join(' → ');
    else right = q.options.map((o, k) => (q.answer.includes(o.id) ? letter(k) : null)).filter(Boolean).join(', ');
    return `<div class="feedback ${ok ? 'is-ok' : 'is-bad'}" role="status">
      <p class="feedback__head">${ok ? 'Correct' : 'Incorrect'}${yours}${ok ? '' : ` <span>· Correct answer: ${h(right)}</span>`}</p>
      ${q.explanation ? `<div class="feedback__exp">${po ? '<strong>Justification.</strong> ' : ''}${rich(q.explanation)}</div>` : ''}</div>`;
  }

  function renderQuestion() {
    const s = state, i = s.current, q = s.questions[i];
    if (!s.seen.includes(i)) s.seen.push(i);
    if (ddQuestion !== i) { ddPicked = null; ddQuestion = i; }
    const resp = s.answers[i] || [], struck = s.struck[i] || [], flagged = s.flagged.includes(i);
    const cs = q.caseStudy ? (s.caseStudies || []).find((c) => c.id === q.caseStudy) : null;
    const checked = s.mode === 'practice' && s.checked[i];
    const sec = curSection();
    const pos = s.reviewList ? s.reviewList.indexOf(i) : -1;
    const atFirst = s.reviewList ? pos <= 0 : i <= sec.start;
    const atLast = s.reviewList ? pos === s.reviewList.length - 1 || pos < 0 : i >= sec.end;

    const body = q.type === 'match' ? matchBody(q, resp, checked)
      : q.type === 'order' ? orderBody(q, resp, checked)
        : q.type === 'hotspot' ? hotspotBody(q, resp, checked)
          : q.type === 'yesno' ? yesnoBody(q, resp, checked)
            : q.type === 'dragdrop' ? dragdropBody(q, resp, checked)
              : choiceBody(q, resp, struck, checked);

    let feedback = '';
    if (s.mode === 'practice') {
      const canCheck = q.type === 'order' ? true : ROWS.includes(q.type) ? isComplete(q, resp) : resp.length > 0;
      feedback = checked ? practiceFeedback(q, resp)
        : `<div class="practice-bar"><button class="btn btn--primary" data-action="check" ${canCheck ? '' : 'disabled'}>${s.practiceOnly ? 'Submit answer' : 'Check answer'}</button></div>`;
    }

    $app.innerHTML = `<div class="exam-shell" style="--q-scale:${prefs.font}">
      ${examHeader(true)}
      <div class="exam-toolbar">
        ${s.practiceOnly ? '' : `<button class="tool ${flagged ? 'is-on' : ''}" data-action="flag" aria-pressed="${flagged}"><span aria-hidden="true">⚑</span> ${flagged ? 'Flagged for review' : 'Flag for review'}</button>`}
        <button class="tool" data-action="calc"><span aria-hidden="true">▦</span> Calculator</button>
        <span class="tool-group" role="group" aria-label="Text size">
          <button class="tool" data-action="font-dec" aria-label="Smaller text">A−</button>
          <button class="tool" data-action="font-inc" aria-label="Larger text">A+</button>
        </span>
        ${s.reviewList ? `<span class="review-mode">Reviewing ${h(s.reviewLabel)}: ${pos >= 0 ? pos + 1 : '–'} of ${s.reviewList.length}</span>` : ''}
      </div>
      <main class="question-pane ${cs ? 'question-pane--case' : ''}" id="question-pane">
        ${cs ? `<div class="case-split">${casePanel(cs)}` : ''}
        <div class="question">
          <p class="question__num">Question ${i + 1}${flagged ? ' <span class="flag-badge">⚑ Flagged</span>' : ''}</p>
          <div class="question__text">${rich(q.text)}</div>
          ${body}
          ${feedback}
        </div>
        ${cs ? '</div>' : ''}
      </main>
      <footer class="exam-bottom">
        ${s.mode === 'exam'
          ? '<button class="btn btn--bar btn--bar-end" data-action="submit-exam">Submit exam</button>'
          : `<button class="btn btn--bar btn--bar-end" data-action="end-section">${isLastSection() ? 'End exam' : 'End section'}</button>`}
        <div class="exam-bottom__nav">
          <button class="btn btn--bar" data-action="prev" ${atFirst ? 'disabled' : ''}>◀ Previous</button>
          <button class="btn btn--bar" data-action="review">Review screen</button>
          <button class="btn btn--bar btn--bar-primary" data-action="next">${atLast ? 'Review ▶' : s.practiceOnly ? 'Next question ▶' : 'Next ▶'}</button>
        </div>
      </footer>
    </div>`;
    save();
  }

  function setMatch(row, value) {
    const s = state, i = s.current, q = s.questions[i];
    if ((q.type !== 'match' && q.type !== 'hotspot') || (s.mode === 'practice' && s.checked[i])) return;
    const r = (s.answers[i] || q.items.map(() => '')).slice();
    r[row] = value;
    if (hasResponse(r)) s.answers[i] = r; else delete s.answers[i];
    renderQuestion();
    const el = $app.querySelector(`select[data-match-row="${row}"]`);
    if (el) el.focus();
  }

  function setYesNo(row, value) {
    const s = state, i = s.current, q = s.questions[i];
    if (q.type !== 'yesno' || (s.mode === 'practice' && s.checked[i])) return;
    const r = (s.answers[i] || q.items.map(() => '')).slice();
    r[row] = value === 'yes' ? 'yes' : 'no';
    s.answers[i] = r;
    renderQuestion();
    const el = $app.querySelector(`input[data-yesno-row="${row}"][value="${r[row]}"]`);
    if (el) el.focus();
  }

  // Put an item into a box (tileId '' empties it). Without "reuse", an item moves out of its old box.
  function setSlot(slot, tileId) {
    const s = state, i = s.current, q = s.questions[i];
    if (q.type !== 'dragdrop' || (s.mode === 'practice' && s.checked[i])) return;
    if (tileId && !q.tiles.some((t) => t.id === tileId)) return;
    const r = (s.answers[i] || q.items.map(() => '')).slice();
    if (tileId && !q.reuse) r.forEach((v, k) => { if (v === tileId) r[k] = ''; });
    r[slot] = tileId;
    if (hasResponse(r)) s.answers[i] = r; else delete s.answers[i];
    ddPicked = null;
    renderQuestion();
    const el = $app.querySelector(`.dd-slot[data-slot="${slot}"]`);
    if (el) el.focus();
  }

  function moveStep(stepId, dir) {
    const s = state, i = s.current, q = s.questions[i];
    if (q.type !== 'order' || (s.mode === 'practice' && s.checked[i])) return;
    const order = (s.answers[i] && s.answers[i].length ? s.answers[i] : q.startOrder).slice();
    const k = order.indexOf(stepId), j = k + dir;
    if (k < 0 || j < 0 || j >= order.length) return;
    [order[k], order[j]] = [order[j], order[k]];
    s.answers[i] = order;
    renderQuestion();
    const btn = $app.querySelector(`[data-action="${dir < 0 ? 'order-up' : 'order-down'}"][data-step="${CSS.escape(stepId)}"]`)
      || $app.querySelector(`[data-step="${CSS.escape(stepId)}"]:not([disabled])`);
    if (btn) btn.focus();
  }

  function confirmOrder() {
    const s = state, i = s.current, q = s.questions[i];
    if (q.type === 'order' && !(s.answers[i] && s.answers[i].length)) s.answers[i] = q.startOrder.slice();
  }

  function selectOption(optId) {
    const s = state, i = s.current, q = s.questions[i];
    if (s.mode === 'practice' && s.checked[i]) return;
    let sel = (s.answers[i] || []).slice();
    if (q.type === 'multiple') {
      if (sel.includes(optId)) sel = sel.filter((x) => x !== optId);
      else if (sel.length >= q.answer.length) return toast(`Select only ${q.answer.length}. Deselect an option first.`);
      else sel.push(optId);
    } else {
      sel = [optId];
    }
    if (sel.length) s.answers[i] = sel; else delete s.answers[i];
    if (sel.includes(optId) && s.struck[i]) s.struck[i] = s.struck[i].filter((x) => x !== optId);
    renderQuestion();
    const el = $app.querySelector(`.option[data-opt="${CSS.escape(optId)}"]`);
    if (el) el.focus();
  }

  function strikeOption(optId) {
    const s = state, i = s.current;
    if (s.mode === 'practice' && s.checked[i]) return;
    const list = s.struck[i] || [];
    s.struck[i] = list.includes(optId) ? list.filter((x) => x !== optId) : list.concat(optId);
    if (s.struck[i].includes(optId) && s.answers[i]) {
      s.answers[i] = s.answers[i].filter((x) => x !== optId);
      if (!s.answers[i].length) delete s.answers[i];
    }
    renderQuestion();
  }

  function move(dir) {
    const s = state;
    if (s.reviewList) {
      const p = s.reviewList.indexOf(s.current);
      const np = p + dir;
      if (p < 0 || np >= s.reviewList.length) { s.reviewList = null; s.view = 'review'; }
      else if (np >= 0) s.current = s.reviewList[np];
    } else {
      const sec = curSection();
      if (dir > 0 && s.current >= sec.end) s.view = 'review';
      else s.current = Math.min(sec.end, Math.max(sec.start, s.current + dir));
    }
    renderSession();
    const pane = document.getElementById('question-pane'); if (pane) pane.scrollTop = 0;
  }

  // ---------------------------------------------------------------- review screen
  function renderReview() {
    const s = state, sec = curSection();
    const idx = range(sec.start, sec.end);
    const answered = idx.filter((i) => statusOf(i) === 'complete').length;
    const open = idx.length - answered;
    const flagged = idx.filter((i) => s.flagged.includes(i)).length;
    const exam = s.mode === 'exam';
    const last = isLastSection();
    const multi = s.sections.length > 1;
    const k = s.sectionIndex + 1;
    const nextBreak = !last && s.breaks[s.sectionIndex] ? s.breaks[s.sectionIndex].minutes : 0;
    const finishLabel = last ? (exam ? 'Submit exam' : 'End exam') : 'End section';
    const finishAction = last && exam ? 'submit-exam' : 'end-section';
    const say = last
      ? `Select a question number to check it. When you are ready, select <strong>${finishLabel}</strong> at the bottom right.`
      : `Select a question number to check it. When you are ready, select <strong>End section</strong> at the bottom right.
         ${nextBreak ? `Your optional ${nextBreak}-minute break comes next.` : ''} You cannot return to Section ${k} after you end it.`;
    const tiles = idx.map((i) => {
      const st = statusOf(i), f = s.flagged.includes(i);
      return `<button class="tile is-${st} ${f ? 'is-flagged' : ''}" data-action="goto" data-index="${i}" aria-label="Question ${i + 1}, ${STATUS_LABEL[st]}${f ? ', flagged' : ''}">
        <span class="tile__num">${i + 1}</span><span class="tile__st">${STATUS_LABEL[st]}</span>${f ? '<span class="tile__flag" aria-hidden="true">⚑</span>' : ''}</button>`;
    }).join('');
    $app.innerHTML = `<div class="exam-shell">
      ${examHeader(false)}
      <main class="question-pane">
        <div class="review">
          <h1>Review${multi ? `: Section ${k} of ${s.sections.length}` : ''}</h1>
          <div class="review__next" role="note"><strong>${last ? 'Ready to finish?' : `Section ${k}: questions ${sec.start + 1}–${sec.end + 1}`}</strong><p>${say}</p></div>
          <div class="review__stats review__stats--3">
            <div><strong>${answered}</strong><span>Answered</span></div>
            <div><strong>${open}</strong><span>Unanswered</span></div>
            <div><strong>${s.practiceOnly ? '–' : flagged}</strong><span>Flagged</span></div>
          </div>
          ${open || (flagged && !s.practiceOnly) ? `<div class="review__filters">
            ${open ? `<button class="btn btn--secondary btn--small" data-action="review-filter" data-filter="incomplete">Go through unanswered (${open})</button>` : ''}
            ${flagged && !s.practiceOnly ? `<button class="btn btn--secondary btn--small" data-action="review-filter" data-filter="flagged">Go through flagged (${flagged})</button>` : ''}
          </div>` : ''}
          <div class="tiles">${tiles}</div>
        </div>
      </main>
      <footer class="exam-bottom">
        <div class="exam-bottom__nav">
          ${exam && !last ? '<button class="btn btn--bar btn--bar-end" data-action="submit-exam">Submit exam</button>' : ''}
        </div>
        <div class="exam-bottom__nav">
          <button class="btn btn--bar" data-action="return-question">◀ Return to question ${s.current + 1}</button>
          <button class="btn btn--bar btn--bar-primary" data-action="${finishAction}">${finishLabel} ▶</button>
        </div>
      </footer>
    </div>`;
    save();
  }

  function reviewFilter(f) {
    const s = state, sec = curSection();
    const idx = range(sec.start, sec.end);
    const list = f === 'flagged' ? idx.filter((i) => s.flagged.includes(i))
      : f === 'incomplete' ? idx.filter((i) => statusOf(i) !== 'complete') : idx;
    if (!list.length) return toast(f === 'flagged' ? 'No flagged questions in this section.' : 'Every question in this section is answered.');
    s.reviewList = list; s.reviewLabel = f; s.current = list[0]; s.view = 'question';
    renderSession();
  }

  function endSection() {
    const s = state, idx = range(curSection().start, curSection().end);
    const inc = idx.filter((i) => statusOf(i) !== 'complete').length;
    const fl = idx.filter((i) => s.flagged.includes(i)).length;
    const last = isLastSection();
    if (s.practiceOnly) {
      return showModal({
        title: 'Finish the practice exam?',
        body: `<p><strong>${inc}</strong> question${inc === 1 ? ' has' : 's have'} not been submitted and will be counted as unanswered.</p>`,
        actions: [{ label: 'Return to exam' }, { label: 'Finish', danger: true, onClick: () => finishExam() }]
      });
    }
    showModal({
      title: last ? 'End the exam?' : 'End this section?',
      body: `<p>This ${last && s.sections.length === 1 ? 'exam' : 'section'} has <strong>${inc}</strong> incomplete and <strong>${fl}</strong> flagged question${fl === 1 ? '' : 's'}.</p>
        <p>${last ? 'Once you end the exam you cannot change any answers, and your exam will be scored.' : 'Once you end this section you cannot return to its questions.'}</p>`,
      actions: [{ label: 'Return to exam' }, { label: last ? 'End exam' : 'End section', danger: true, onClick: () => (last ? finishExam() : startBreak()) }]
    });
  }

  function submitExam() {
    const s = state, all = range(0, s.questions.length - 1);
    const total = all.length;
    const answered = all.filter((i) => statusOf(i) === 'complete').length;
    const unanswered = total - answered;
    const fl = s.flagged.length;
    showModal({
      title: unanswered ? 'Submit exam early?' : 'Submit exam?',
      body: `<p>You have answered <strong>${answered} of ${total}</strong> questions${fl ? ` and flagged <strong>${fl}</strong>` : ''}.</p>
        ${unanswered ? `<p>The <strong>${unanswered}</strong> unanswered question${unanswered === 1 ? '' : 's'} will score zero. Your result is worked out from all ${total} questions.</p>` : ''}
        <p>After you submit, you cannot continue this attempt or change any answers.</p>`,
      actions: [{ label: 'Return to exam' }, { label: 'Submit exam', primary: true, onClick: () => finishExam() }]
    });
  }

  // ---------------------------------------------------------------- breaks
  function startBreak() {
    const b = state.breaks[state.sectionIndex] || { minutes: 10 };
    state.view = 'break'; state.reviewList = null; state.breakRemaining = b.minutes * 60;
    renderSession();
  }
  function renderBreak() {
    const s = state;
    $app.innerHTML = `<div class="exam-shell">
      ${examHeader(false)}
      <main class="question-pane"><div class="break">
        <h1>Optional break</h1>
        <p>Section ${s.sectionIndex + 1} is complete and locked. The exam clock is paused while you are on break.</p>
        <p class="break__clock" id="break-timer">${fmtTime(s.breakRemaining)}</p>
        <p class="muted">Section ${s.sectionIndex + 2} starts automatically when the break time ends.</p>
        <button class="btn btn--primary btn--large" data-action="end-break">Start section ${s.sectionIndex + 2} now</button>
        <p><button class="btn btn--ghost" data-action="submit-exam">Submit exam now</button></p>
      </div></main>
    </div>`;
    save();
  }
  function endBreak() {
    const s = state;
    s.sectionIndex++; s.current = curSection().start; s.view = 'question'; s.breakRemaining = 0;
    renderSession();
  }

  // ---------------------------------------------------------------- timer
  function tick() {
    const s = state;
    if (!s) return stopTimer();
    if (s.view === 'break') {
      s.breakRemaining--;
      if (s.breakRemaining <= 0) return endBreak();
      const el = document.getElementById('break-timer'); if (el) el.textContent = fmtTime(s.breakRemaining);
    } else {
      s.elapsed++;
      if (s.timeLimit) {
        const rem = s.timeLimit - s.elapsed;
        if (rem <= 300 && !s.warned) { s.warned = true; toast('5 minutes remaining.'); }
        if (rem <= 0) {
          closeModal();
          finishExam({ timeUp: true });
          return showModal({ title: 'Time is up', body: '<p>The exam time has expired. Your answers have been submitted and scored.</p>' });
        }
      }
      const el = document.getElementById('timer');
      if (el) { el.innerHTML = timerText(); el.classList.toggle('is-low', !!isLow()); }
    }
    save(true);
  }

  // ---------------------------------------------------------------- scoring
  function rating(p) {
    const bands = CFG.ratingBands || [{ min: 0, label: '', cls: 'target' }];
    return bands.find((b) => p >= b.min) || bands[bands.length - 1];
  }

  function finishExam(opts) {
    stopTimer(); closeCalc();
    const s = state;
    const items = s.questions.map((q, i) => {
      // PRACTICE-ONLY: an answer counts only once it has been submitted.
      const response = s.practiceOnly && !s.checked[i] ? [] : s.answers[i] || [];
      return { text: q.text, domain: q.domain, type: q.type, subtype: q.subtype || '', options: q.options,
        items: q.items || null, targets: q.targets || null, tiles: q.tiles || null, sequence: !!q.sequence,
        caseTitle: q.caseStudy ? ((s.caseStudies || []).find((c) => c.id === q.caseStudy) || {}).title || '' : '',
        answer: q.answer, response,
        correct: isCorrect(q, response), explanation: q.explanation, flagged: s.flagged.includes(i) };
    });
    const correct = items.filter((x) => x.correct).length;
    const percent = Math.round((correct / items.length) * 100);
    const byDomain = {};
    items.forEach((x) => { const d = byDomain[x.domain] || (byDomain[x.domain] = { key: x.domain, correct: 0, total: 0 }); d.total++; if (x.correct) d.correct++; });
    const domains = Object.values(byDomain).map((d) => Object.assign(d, { name: domainName(s.domains, d.key), percent: Math.round((d.correct / d.total) * 100) }));
    const result = {
      id: 'r' + Date.now(), examId: s.examId, examTitle: s.examTitle, mode: s.mode, candidate: s.candidate,
      date: new Date().toISOString(), total: items.length, correct, percent,
      passingScore: s.practiceOnly ? null : s.passingScore, passed: s.practiceOnly ? null : percent >= s.passingScore,
      practiceOnly: !!s.practiceOnly, timeUsed: s.elapsed, timeLimit: s.timeLimit,
      timeUp: !!(opts && opts.timeUp), domains, items
    };
    const hist = store.get(KEYS.history, []);
    hist.unshift(result);
    store.set(KEYS.history, hist.slice(0, CFG.historyLimit || 25));
    store.del(KEYS.session);
    state = null;
    cloud.clear();
    viewing = { result, filter: null };
    renderResults();
    // SUPABASE: also save the score to the signed-in user's account.
    if (AUTH && AUTH.user) {
      AUTH.saveAttempt(result).then(({ error }) => {
        toast(error ? 'Could not save this result online. It is kept in this browser.' : 'Result saved to your account.');
        if (error && window.console) console.warn('Supabase save failed:', error.message || error);
      });
    }
  }

  // ================================================================ RESULTS
  // PRACTICE-ONLY results: counts and the two time figures, no pass mark
  function renderPracticeResults() {
    const r = viewing.result;
    const unanswered = r.items.filter((x) => !hasResponse(x.response)).length;
    $app.innerHTML = `${topbar()}
      <main class="page">
        <section class="score is-practice">
          <div class="score__main">
            <p class="score__label">Practice result</p>
            <h1>Practice complete</h1>
            <p>${h(r.examTitle)}${r.candidate ? ` · ${h(r.candidate)}` : ''} · ${h(new Date(r.date).toLocaleString())}</p>
          </div>
          <div class="score__num"><strong>${r.correct} / ${r.total}</strong><span>correct answers</span></div>
        </section>
        <section class="stats">
          <div><strong>${r.correct}</strong><span>Correct</span></div>
          <div><strong>${r.total - r.correct - unanswered}</strong><span>Incorrect</span></div>
          <div><strong>${unanswered}</strong><span>Unanswered</span></div>
          <div><strong>${fmtTime(r.timeUsed)}</strong><span>Total time</span></div>
          <div><strong>${fmtTime(avgOf(r))}</strong><span>Average per question</span></div>
        </section>
        <div class="actions-row no-print">
          <button class="btn btn--primary" data-action="show-answers">Review answers</button>
          <button class="btn btn--secondary" data-action="retake" data-id="${h(r.examId)}">Retake exam</button>
          <button class="btn btn--secondary" data-action="print">Print / save PDF</button>
          <button class="btn btn--ghost" data-action="home">Home</button>
        </div>
        <div id="answers"></div>
      </main>`;
    window.scrollTo(0, 0);
    document.title = `Practice result – ${APP_NAME}`;
  }

  function renderResults() {
    if (viewing.result.practiceOnly) return renderPracticeResults();
    const r = viewing.result;
    const answered = r.items.filter((x) => hasResponse(x.response)).length;
    const partial = answered > 0 && answered < r.total;
    const rows = r.domains.map((d) => {
      const rt = rating(d.percent);
      return `<tr><th scope="row">${h(d.name)}</th><td class="num">${d.correct} / ${d.total}</td>
        <td class="bar-cell"><div class="bar" role="img" aria-label="${d.percent}%"><span class="bar__fill bar__fill--${rt.cls}" style="width:${d.percent}%"></span></div></td>
        <td class="num">${d.percent}%</td><td><span class="rating rating--${rt.cls}">${h(rt.label)}</span></td></tr>`;
    }).join('');
    $app.innerHTML = `${topbar()}
      <main class="page">
        <section class="score ${r.passed ? 'is-pass' : 'is-fail'}">
          <div class="score__main">
            <p class="score__label">${r.mode === 'practice' ? 'Practice result' : 'Exam result'}${r.timeUp ? ' · time expired' : ''}</p>
            <h1>${r.passed ? 'Pass' : 'Did not pass'}</h1>
            <p>${h(r.examTitle)}${r.candidate ? ` · ${h(r.candidate)}` : ''} · ${h(new Date(r.date).toLocaleString())}</p>
          </div>
          <div class="score__num"><strong>${r.percent}%</strong><span>Pass mark ${r.passingScore}%</span></div>
        </section>
        ${partial ? `<p class="partial-note">You answered <strong>${answered} of ${r.total}</strong> questions and got <strong>${r.correct}</strong> of those right (<strong>${Math.round((r.correct / answered) * 100)}%</strong>). The result above counts the ${r.total - answered} unanswered question${r.total - answered === 1 ? '' : 's'} as zero.</p>` : ''}
        <section class="stats">
          <div><strong>${r.correct} / ${r.total}</strong><span>Correct</span></div>
          <div><strong>${answered}</strong><span>Answered</span></div>
          <div><strong>${r.items.filter((x) => x.flagged).length}</strong><span>Flagged</span></div>
          <div><strong>${fmtTime(r.timeUsed)}</strong><span>${r.timeLimit ? `of ${fmtTime(r.timeLimit)} used` : 'Time spent'}</span></div>
        </section>
        <section class="card">
          <h2 class="card__title">Performance by domain</h2>
          <div class="table-wrap"><table class="table table--domains">
            <thead><tr><th>Domain</th><th class="num">Correct</th><th>Score</th><th class="num">%</th><th>Rating</th></tr></thead>
            <tbody>${rows}</tbody></table></div>
          <p class="muted small">Ratings: ${(CFG.ratingBands || []).map((b) => `${h(b.label)} ≥ ${b.min}%`).join(' · ')}</p>
        </section>
        <div class="actions-row no-print">
          <button class="btn btn--primary" data-action="show-answers">Review answers</button>
          <button class="btn btn--secondary" data-action="retake" data-id="${h(r.examId)}">Retake exam</button>
          <button class="btn btn--secondary" data-action="print">Print / save PDF</button>
          <button class="btn btn--ghost" data-action="home">Home</button>
        </div>
        <div id="answers"></div>
      </main>`;
    window.scrollTo(0, 0);
    document.title = `Score report – ${APP_NAME}`;
  }

  function answerDetail(x) {
    if (x.type === 'hotspot' || x.type === 'yesno' || x.type === 'dragdrop') {
      const show = (k, id) => {
        if (!id) return '<span class="muted">No answer</span>';
        if (x.type === 'yesno') return id === 'yes' ? 'Yes' : 'No';
        if (x.type === 'dragdrop') return rich(((x.tiles || []).find((t) => t.id === id) || {}).text || '');
        return rich(((x.items[k].options || []).find((o) => o.id === id) || {}).text || '');
      };
      const head = x.type === 'yesno' ? 'Statement' : x.type === 'dragdrop' && x.sequence ? 'Step' : 'Box';
      return `<div class="table-wrap"><table class="table table--answers">
        <thead><tr><th>${head}</th><th>Your answer</th><th>Correct answer</th></tr></thead>
        <tbody>${x.items.map((it, k) => {
          const ok = x.response[k] === x.answer[k];
          return `<tr class="${ok ? 'is-correct' : 'is-wrong'}"><td>${rich(it.text)}</td>
            <td>${show(k, x.response[k])} ${markHtml(ok)}</td><td>${show(k, x.answer[k])}</td></tr>`;
        }).join('')}</tbody></table></div>`;
    }
    if (x.type === 'match') {
      const t = (id) => ((x.targets || []).find((y) => y.id === id) || {}).text || '';
      return `<div class="table-wrap"><table class="table table--answers">
        <thead><tr><th>Item</th><th>Your answer</th><th>Correct answer</th></tr></thead>
        <tbody>${x.items.map((it, k) => {
          const ok = x.response[k] === x.answer[k];
          return `<tr class="${ok ? 'is-correct' : 'is-wrong'}"><td>${rich(it.text)}</td>
            <td>${x.response[k] ? rich(t(x.response[k])) : '<span class="muted">No answer</span>'} <span class="mark ${ok ? 'mark--ok' : 'mark--bad'}">${ok ? '✓' : '✗'}</span></td>
            <td>${rich(t(x.answer[k]))}</td></tr>`;
        }).join('')}</tbody></table></div>`;
    }
    if (x.type === 'order') {
      const t = (id) => ((x.items || []).find((y) => y.id === id) || {}).text || '';
      const yours = hasResponse(x.response)
        ? `<ol>${x.response.map((id, k) => `<li class="${id === x.answer[k] ? 'is-correct' : 'is-wrong'}">${rich(t(id))}</li>`).join('')}</ol>`
        : '<p class="muted">No answer</p>';
      return `<div class="order-compare">
        <div><h4>Your order</h4>${yours}</div>
        <div><h4>Correct order</h4><ol>${x.answer.map((id) => `<li>${rich(t(id))}</li>`).join('')}</ol></div></div>`;
    }
    return `<ul class="answer__opts">${x.options.map((o, k) => {
      const isAns = x.answer.includes(o.id), picked = x.response.includes(o.id);
      return `<li class="${isAns ? 'is-correct' : picked ? 'is-wrong' : ''}"><span class="option__letter">${letter(k)}.</span>
        <span>${rich(o.text)}</span>${isAns ? '<span class="tag tag--ok">Correct answer</span>' : ''}${picked ? '<span class="tag">Your answer</span>' : ''}</li>`;
    }).join('')}</ul>`;
  }

  function renderAnswers(filter) {
    const r = viewing.result;
    viewing.filter = filter;
    const pred = {
      all: () => true, incorrect: (x) => !x.correct && (r.practiceOnly || hasResponse(x.response)), correct: (x) => x.correct,
      flagged: (x) => x.flagged, unanswered: (x) => !hasResponse(x.response), answered: (x) => hasResponse(x.response)
    }[filter] || (() => true);
    const list = r.items.map((x, i) => ({ x, i })).filter(({ x }) => pred(x));
    const filters = r.practiceOnly ? [] : ['all', 'answered', 'incorrect', 'correct', 'flagged', 'unanswered'];
    const cards = list.map(({ x, i }) => `
      <article class="answer ${x.correct ? 'is-ok' : 'is-bad'}">
        <header class="answer__head"><span>Question ${i + 1} · ${h((r.domains.find((d) => d.key === x.domain) || { name: titleCase(x.domain) }).name)}</span>
          <span class="result-tag ${x.correct ? 'is-pass' : 'is-fail'}">${x.correct ? 'Correct' : hasResponse(x.response) ? 'Incorrect' : 'Unanswered'}</span>${x.flagged && !r.practiceOnly ? '<span class="flag-badge">⚑ Flagged</span>' : ''}</header>
        ${x.caseTitle ? `<p class="answer__case">Case study: ${h(x.caseTitle)}</p>` : ''}
        <div class="question__text">${rich(x.text)}</div>
        ${answerDetail(x)}
        ${x.explanation ? `<div class="answer__exp"><strong>${r.practiceOnly ? 'Justification' : 'Explanation'}.</strong> ${rich(x.explanation)}</div>` : ''}
      </article>`).join('') || '<p class="muted">No questions match this filter.</p>';
    document.getElementById('answers').innerHTML = `
      <section class="answers">
        <h2 class="section-title">Answer review</h2>
        ${filters.length ? `<div class="segmented no-print" role="group" aria-label="Filter answers">${filters.map((f) =>
          `<button class="${f === filter ? 'is-on' : ''}" data-action="answers-filter" data-filter="${f}" aria-pressed="${f === filter}">${titleCase(f)}</button>`).join('')}</div>` : ''}
        ${cards}
      </section>`;
  }

  // ================================================================ CALCULATOR
  function evaluate(src) {
    const s = src.replace(/\s+/g, '').replace(/×/g, '*').replace(/÷/g, '/').replace(/−/g, '-');
    let i = 0;
    const num = () => {
      const m = /^(\d+\.?\d*|\.\d+)(e[-+]?\d+)?/i.exec(s.slice(i));
      if (!m) throw new Error('syntax'); i += m[0].length; return parseFloat(m[0]);
    };
    const factor = () => {
      const c = s[i];
      if (c === '-') { i++; return -factor(); }
      if (c === '+') { i++; return factor(); }
      if (c === '(') { i++; const v = expr(); if (s[i] !== ')') throw new Error('syntax'); i++; return v; }
      return num();
    };
    const term = () => { let v = factor(); while (s[i] === '*' || s[i] === '/') { const op = s[i++]; const r = factor(); v = op === '*' ? v * r : v / r; } return v; };
    const expr = () => { let v = term(); while (s[i] === '+' || s[i] === '-') { const op = s[i++]; const r = term(); v = op === '+' ? v + r : v - r; } return v; };
    const v = expr();
    if (i !== s.length || !isFinite(v)) throw new Error('syntax');
    return Math.round(v * 1e10) / 1e10;
  }
  function closeCalc() { const c = document.getElementById('calc'); if (c) c.remove(); }
  function toggleCalc() {
    if (document.getElementById('calc')) return closeCalc();
    const keys = ['C', '⌫', '√', '÷', '7', '8', '9', '×', '4', '5', '6', '−', '1', '2', '3', '+', '(', '0', '.', ')', '='];
    const el = document.createElement('div');
    el.id = 'calc'; el.className = 'calc'; el.setAttribute('role', 'dialog'); el.setAttribute('aria-label', 'Calculator');
    el.innerHTML = `<div class="calc__head"><span>Calculator</span><button type="button" class="calc__close" aria-label="Close calculator">×</button></div>
      <input class="calc__display" aria-label="Calculator display" autocomplete="off" spellcheck="false">
      <div class="calc__keys">${keys.map((k) => `<button type="button" data-k="${k}" class="${k === '=' ? 'calc__eq' : /[÷×−+√]/.test(k) ? 'calc__op' : ''}">${k}</button>`).join('')}</div>`;
    document.body.appendChild(el);
    const d = el.querySelector('.calc__display');
    const run = (fn) => { try { d.value = String(fn()); } catch (e) { d.value = 'Error'; } };
    el.querySelector('.calc__close').addEventListener('click', closeCalc);
    el.querySelector('.calc__keys').addEventListener('click', (e) => {
      const k = e.target.closest('button') && e.target.closest('button').dataset.k;
      if (!k) return;
      if (d.value === 'Error') d.value = '';
      if (k === 'C') d.value = '';
      else if (k === '⌫') d.value = d.value.slice(0, -1);
      else if (k === '=') run(() => evaluate(d.value || '0'));
      else if (k === '√') run(() => { const v = evaluate(d.value || '0'); if (v < 0) throw new Error('neg'); return Math.round(Math.sqrt(v) * 1e10) / 1e10; });
      else d.value += ({ '÷': '/', '×': '*', '−': '-' })[k] || k;
      d.focus();
    });
    d.addEventListener('keydown', (e) => { if (e.key === 'Enter') { e.preventDefault(); run(() => evaluate(d.value || '0')); } e.stopPropagation(); });
    // drag by header
    const head = el.querySelector('.calc__head');
    head.addEventListener('pointerdown', (e) => {
      if (e.target.closest('button')) return;
      const r = el.getBoundingClientRect(), ox = e.clientX - r.left, oy = e.clientY - r.top;
      const mv = (ev) => {
        el.style.left = Math.max(0, Math.min(window.innerWidth - r.width, ev.clientX - ox)) + 'px';
        el.style.top = Math.max(0, Math.min(window.innerHeight - r.height, ev.clientY - oy)) + 'px';
        el.style.right = 'auto'; el.style.bottom = 'auto';
      };
      const up = () => { window.removeEventListener('pointermove', mv); window.removeEventListener('pointerup', up); };
      window.addEventListener('pointermove', mv); window.addEventListener('pointerup', up);
    });
    d.focus();
  }

  // ================================================================ EVENTS
  const actions = {
    home: () => { if (state) { save(); } renderHome(); },
    resume: resumeSession,
    discard: () => showModal({
      title: 'Discard exam in progress?', body: '<p>Your answers for this attempt will be lost.</p>',
      actions: [{ label: 'Cancel' }, { label: 'Discard', danger: true, onClick: () => { store.del(KEYS.session); cloud.clear(); renderHome(); } }]
    }),
    'open-exam': (el) => openExam(el.dataset.id),
    'toggle-results': () => { showAllResults = !showAllResults; renderHome(); },
    'remove-custom': (el) => showModal({
      title: 'Remove imported exam?', body: '<p>This removes it from this browser. Your past results stay in your history.</p>',
      actions: [{ label: 'Cancel' }, { label: 'Remove', danger: true, onClick: () => {
        store.set(KEYS.custom, store.get(KEYS.custom, []).filter((d) => String(d.id) !== el.dataset.id)); loadExams(); renderHome();
      } }]
    }),
    template: downloadTemplate,
    'clear-history': () => showModal({
      title: 'Clear all attempts?', body: '<p>This permanently deletes your saved score reports from this browser.</p>',
      actions: [{ label: 'Cancel' }, { label: 'Clear history', danger: true, onClick: () => { store.del(KEYS.history); renderHome(); } }]
    }),
    'view-result': (el) => {
      const r = store.get(KEYS.history, []).find((x) => x.id === el.dataset.id);
      if (r) { viewing = { result: r, filter: null }; renderResults(); }
    },
    'intro-next': () => {
      readIntroFields();
      if (intro.step === 1 && !intro.agreed) return toast('Please accept the agreement to continue.');
      intro.step++; renderIntro();
    },
    'intro-back': () => { readIntroFields(); intro.step--; renderIntro(); },
    'intro-begin': beginExam,
    select: (el) => selectOption(el.dataset.opt),
    strike: (el) => strikeOption(el.dataset.opt),
    flag: () => {
      const i = state.current;
      state.flagged = state.flagged.includes(i) ? state.flagged.filter((x) => x !== i) : state.flagged.concat(i);
      renderQuestion();
    },
    check: () => { confirmOrder(); state.checked[state.current] = true; renderQuestion(); },
    'order-up': (el) => moveStep(el.dataset.step, -1),
    'order-down': (el) => moveStep(el.dataset.step, 1),
    'order-confirm': () => { confirmOrder(); renderQuestion(); },
    prev: () => move(-1),
    next: () => move(1),
    review: () => { state.reviewList = null; state.view = 'review'; renderSession(); },
    'return-question': () => { state.view = 'question'; renderSession(); },
    goto: (el) => { state.reviewList = null; state.current = Number(el.dataset.index); state.view = 'question'; renderSession(); },
    'review-filter': (el) => reviewFilter(el.dataset.filter),
    'end-section': endSection,
    'submit-exam': submitExam,
    'dd-pick': (el) => {
      const i = state.current;
      if (state.mode === 'practice' && state.checked[i]) return;
      ddPicked = ddPicked === el.dataset.tile ? null : el.dataset.tile;
      renderQuestion();
      const t = $app.querySelector(`.dd-tile[data-tile="${CSS.escape(el.dataset.tile)}"]`); if (t) t.focus();
    },
    'dd-place': (el) => { if (ddPicked) setSlot(Number(el.dataset.slot), ddPicked); else toast('Click an item first, then click a box.'); },
    'dd-clear': (el) => setSlot(Number(el.dataset.slot), ''),
    'case-tab': (el) => { caseTab[el.dataset.case] = Number(el.dataset.tab); renderQuestion(); },
    'end-break': endBreak,
    calc: toggleCalc,
    'font-inc': () => { prefs.font = Math.min(1.5, +(prefs.font + 0.1).toFixed(1)); store.set(KEYS.prefs, prefs); renderQuestion(); },
    'font-dec': () => { prefs.font = Math.max(0.8, +(prefs.font - 0.1).toFixed(1)); store.set(KEYS.prefs, prefs); renderQuestion(); },
    'show-answers': () => { renderAnswers(viewing.filter || (viewing.result.items.some((x) => !hasResponse(x.response)) && viewing.result.items.some((x) => hasResponse(x.response)) && !viewing.result.practiceOnly ? 'answered' : 'all')); document.getElementById('answers').scrollIntoView({ behavior: 'smooth' }); },
    'answers-filter': (el) => renderAnswers(el.dataset.filter),
    retake: (el) => openExam(el.dataset.id),
    print: () => { if (!viewing.filter) renderAnswers('all'); window.print(); },
    'sign-out': () => {
      const out = async () => {
        if (state) { save(); stopTimer(); }
        if (cloud.snap) { clearTimeout(cloud.timer); await Promise.race([cloud.push(), new Promise((r) => setTimeout(r, 2500))]); }
        AUTH.signOut();
      };
      if (state) {
        return showModal({
          title: 'Sign out during an exam?', body: '<p>Your progress is saved, and you can resume after signing back in, on this or another device.</p>',
          actions: [{ label: 'Cancel' }, { label: 'Sign out', danger: true, onClick: out }]
        });
      }
      out();
    }
  };

  // Enlarge a question image in a pop-up (the button sits inside options too, without selecting them)
  actions['zoom-img'] = (el) => {
    const src = window.ExamFormat.safeImageSrc(el.dataset.src);
    if (!src) return;
    showModal({ title: el.dataset.alt || 'Image', body: `<img class="zoom-img" src="${h(src)}" alt="${h(el.dataset.alt || '')}">`,
      actions: [{ label: 'Close', primary: true }] });
  };

  document.addEventListener('click', (e) => {
    const el = e.target.closest('[data-action]');
    if (!el || el.disabled) return;
    const fn = actions[el.dataset.action];
    if (fn) { e.preventDefault(); fn(el, e); }
  });

  // Match and hotspot questions use drop-downs; Yes/No questions use radio buttons.
  document.addEventListener('change', (e) => {
    const sel = e.target.closest && e.target.closest('select[data-match-row]');
    if (sel && state && state.view === 'question') return setMatch(Number(sel.dataset.matchRow), sel.value);
    const yn = e.target.closest && e.target.closest('input[data-yesno-row]');
    if (yn && state && state.view === 'question') setYesNo(Number(yn.dataset.yesnoRow), yn.value);
  });

  // Drag and drop: drag an item onto a box (mouse). Clicking or tapping works too (see dd-pick / dd-place).
  document.addEventListener('dragstart', (e) => {
    const t = e.target.closest && e.target.closest('.dd-tile[data-tile]');
    if (!t || !state) return;
    e.dataTransfer.setData('text/plain', t.dataset.tile);
    e.dataTransfer.effectAllowed = 'copyMove';
  });
  document.addEventListener('dragover', (e) => {
    const slot = e.target.closest && e.target.closest('.dd-slot[data-action="dd-place"]');
    if (slot) { e.preventDefault(); slot.classList.add('is-over'); }
  });
  document.addEventListener('dragleave', (e) => {
    const slot = e.target.closest && e.target.closest('.dd-slot');
    if (slot) slot.classList.remove('is-over');
  });
  document.addEventListener('drop', (e) => {
    const slot = e.target.closest && e.target.closest('.dd-slot[data-action="dd-place"]');
    if (!slot || !state) return;
    e.preventDefault();
    const id = e.dataTransfer.getData('text/plain');
    if (id) setSlot(Number(slot.dataset.slot), id);
  });

  document.addEventListener('contextmenu', (e) => {
    const opt = e.target.closest('.option[data-opt]');
    if (opt && state && state.view === 'question') { e.preventDefault(); strikeOption(opt.dataset.opt); }
  });

  document.addEventListener('keydown', (e) => {
    if (document.querySelector('.modal-backdrop')) return;
    if (e.target.closest && e.target.closest('#calc')) return;
    const opt = e.target.closest && e.target.closest('.option[data-opt]');
    if (opt && e.target.closest('button') && (e.key === 'Enter' || e.key === ' ')) return;
    if (opt && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); return selectOption(opt.dataset.opt); }
    const slot = e.target.closest && e.target.closest('.dd-slot[data-action="dd-place"]');
    if (slot && !e.target.closest('button') && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); return actions['dd-place'](slot); }
    if (!state || state.view === 'break' || !e.altKey) return;
    const k = e.key.toLowerCase();
    const map = state.view === 'question'
      ? Object.assign({ n: 'next', p: 'prev', r: 'review' }, state.practiceOnly ? {} : { f: 'flag' })
      : { r: 'return-question' };
    if (map[k]) {
      e.preventDefault();
      const btn = $app.querySelector(`[data-action="${map[k]}"]`);
      if (btn && !btn.disabled) actions[map[k]](btn);
    }
  });

  // ---------------------------------------------------------------- boot
  async function boot() {
    // SUPABASE: keep each user's in-progress exam and history separate on shared computers.
    if (AUTH && AUTH.user) ['session', 'history', 'custom'].forEach((k) => { KEYS[k] += '.' + AUTH.user.id; });
    else if (AUTH && AUTH.adminView) ['session', 'history', 'custom'].forEach((k) => { KEYS[k] += '.admin'; });
    // SUPABASE: exams uploaded on the Admin page. Students only receive published ones.
    if (AUTH && AUTH.client) {
      $app.innerHTML = `${topbar()}<main class="page"><p class="muted">Loading exams…</p></main>`;
      try {
        // Settings columns come from setup-exam-simulators.sql; without it, load as before.
        let res = await AUTH.client.from('exams').select('id, published, definition, certification, poster_url, duration_minutes, passing_score, access_type, mode, shop_url').order('title');
        if (res.error) res = await AUTH.client.from('exams').select('id, published, definition').order('title');
        if (res.error) throw res.error;
        onlineRows = res.data || [];
      } catch (err) {
        console.warn('Could not load online exams:', (err && err.message) || err);
        if (AUTH.isStaff()) setTimeout(() => toast('Online exams are not set up yet: run supabase/setup-exams.sql in Supabase.'), 300);
      }
      // COURSES: which exams belong to a course, and which courses this student is enrolled in.
      if (!AUTH.isStaff()) {
        try {
          const [links, mine] = await Promise.all([
            AUTH.client.from('course_exams').select('course_id, exam_id'),
            AUTH.client.rpc('my_courses')
          ]);
          if (links.error || mine.error) throw (links.error || mine.error);
          const list = mine.data || [];
          courseInfo = {
            restricted: new Set((links.data || []).map((l) => l.exam_id)),
            open: new Set(list.filter(courseActive).flatMap((c) => c.exam_ids || [])),
            mine: list
          };
        } catch (err) {
          courseInfo = null;   // courses not set up yet: everyone sees every published exam, as before
          console.warn('Courses not available:', (err && err.message) || err);
        }
        // ACCESS: per-exam access (Shopify or admin) and exams whose access has ended
        if (AUTH.user) {
          const [acc, ended] = await Promise.all([AUTH.client.rpc('my_exam_access'), AUTH.client.rpc('my_expired_exams')]);
          if (acc.error) console.warn('Exam access not available:', acc.error.message);
          buildAccess(acc.error ? [] : acc.data);
          expiredExams = ended.error ? [] : (ended.data || []);
        }
      }
    }
    // CLOUD RESUME: an unfinished exam saved from another device or browser
    if (AUTH && AUTH.client && AUTH.user) {
      try {
        const row = await cloud.fetch();
        const local = store.get(KEYS.session, null);
        if (row && row.state && row.state.questions && (!local || (row.state.savedAt || 0) > (local.savedAt || 0))) store.set(KEYS.session, row.state);
        else if (cloud.on && !row && local && local.synced) store.del(KEYS.session);   // finished or discarded on another device
      } catch (err) { console.warn('Resume on other devices is off:', (err && err.message) || err); }
    }
    loadExams();
    renderHome();
  }
  if (AUTH) AUTH.onSignedIn(boot); else boot();
  // Leaving the page or switching apps (e.g. on a phone): send the latest progress.
  document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'hidden' && cloud.snap) { clearTimeout(cloud.timer); cloud.push(); } });
})();
