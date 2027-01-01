/* ExamSim – admin page: users, results, exam simulators (settings, access, Shopify orders) and orders.
   Courses were removed from this page on 24 Dec 2026: students get access from a Shopify order, or an admin gives access by hand for an offline payment (Access panel). There are no free exams.
   Opened with a private admin link (js/admin-link.js), no sign-in. Admins can block/unblock students.
   (Roles are changed in Supabase, profiles table.)
   Everything here is enforced again by the database rules in supabase/setup.sql. */
(function () {
  'use strict';

  const AUTH = window.ExamAuth;
  const APP_NAME = (window.APP_CONFIG && window.APP_CONFIG.name) || 'ExamSim';
  const $app = document.getElementById('app');
  // The student page that belongs to this admin page (preview-admin.html -> preview.html, admin.html -> index.html)
  const STUDENT_PAGE = /preview-admin\.html$/i.test(location.pathname) ? 'preview.html' : 'index.html';
  const h = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const fmtDate = (d) => (d ? new Date(d).toLocaleString() : '');
  const pad = (n) => String(n).padStart(2, '0');
  // Time as h:mm:ss (total time used, and average per question)
  const fmtClock = (sec) => {
    if (sec == null) return '';
    sec = Math.max(0, Math.round(sec));
    return `${Math.floor(sec / 3600)}:${pad(Math.floor((sec % 3600) / 60))}:${pad(sec % 60)}`;
  };
  const avgPerQ = (a) => (a.time_used_seconds == null || !a.total_questions ? null : a.time_used_seconds / a.total_questions);
  const noPassMark = (a) => a.passing_score == null;   // practice-only exams have no pass mark

  let profiles = [];
  let attempts = [];
  let examRows = [];
  let examsMissing = '';   // set when the exams table has not been created yet
  let notice = null;       // { kind: 'error' | 'ok', title, text } shown above the exams table
  let tab = 'users';
  let filter = '';
  // EXAM SIMULATORS: per-exam settings, buyers' access, Shopify orders (setup-exam-simulators.sql)
  let access = [];
  let orders = [];
  let simMissing = '';      // set when setup-exam-simulators.sql has not been run yet
  let settingsForm = null;  // the exam being edited { id, title, ... }
  let accessFor = null;     // exam id whose access list is open
  let manageId = null;      // simulator whose Manage panel is open under its row
  let manageTab = 'exams';  // 'exams' | 'settings' | 'access'
  let grantDraft = { emails: '', days: '', ref: '' };   // Access panel: offline-payment form
  let catFilter = '';       // Exam Simulators tab: category filter ('' = all)
  let statusFilter = '';    // Exam Simulators tab: '' | 'published' | 'hidden' | 'nosku'
  let highlightId = '';     // exam just uploaded or replaced (marked in the table)
  const EMAIL_RE = /^[^@\s]+@[^@\s]+\.[^@\s]+$/;
  const fmtDay = (d) => (d ? new Date(d).toLocaleDateString(undefined, { day: 'numeric', month: 'short', year: 'numeric' }) : '');
  const isActive = (e) => Date.now() >= Date.parse(e.starts_at) && Date.now() < Date.parse(e.expires_at);

  function toast(msg) {
    const t = document.createElement('div');
    t.className = 'toast'; t.setAttribute('role', 'status'); t.textContent = msg;
    document.body.appendChild(t);
    setTimeout(() => t.classList.add('is-out'), 2600);
    setTimeout(() => t.remove(), 3000);
  }

  function header() {
    return `<header class="appbar"><a class="appbar__brand" href="preview.html"><img class="appbar__logoimg" src="assets/team-academy-logo.png" alt="Team Academy"></a>
      <span class="appbar__tag">Admin</span>
      <span class="appbar__user"><span class="appbar__name">${h(AUTH.displayName())}</span>
      <a class="btn btn--small btn--secondary" href="${STUDENT_PAGE}#admin-view">Student site</a></span></header>`;
  }

  async function load() {
    const c = AUTH.client;
    const [p, a, x] = await Promise.all([
      c.from('profiles').select('*').order('created_at', { ascending: false }),
      c.from('attempts').select('*').order('created_at', { ascending: false }).limit(2000),
      c.from('exams').select('*').order('category').order('title')
    ]);
    if (p.error) throw p.error;
    if (a.error) throw a.error;
    profiles = p.data || [];
    attempts = a.data || [];
    examsMissing = x.error ? x.error.message : '';
    examRows = x.error ? [] : (x.data || []);
    const [ac, od] = await Promise.all([
      c.from('exam_access').select('*').order('expires_at', { ascending: false }),
      c.from('shopify_orders').select('*').order('received_at', { ascending: false }).limit(500)
    ]);
    simMissing = ac.error || od.error ? (ac.error || od.error).message : (examRows.length && !examRows.some((r) => 'access_type' in r) ? 'exam settings columns missing' : '');
    access = ac.error ? [] : (ac.data || []);
    orders = od.error ? [] : (od.data || []);
  }

  const byId = () => Object.fromEntries(profiles.map((p) => [p.id, p]));

  function stats() {
    const since = Date.now() - 30 * 864e5;
    const exams = attempts.filter((a) => a.mode === 'exam');
    const passRate = exams.length ? Math.round((exams.filter((a) => a.passed).length / exams.length) * 100) : null;
    const activeUsers = new Set(attempts.filter((a) => Date.parse(a.created_at) >= since).map((a) => a.user_id)).size;
    return `<p class="admin-stats"><span><strong>${profiles.length}</strong> registered users</span>
      <span><strong>${activeUsers}</strong> took an exam in the last 30 days</span>
      <span><strong>${attempts.length}</strong> saved attempts</span>
      <span>pass rate (exam mode) <strong>${passRate == null ? '–' : passRate + '%'}</strong></span></p>`;
  }

  function usersTable() {
    const isAdmin = AUTH.isAdmin();
    const counts = {};
    attempts.forEach((a) => { counts[a.user_id] = (counts[a.user_id] || 0) + 1; });
    const q = filter.toLowerCase();
    const rows = profiles.filter((p) => !q || `${p.full_name} ${p.email} ${p.role}`.toLowerCase().includes(q)).map((p) => {
      const me = p.id === AUTH.user.id;
      const roleTag = p.role === 'admin' ? ' <span class="pill">Admin</span>' : p.role === 'trainer' ? ' <span class="pill">Trainer</span>' : '';
      const actions = isAdmin && !me && p.role !== 'admin'
        ? `<button class="btn btn--small ${p.is_active ? 'btn--secondary' : 'btn--primary'}" data-action="toggle-active" data-id="${h(p.id)}">${p.is_active ? 'Block' : 'Unblock'}</button>`
        : '';
      return `<tr>
        <td>${h(p.full_name) || '<span class="muted">(no name)</span>'}${roleTag}</td>
        <td>${h(p.email)}</td>
        <td><span class="result-tag ${p.is_active ? 'is-pass' : 'is-fail'}">${p.is_active ? 'Active' : 'Blocked'}</span></td>
        <td class="num">${counts[p.id] || 0}</td>
        <td class="num">${actions}</td></tr>`;
    }).join('');
    return `<div class="table-wrap"><table class="table">
      <thead><tr><th>Name</th><th>Email</th><th>Status</th><th class="num">Attempts</th><th></th></tr></thead>
      <tbody>${rows || '<tr><td colspan="6" class="muted">No users match.</td></tr>'}</tbody></table></div>
      <p class="muted small">To delete an account completely, or to send someone a password-reset email, use the Supabase dashboard: Authentication → Users.</p>`;
  }

  // SEVERAL EXAMS PER SIMULATOR: Exam 1 is the file itself, Exam 2, 3 … are in "moreExams" (see js/exam-format.js).
  const qCount = (d) => (d && Array.isArray(d.questions) ? d.questions.length : 0);
  const stripMore = (def) => { const d = Object.assign({}, def); delete d.moreExams; return d; };
  // [{ no, key, def }] for one simulator row, in the order students see them
  function papersOf(r) {
    const def = r && r.definition && typeof r.definition === 'object' && !Array.isArray(r.definition) ? r.definition : null;
    const out = [];
    if (qCount(def)) out.push({ no: 1, key: 1, def: stripMore(def) });
    window.ExamFormat.moreExams(def).forEach((m) => out.push({ no: out.length + 1, key: m.key, def: m.exam }));
    return out;
  }
  const UPLOAD_ACCEPT = '.json,.xlsx,application/json,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet';
  const uploadBtn = (id, primary) => `<label class="btn btn--small ${primary ? 'btn--primary' : 'btn--secondary'} file-btn">Upload exams<input type="file" accept="${UPLOAD_ACCEPT}" multiple hidden data-upload-for="${h(id)}"></label>`;

  function examsTable() {
    const isAdmin = AUTH.isAdmin();
    if (examsMissing) {
      return `<div class="notice notice--error"><strong>The exams table is not set up yet.</strong>
        Run <code>supabase/setup-exams.sql</code> in the Supabase SQL Editor, then click Refresh.<br><span class="small">${h(examsMissing)}</span></div>`;
    }
    const q = filter.toLowerCase();
    const counts = {};
    attempts.forEach((a) => { const k = window.ExamFormat.simIdOf(a.exam_id); counts[k] = (counts[k] || 0) + 1; });
    const cats = [...new Set(examRows.map((r) => r.category).filter(Boolean))].sort();
    const statusOk = (r) => !statusFilter || (statusFilter === 'published' ? r.published : statusFilter === 'hidden' ? !r.published : !r.shopify_sku);
    const shown = examRows.filter((r) => (!q || `${r.title} ${r.category} ${r.id} ${r.level} ${r.shopify_sku || ''}`.toLowerCase().includes(q))
      && (!catFilter || r.category === catFilter) && statusOk(r));
    const cols = 5;
    const panelInTable = !!manageId && shown.some((r) => r.id === manageId);
    const box = notice ? `<div class="notice notice--${notice.kind}" role="status"><strong>${h(notice.title)}</strong> ${h(notice.text)}
      <button type="button" class="link-btn" data-action="notice-close">Close</button></div>` : '';
    const rows = shown.map((r) => {
      const papers = papersOf(r);
      const total = papers.reduce((n, x) => n + qCount(x.def), 0);
      const open = manageId === r.id;
      const actions = `<div class="btn-row">
          ${isAdmin ? uploadBtn(r.id, !papers.length) : ''}
          ${isAdmin ? `<button class="btn btn--small ${r.published ? 'btn--secondary' : 'btn--primary'}" data-action="exam-publish" data-id="${h(r.id)}">${r.published ? 'Hide' : 'Publish'}</button>` : ''}
          <button class="btn btn--small btn--secondary${open ? ' is-on' : ''}" data-action="manage" data-id="${h(r.id)}" aria-expanded="${open}">Manage</button>
        </div>`;
      return `<tr id="exam-row-${h(r.id)}" class="exam-row${open ? ' is-open' : ''}${highlightId === r.id ? ' is-new' : ''}">
        <td class="exam-cell" data-label="Simulator"><strong>${h(r.title)}</strong>
          <span class="exam-cell__meta">${h(r.category)}${simMissing ? '' : ` · ${r.shopify_sku ? `<span class="sku">${h(r.shopify_sku)}</span>` : '<span class="sku sku--missing">No SKU yet</span>'}`}</span>
          <span class="muted small">id: ${h(r.id)}</span></td>
        <td data-label="Exams">${papers.length ? `<strong>${papers.length} exam${papers.length === 1 ? '' : 's'}</strong><br><span class="muted small">${total} questions</span>` : '<span class="sku--missing small">No exams yet</span>'}</td>
        <td data-label="Students">${simMissing ? '' : `${activeAccess(r.id)} with access<br>`}<span class="muted small">${counts[r.id] || 0} attempts</span></td>
        <td data-label="Status"><span class="result-tag ${r.published ? 'is-pass' : 'is-fail'}">${r.published ? 'Published' : 'Hidden'}</span><br><span class="muted small" title="${h(fmtDate(r.updated_at))}">${h(fmtDay(r.updated_at))}</span></td>
        <td class="exam-actions" data-label="Actions">${actions}</td></tr>${open ? `
        <tr class="row-panel"><td colspan="${cols}">${box}${manageHtml(r)}</td></tr>` : ''}`;
    }).join('');
    const opt = (v, label, cur) => `<option value="${h(v)}" ${cur === v ? 'selected' : ''}>${h(label)}</option>`;
    const filters = examRows.length ? `<div class="exam-filters">
        <label>Category <select data-action="exam-cat" aria-label="Filter by category">${opt('', 'All categories', catFilter)}${cats.map((c) => opt(c, c, catFilter)).join('')}</select></label>
        <label>Status <select data-action="exam-status" aria-label="Filter by status">${opt('', 'All', statusFilter)}${opt('published', 'Published', statusFilter)}${opt('hidden', 'Hidden', statusFilter)}${simMissing ? '' : opt('nosku', 'No SKU yet', statusFilter)}</select></label>
        <span class="muted small">Showing ${shown.length} of ${examRows.length}</span>
        ${catFilter || statusFilter || filter ? '<button type="button" class="link-btn" data-action="exam-filters-clear">Clear filters</button>' : ''}
      </div>` : '';
    const setupNote = simMissing ? `<div class="notice notice--error"><strong>Exam simulator settings are not set up yet.</strong>
        Run <code>supabase/setup-exam-simulators.sql</code> in the Supabase SQL Editor, then click Refresh.</div>` : '';
    return `${panelInTable ? '' : box}${setupNote}${filters}<div class="table-wrap table-wrap--exams"><table class="table table--exams">
      <thead><tr><th>Simulator</th><th>Exams</th><th>Students</th><th>Status</th><th>Actions</th></tr></thead>
      <tbody>${rows || `<tr><td colspan="${cols}" class="muted">${examRows.length ? 'No simulators match.' : 'No simulators yet.'}</td></tr>`}</tbody></table></div>
      <p class="muted small admin-note"><strong>Upload exams</strong>: pick one or more exam files (JSON or Excel) for that simulator. They are added after its last exam, in file-name order, as Exam 1, Exam 2 … One SKU opens all of them.
      ${isAdmin ? `<label class="link-btn file-btn">New simulator from a file<input type="file" accept="${UPLOAD_ACCEPT}" id="exam-file" hidden></label> ·` : ''}
      <a class="link-btn" href="samples/exam-template.xlsx" download="exam-template.xlsx">Excel template</a> · <button class="link-btn" data-action="template">JSON template</button></p>`;
  }

  // Manage panel under a simulator row: its exams, settings and buyers' access.
  function manageHtml(r) {
    const canEdit = AUTH.isAdmin() && !simMissing;
    if (manageTab !== 'exams' && !canEdit) manageTab = 'exams';
    if (manageTab === 'settings' && (!settingsForm || settingsForm.id !== r.id)) settingsForm = formFor(r);
    if (manageTab === 'access') accessFor = r.id;
    const tabs = [['exams', 'Exams']].concat(canEdit ? [['settings', 'Settings'], ['access', 'Access']] : []);
    const seg = `<div class="segmented segmented--small" role="tablist" aria-label="Manage ${h(r.title)}">${tabs.map(([k, l]) =>
      `<button type="button" role="tab" data-action="manage-tab" data-tab="${k}" class="${manageTab === k ? 'is-on' : ''}" aria-selected="${manageTab === k}">${l}</button>`).join('')}</div>`;
    const body = manageTab === 'settings' ? settingsHtml() : manageTab === 'access' ? accessHtml() : papersHtml(r);
    return `<div class="manage"><div class="manage__bar">${seg}<button type="button" class="link-btn" data-action="sim-close">Close</button></div>${body}</div>`;
  }

  function papersHtml(r) {
    const isAdmin = AUTH.isAdmin();
    const papers = papersOf(r);
    const rows = papers.map((x) => {
      let info;
      try {
        const ex = window.ExamFormat.normalize(Object.assign({}, x.def, { id: r.id, title: x.def.title || r.title }));
        info = `${ex.questions.length} questions · ${ex.durationMinutes} min · ${window.ExamFormat.typeSummary(ex)}`;
      } catch (e) { info = `File has errors: ${e.message}`; }
      return `<tr><td class="paper-no"><strong>Exam ${x.no}</strong></td><td class="muted small paper-info">${h(info)}</td>
        <td class="num admin-actions"><div class="btn-row btn-row--end">
          ${isAdmin ? `<label class="btn btn--small btn--secondary file-btn">Replace<input type="file" accept="${UPLOAD_ACCEPT}" hidden data-replace-for="${h(r.id)}" data-key="${x.key}"></label>` : ''}
          <button class="btn btn--small btn--secondary" data-action="paper-download" data-id="${h(r.id)}" data-key="${x.key}">Download</button>
          ${isAdmin && x.no > 1 ? `<button class="btn btn--small btn--ghost btn--delete" data-action="paper-remove" data-id="${h(r.id)}" data-key="${x.key}">Remove</button>` : ''}
        </div></td></tr>`;
    }).join('');
    return `<section class="card form-card" aria-label="Exams">
      <h2 class="card__title">Exams: ${h(r.title)}</h2>
      <p class="muted small">Buyers of ${r.shopify_sku ? h(r.shopify_sku) : 'this simulator'} get every exam below. Students see them as Exam 1, Exam 2 … in this order.</p>
      <div class="table-wrap"><table class="table table--papers"><tbody>${rows || '<tr><td class="muted">No exams yet. Click Upload exams and pick the exam files.</td></tr>'}</tbody></table></div>
      <div class="card__actions card__actions--start">
        ${isAdmin ? uploadBtn(r.id, true) : ''}
        ${papers.length ? `<button class="btn btn--small btn--secondary" data-action="exam-download" data-id="${h(r.id)}">Download all (backup)</button>` : ''}
        ${isAdmin ? `<button class="btn btn--small btn--ghost btn--delete" data-action="exam-delete" data-id="${h(r.id)}">Delete simulator</button>` : ''}
      </div></section>`;
  }

  // After Settings or Access opens, bring that exam's row and panel into view (only scrolls when needed).
  function revealPanel(id) {
    requestAnimationFrame(() => {
      const row = document.getElementById(`exam-row-${id}`);
      const panel = document.querySelector('.row-panel') || document.querySelector('.form-card');
      const target = row || panel;
      if (!target) return;
      const top = target.getBoundingClientRect().top;
      const bottom = panel ? panel.getBoundingClientRect().bottom : top;
      if (top < 60 || bottom > window.innerHeight) target.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
  }

  // ================================================================ EXAM SIMULATORS: settings, access, orders
  const activeAccess = (examId) => access.filter((a) => a.exam_id === examId && isActive(a)).length;
  const examTitle = (id) => (examRows.find((r) => r.id === id) || { title: id }).title;
  const jsonVal = (r, key) => { try { return r.definition && r.definition[key] != null ? r.definition[key] : ''; } catch (e) { return ''; } };

  function settingsHtml() {
    const f = settingsForm;
    const opt = (v, label, cur) => `<option value="${v}" ${String(cur) === v ? 'selected' : ''}>${label}</option>`;
    return `<section class="card form-card" aria-label="Exam settings">
      <h2 class="card__title">Settings: ${h(f.title)}</h2>
      <p class="muted small">Empty duration or pass mark = the value in each exam file (Exam 1: ${h(jsonVal(f.row, 'durationMinutes') || '–')} min, ${h(jsonVal(f.row, 'passingScore') || '–')}%). A value here applies to every exam of this simulator.</p>
      <div class="form-grid form-grid--2">
        <label class="field"><span>Certification name (shown on the card)</span><input id="sf-cert" maxlength="160" value="${h(f.certification)}" placeholder="Project Management Professional (PMP)®"></label>
        <label class="field"><span>Duration (minutes)</span><input id="sf-dur" type="number" min="1" max="1440" value="${h(f.duration_minutes)}" placeholder="${h(jsonVal(f.row, 'durationMinutes'))}"></label>
        <label class="field"><span>Passing score (%)</span><input id="sf-pass" type="number" min="1" max="100" value="${h(f.passing_score)}" placeholder="${h(jsonVal(f.row, 'passingScore'))}"></label>
        <label class="field"><span>Access period (days)</span><input id="sf-days" type="number" min="1" max="3650" value="${h(f.access_days)}"></label>
        <label class="field"><span>Mode</span><select id="sf-mode">${opt('', 'As in the file', f.mode || '')}${opt('exam', 'Exam simulation', f.mode || '')}${opt('practice', 'Practice (explanation after each answer)', f.mode || '')}</select></label>
        <label class="field"><span>Shopify SKU (must end in -SIM)</span><input id="sf-sku" maxlength="64" value="${h(f.shopify_sku)}" placeholder="PMP-SIM"></label>
        <label class="field field--wide"><span>Shopify product link (for Renew access)</span><input id="sf-shop" value="${h(f.shop_url)}" placeholder="https://teamacademy.qa/products/pmp-exam-simulator"></label>
      </div>
      <div class="card__actions card__actions--start">
        <button class="btn btn--small btn--primary" data-action="sim-save">Save settings</button>
        <button class="btn btn--small btn--secondary" data-action="sim-close">Cancel</button>
      </div></section>`;
  }

  function sourceCell(a) {
    if (a.source === 'shopify') return `<span class="pill">Shopify order</span>${a.order_ref ? `<br><span class="muted small">order ${h(a.order_ref)}</span>` : ''}`;
    if (a.source === 'offline') return `<span class="pill pill--offline">Offline payment</span>${a.payment_ref ? `<br><span class="muted small">${h(a.payment_ref)}</span>` : ''}`;
    return '<span class="muted">Given by admin</span>';
  }
  function accessHtml() {
    const row = examRows.find((r) => r.id === accessFor);
    if (!row) return '';
    const days = row.access_days || 90;
    const list = access.filter((a) => a.exam_id === accessFor);
    const rows = list.map((a) => `<tr>
        <td>${h(a.email)}</td>
        <td>${sourceCell(a)}</td>
        <td>${h(fmtDay(a.starts_at))}</td>
        <td>${h(fmtDay(a.expires_at))}</td>
        <td><span class="result-tag ${isActive(a) ? 'is-pass' : 'is-fail'}">${isActive(a) ? 'Active' : 'Ended'}</span></td>
        <td class="num admin-actions"><button class="btn btn--small btn--secondary" data-action="sim-renew" data-email="${h(a.email)}" title="Offline payment: adds ${days} days">Renew</button>
          <button class="btn btn--small btn--ghost" data-action="sim-remove" data-email="${h(a.email)}">Remove</button></td></tr>`).join('');
    return `<section class="card form-card" aria-label="Exam access">
      <h2 class="card__title">Access: ${h(row.title)}</h2>
      <p class="muted small">Shopify buyers get access automatically. For a student who paid offline (cash, bank transfer or invoice), give access here by email, one per line.
        It works before the student registers. Renewing adds the days to the current end date.</p>
      <div class="form-grid form-grid--2">
        <label class="field field--wide"><span>Emails</span><textarea id="ga-emails" rows="3" placeholder="student@example.com">${h(grantDraft.emails)}</textarea></label>
        <label class="field"><span>Days (empty = ${days})</span><input id="ga-days" type="number" min="1" max="3650" value="${h(grantDraft.days)}"></label>
        <label class="field"><span>Payment reference (receipt, invoice or transfer no.)</span><input id="ga-ref" maxlength="120" value="${h(grantDraft.ref)}" placeholder="e.g. INV-2026-118"></label>
      </div>
      <div class="card__actions card__actions--start">
        <button class="btn btn--small btn--primary" data-action="sim-grant">Give access (offline payment)</button>
        <button class="btn btn--small btn--secondary" data-action="sim-close">Close</button>
      </div>
      <div class="table-wrap"><table class="table">
        <thead><tr><th>Email</th><th>Source</th><th>From</th><th>Until</th><th>Status</th><th></th></tr></thead>
        <tbody>${rows || '<tr><td colspan="6" class="muted">Nobody has access yet.</td></tr>'}</tbody></table></div></section>`;
  }

  function ordersTab() {
    if (simMissing) return `<div class="notice notice--error"><strong>Orders are not set up yet.</strong> Run <code>supabase/setup-exam-simulators.sql</code> in the Supabase SQL Editor, then click Refresh.</div>`;
    const q = filter.toLowerCase();
    const label = { granted: ['is-pass', 'Access given'], unknown_sku: ['is-fail', 'Unknown SKU'], no_email: ['is-fail', 'No email'], cancelled: ['is-fail', 'Cancelled'], received: ['is-fail', 'Received'] };
    const rows = orders.filter((o) => !q || `${o.order_name} ${o.email} ${JSON.stringify(o.items)}`.toLowerCase().includes(q)).map((o) => {
      const [cls, text] = label[o.status] || ['', o.status];
      const items = (o.items || []).map((i) => `${h(i.sku)}${i.title ? ` <span class="muted">(${h(i.title)})</span>` : ''}`).join('<br>');
      return `<tr><td>${h(fmtDate(o.received_at))}</td><td>${h(o.order_name || o.order_id)}</td><td>${h(o.email || '')}</td><td class="small">${items}</td>
        <td><span class="result-tag ${cls}">${h(text)}</span>${o.detail ? `<br><span class="muted small">${h(o.detail)}</span>` : ''}</td>
        <td class="num">${['unknown_sku', 'no_email', 'received'].includes(o.status) ? `<button class="btn btn--small btn--secondary" data-action="order-retry" data-id="${h(o.order_id)}">Retry</button>` : ''}</td></tr>`;
    }).join('');
    const box = notice ? `<div class="notice notice--${notice.kind}" role="status"><strong>${h(notice.title)}</strong> ${h(notice.text)}
      <button type="button" class="link-btn" data-action="notice-close">Close</button></div>` : '';
    return `${box}<div class="table-wrap"><table class="table">
      <thead><tr><th>Received</th><th>Order</th><th>Email</th><th>Exam simulator items</th><th>Result</th><th></th></tr></thead>
      <tbody>${rows || '<tr><td colspan="6" class="muted">No exam-simulator orders yet. They appear here when Shopify sends a paid order with a -SIM product.</td></tr>'}</tbody></table></div>
      <p class="muted small">Only orders that contain an Exam Simulator product (SKU ending in -SIM) are recorded. For "Unknown SKU", set the SKU on the exam's Settings, then press Retry.</p>`;
  }

  function formFor(r) {
    return { id: r.id, title: r.title, row: r, certification: r.certification || '',
      duration_minutes: r.duration_minutes || '', passing_score: r.passing_score || '',
      access_days: r.access_days || 90, mode: r.mode || '', shopify_sku: r.shopify_sku || '', shop_url: r.shop_url || '' };
  }

  async function saveSettings() {
    const v = (id) => (document.getElementById(id) || { value: '' }).value.trim();
    const num = (id) => (v(id) === '' ? null : Number(v(id)));
    const httpsOk = (u) => !u || /^https:\/\/[^\s"'<>`\\]+$/i.test(u);
    const f = { certification: v('sf-cert') || null, duration_minutes: num('sf-dur'), passing_score: num('sf-pass'),
      access_days: num('sf-days') || 90, mode: v('sf-mode') || null,
      shopify_sku: v('sf-sku') ? v('sf-sku').toUpperCase() : null, shop_url: v('sf-shop') || null };
    Object.assign(settingsForm, f);
    const bad = !httpsOk(f.shop_url) ? 'The Shopify product link must start with https://.'
      : f.shopify_sku && !/^[A-Z0-9._-]{1,60}-SIM$/.test(f.shopify_sku) ? 'The SKU may use letters, numbers, dots, dashes and underscores, and must end in -SIM (for example PMP-SIM).'
      : f.duration_minutes != null && !(f.duration_minutes >= 1 && f.duration_minutes <= 1440) ? 'Duration must be from 1 to 1440 minutes.'
      : f.passing_score != null && !(f.passing_score >= 1 && f.passing_score <= 100) ? 'Passing score must be from 1 to 100.'
      : !(f.access_days >= 1 && f.access_days <= 3650) ? 'Access period must be from 1 to 3650 days.' : '';
    if (bad) { notice = { kind: 'error', title: 'Settings not saved:', text: bad }; return render(); }
    const { error } = await AUTH.client.from('exams').update(f).eq('id', settingsForm.id);
    if (error) {
      const dup = /exams_sku_unique|duplicate key/i.test(error.message);
      notice = { kind: 'error', title: 'Settings not saved:', text: dup ? `Another exam already uses the SKU ${f.shopify_sku}.` : error.message };
      return render();
    }
    toast('Settings saved.'); settingsForm = null; notice = null; await refresh();
  }

  async function removeAccess(email) {
    if (!confirm(`Remove ${email}'s access to ${examTitle(accessFor)}?`)) return;
    const { error } = await AUTH.client.rpc('admin_remove_exam_access', { p_exam_id: accessFor, p_email: email });
    if (error) { notice = { kind: 'error', title: 'Not removed:', text: error.message }; return render(); }
    toast('Access removed.'); await refresh();
  }

  // Offline payment: give or renew access to the open exam for a list of emails.
  async function grantAccess(emailsText, days, ref, quiet) {
    const parts = String(emailsText || '').split(/[\s,;]+/).map((x) => x.trim().toLowerCase()).filter(Boolean);
    const valid = [...new Set(parts.filter((x) => EMAIL_RE.test(x)))];
    const invalid = parts.filter((x) => !EMAIL_RE.test(x));
    if (!valid.length) { notice = { kind: 'error', title: 'No email addresses found.', text: invalid.length ? `Not email addresses: ${invalid.join(', ')}` : 'Paste one email per line.' }; return render(); }
    const d = days === '' || days == null ? null : Number(days);
    if (d !== null && !(d >= 1 && d <= 3650)) { notice = { kind: 'error', title: 'Days must be from 1 to 3650.', text: '' }; return render(); }
    if (quiet && !confirm(`Renew ${valid[0]}'s access to ${examTitle(accessFor)} for an offline payment?`)) return;
    const { data, error } = await AUTH.client.rpc('admin_grant_offline', { p_exam_id: accessFor, p_emails: valid, p_days: d, p_payment_ref: ref || null });
    if (error) { notice = { kind: 'error', title: 'Access not given:', text: error.message }; return render(); }
    const r = (data && data[0]) || { added: 0, renewed: 0 };
    if (!quiet) grantDraft = { emails: '', days: '', ref: '' };
    toast(`${r.added} added, ${r.renewed} renewed${invalid.length ? ` · skipped: ${invalid.join(', ')}` : ''}.`);
    notice = null; await refresh();
  }

  async function retryOrder(id) {
    const { data, error } = await AUTH.client.rpc('admin_retry_order', { p_order_id: id });
    if (error) { notice = { kind: 'error', title: 'Retry failed:', text: error.message }; return render(); }
    toast(data === 'granted' ? 'Access given.' : `Result: ${data}`); await refresh();
  }

  function filteredAttempts() {
    const people = byId(); const q = filter.toLowerCase();
    return attempts.filter((a) => {
      const p = people[a.user_id] || {};
      return !q || `${p.full_name} ${p.email} ${a.exam_title} ${a.exam_id}`.toLowerCase().includes(q);
    });
  }

  function resultsTable() {
    const people = byId();
    const rows = filteredAttempts().map((a) => {
      const p = people[a.user_id] || {};
      return `<tr><td>${h(fmtDay(a.created_at))}</td><td>${h(p.full_name)}</td><td>${h(p.email)}</td>
        <td class="cell-wrap" style="min-width:150px">${h(a.exam_title || a.exam_id)}</td><td>${a.mode === 'practice' ? 'Practice' : 'Exam'}</td>
        <td class="num">${a.percent}%</td>
        <td>${noPassMark(a) ? '<span class="muted">–</span>' : `<span class="result-tag ${a.passed ? 'is-pass' : 'is-fail'}">${a.passed ? 'Pass' : 'Fail'}</span>`}</td>
        <td class="num">${h(fmtClock(a.time_used_seconds))}${a.time_up ? ' (time up)' : ''}</td>
        <td class="num">${h(fmtClock(avgPerQ(a)))}</td></tr>`;
    }).join('');
    return `<div class="table-wrap"><table class="table">
      <thead><tr><th>Date</th><th>Name</th><th>Email</th><th>Exam</th><th>Mode</th><th class="num">Score</th><th>Result</th><th class="num">Total<br>time</th><th class="num">Avg /<br>question</th></tr></thead>
      <tbody>${rows || '<tr><td colspan="9" class="muted">No results yet.</td></tr>'}</tbody></table></div>`;
  }

  function render() {
    const keepFocus = document.activeElement && document.activeElement.id === 'admin-search';
    $app.innerHTML = `${header()}
      <main class="page page--admin">
        <section><h1>Admin</h1></section>
        ${stats()}
        <section class="card">
          <div class="admin-bar">
            <div class="segmented" role="tablist">
              <button type="button" role="tab" data-action="tab" data-tab="users" class="${tab === 'users' ? 'is-on' : ''}">Users (${profiles.length})</button>
              <button type="button" role="tab" data-action="tab" data-tab="results" class="${tab === 'results' ? 'is-on' : ''}">Results (${attempts.length})</button>
              <button type="button" role="tab" data-action="tab" data-tab="exams" class="${tab === 'exams' ? 'is-on' : ''}">Exam Simulators (${examRows.length})</button>
              <button type="button" role="tab" data-action="tab" data-tab="orders" class="${tab === 'orders' ? 'is-on' : ''}">Orders (${orders.length})</button>
            </div>
            <input id="admin-search" class="admin-search" type="search" placeholder="${tab === 'exams' ? 'Search title, category, id or SKU' : tab === 'orders' ? 'Search order, email or SKU' : 'Search name, email or exam'}" value="${h(filter)}" aria-label="Search">
            <button class="btn btn--small btn--secondary" data-action="refresh">Refresh</button>
            ${tab === 'results' ? '<button class="btn btn--small btn--primary" data-action="csv">Export CSV</button>' : ''}
          </div>
          ${tab === 'users' ? usersTable() : tab === 'results' ? resultsTable() : tab === 'orders' ? ordersTab() : examsTable()}
        </section>
      </main>`;
    const s = document.getElementById('admin-search');
    s.addEventListener('input', () => { filter = s.value; render(); });
    if (keepFocus) { s.focus(); s.setSelectionRange(s.value.length, s.value.length); }
    const ef = document.getElementById('exam-file');
    if (ef) ef.addEventListener('change', () => { const f = ef.files && ef.files[0]; ef.value = ''; if (f) uploadExam(f); });
    const ge = document.getElementById('ga-emails'); if (ge) ge.addEventListener('input', () => { grantDraft.emails = ge.value; });
    const gd = document.getElementById('ga-days'); if (gd) gd.addEventListener('input', () => { grantDraft.days = gd.value; });
    const gr = document.getElementById('ga-ref'); if (gr) gr.addEventListener('input', () => { grantDraft.ref = gr.value; });
    document.title = `Admin – ${APP_NAME}`;
  }

  function downloadCsv() {
    const people = byId();
    const cols = ['date', 'name', 'email', 'exam_id', 'exam_title', 'mode', 'percent', 'correct', 'total_questions', 'passed', 'time_used_minutes', 'time_up', 'total_time', 'avg_time_per_question'];
    const esc = (v) => { const s = v == null ? '' : String(v); return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s; };
    const lines = [cols.join(',')].concat(filteredAttempts().map((a) => {
      const p = people[a.user_id] || {};
      return [a.created_at, p.full_name, p.email, a.exam_id, a.exam_title, a.mode, a.percent, a.correct, a.total_questions,
        noPassMark(a) ? '' : a.passed, a.time_used_seconds == null ? '' : Math.round(a.time_used_seconds / 60), a.time_up,
        fmtClock(a.time_used_seconds), fmtClock(avgPerQ(a))].map(esc).join(',');
    }));
    const blob = new Blob(['﻿' + lines.join('\n')], { type: 'text/csv;charset=utf-8' });
    const link = document.createElement('a');
    link.href = URL.createObjectURL(blob);
    link.download = `examsim-results-${new Date().toISOString().slice(0, 10)}.csv`;
    document.body.appendChild(link); link.click(); link.remove();
    setTimeout(() => URL.revokeObjectURL(link.href), 1000);
  }

  async function updateUser(id, changes) {
    const { error } = await AUTH.client.rpc('admin_update_user', Object.assign({ target_id: id }, changes));
    if (error) { toast(error.message); return; }
    const p = profiles.find((x) => x.id === id);
    if (p) { if (changes.new_role) p.role = changes.new_role; if (changes.new_active != null) p.is_active = changes.new_active; }
    toast('Saved.');
    render();
  }

  function saveFile(name, text, type) {
    const blob = new Blob([text], { type });
    const link = document.createElement('a');
    link.href = URL.createObjectURL(blob); link.download = name;
    document.body.appendChild(link); link.click(); link.remove();
    setTimeout(() => URL.revokeObjectURL(link.href), 1000);
  }

  // Read one exam file (JSON or Excel). Throws an Error with a message an admin can act on.
  async function readExamFile(file) {
    if (/\.(xlsx|xlsm|xls|csv)$/i.test(file.name)) {
      if (!/\.xlsx$/i.test(file.name)) throw new Error(`"${file.name}" is not an .xlsx workbook. In Excel, use File → Save As → Excel Workbook (.xlsx), then upload that file.`);
      try { return await window.XlsxImport.fromFile(file); } catch (e) { throw new Error(`Please fix "${file.name}" and upload it again: ${e.message}`); }
    }
    try { return JSON.parse(await file.text()); } catch (e) {
      throw new Error(`"${file.name}" is not valid JSON: ${e.message}. Check for a missing comma, quote or bracket near that position.`);
    }
  }
  const showError = (simId, title, text) => { notice = { kind: 'error', title, text }; if (simId) { manageId = simId; manageTab = 'exams'; } tab = 'exams'; render(); };

  // UPLOAD EXAMS: the files become the simulator's next exams (Exam 1 first if it has none yet), in file-name order.
  // With replaceKey, one file replaces that exam and keeps its number, so students' results for it stay with it.
  async function uploadExams(simId, files, replaceKey) {
    const r = examRows.find((x) => x.id === simId); if (!r) return;
    if (replaceKey && files.length !== 1) return showError(simId, 'Pick one file', 'to replace an exam.');
    const sorted = files.slice().sort((a, b) => a.name.localeCompare(b.name, undefined, { numeric: true, sensitivity: 'base' }));
    const items = [];
    for (const f of sorted) {
      let def;
      try { def = await readExamFile(f); } catch (e) { return showError(simId, 'Nothing was saved.', e.message); }
      if (!def || typeof def !== 'object' || Array.isArray(def)) return showError(simId, 'Nothing was saved.', `"${f.name}" does not contain an exam object { ... }.`);
      // A "Download all (backup)" file holds several exams: take each of them.
      const parts = [stripMore(def)].concat(window.ExamFormat.moreExams(def).map((m) => m.exam));
      for (let i = 0; i < parts.length; i++) {
        const d = parts[i];
        try {
          const ex = window.ExamFormat.normalize(Object.assign({}, d, { id: d.id || r.id, title: d.title || r.title }));
          items.push({ name: parts.length > 1 ? `${f.name} (exam ${i + 1} in the file)` : f.name, def: d, n: ex.questions.length });
        } catch (e) { return showError(simId, 'Nothing was saved.', `Please fix "${f.name}"${parts.length > 1 ? ` (exam ${i + 1} in the file)` : ''}: ${e.message}`); }
      }
    }
    if (replaceKey && items.length !== 1) return showError(simId, 'Pick a file with one exam', 'to replace an exam.');
    const papers = papersOf(r);
    let first = papers.length && papers[0].key === 1 ? papers[0].def : null;
    let more = window.ExamFormat.moreExams(r.definition);
    let nextKey = Math.max(1, ...more.map((m) => m.key)) + 1;
    const plan = [];
    if (replaceKey) {
      const no = (papers.find((x) => x.key === replaceKey) || { no: '?' }).no;
      if (replaceKey === 1) first = items[0].def;
      else more = more.map((m) => (m.key === replaceKey ? { key: m.key, exam: items[0].def } : m));
      plan.push(`${items[0].name} → replaces Exam ${no} (${items[0].n} questions). Students keep their results for Exam ${no}.`);
    } else {
      items.forEach((it) => {
        if (!first) { first = it.def; plan.push(`${it.name} → Exam 1 (${it.n} questions)`); return; }
        more.push({ key: nextKey++, exam: it.def });
        plan.push(`${it.name} → Exam ${1 + more.length} (${it.n} questions)`);
      });
    }
    const count = 1 + more.length;
    const ok = confirm(`${r.title}${r.shopify_sku ? ` (${r.shopify_sku})` : ''}\n\n${plan.join('\n')}\n\nAfter this it has ${count} exam${count === 1 ? '' : 's'}. Everyone who buys it gets all of them.${r.published ? '' : '\nIt stays hidden until you click Publish.'}`);
    if (!ok) return;
    const def = Object.assign({}, first, { id: r.id });
    if (more.length) def.moreExams = more.map((m) => ({ key: m.key, exam: m.exam })); else delete def.moreExams;
    const total = qCount(first) + more.reduce((n, m) => n + qCount(m.exam), 0);
    const changes = { definition: def, question_count: total, updated_at: new Date().toISOString(), updated_by: AUTH.user.id };
    if (!papers.length || replaceKey === 1) {   // a new Exam 1: its title (and category/level if the simulator has none)
      const ex1 = window.ExamFormat.normalize(def);
      changes.title = ex1.title;
      if (!r.category) changes.category = ex1.category;
      if (!r.level && ex1.level) changes.level = ex1.level;
    }
    const { error } = await AUTH.client.from('exams').update(changes).eq('id', r.id);
    if (error) return showError(simId, 'Upload failed:', error.message);
    settingsForm = null; accessFor = null; manageId = r.id; manageTab = 'exams'; highlightId = r.id; tab = 'exams';
    notice = { kind: 'ok', title: 'Saved.', text: `${changes.title || r.title} now has ${count} exam${count === 1 ? '' : 's'} (${total} questions).${r.published ? '' : ' Try it on the student site, then click Publish.'}` };
    await refresh();
  }

  async function removePaper(simId, key) {
    const r = examRows.find((x) => x.id === simId); if (!r || key === 1) return;
    const x = papersOf(r).find((p) => p.key === key); if (!x) return;
    if (!confirm(`Remove Exam ${x.no} from ${r.title}?\n\nStudents' past results stay. The exams after it move up one number. Download it first if you may need it again.`)) return;
    const more = window.ExamFormat.moreExams(r.definition).filter((m) => m.key !== key);
    const def = Object.assign({}, r.definition);
    if (more.length) def.moreExams = more; else delete def.moreExams;
    const total = qCount(def) + more.reduce((n, m) => n + qCount(m.exam), 0);
    const { error } = await AUTH.client.from('exams').update({ definition: def, question_count: total, updated_at: new Date().toISOString(), updated_by: AUTH.user.id }).eq('id', r.id);
    if (error) return showError(simId, 'Not removed:', error.message);
    notice = { kind: 'ok', title: `Exam ${x.no} removed.`, text: `${r.title} now has ${1 + more.length} exam${more.length ? 's' : ''}.` };
    await refresh();
  }

  // NEW SIMULATOR from a file (rare: placeholders are normally made in Supabase with their SKU).
  // An existing simulator is never replaced from here: use Upload exams on its row.
  async function uploadExam(file) {
    let def; let ex;
    try { def = await readExamFile(file); ex = window.ExamFormat.normalize(def); } catch (e) { return showError(null, 'Nothing was saved.', e.message); }
    const existing = examRows.find((r) => r.id === ex.id);
    if (existing) return showError(existing.id, `"${existing.title}" already exists (id ${ex.id}).`, 'To add or replace its exams, use Upload exams or Replace on its row. Nothing was saved.');
    if (!confirm(`Create a new simulator "${ex.title}" (${ex.questions.length} questions) in "${ex.category}"?\n\nIt has no SKU yet and stays hidden until you click Publish.`)) return;
    const row = { id: ex.id, title: ex.title, category: ex.category, level: ex.level || null, question_count: ex.questions.length,
      definition: def, published: false, updated_at: new Date().toISOString(), updated_by: AUTH.user.id };
    const { error } = await AUTH.client.from('exams').insert(row);
    if (error) return showError(null, 'Upload failed:', error.message);
    settingsForm = null; accessFor = null; manageId = ex.id; manageTab = 'settings'; highlightId = ex.id; tab = 'exams';
    notice = { kind: 'ok', title: 'Simulator created (hidden).', text: 'Add its Shopify SKU and product link in Settings.' };
    await refresh();
  }

  async function setPublished(id, value) {
    const { error } = await AUTH.client.from('exams').update({ published: value, updated_at: new Date().toISOString(), updated_by: AUTH.user.id }).eq('id', id);
    if (error) { toast(error.message); return; }
    const r = examRows.find((x) => x.id === id); if (r) r.published = value;
    toast(value ? 'Published: students can see it now.' : 'Hidden from students.');
    render();
  }

  async function deleteExam(id) {
    const r = examRows.find((x) => x.id === id);
    if (!r || !confirm(`Delete the whole simulator "${r.title}"${r.shopify_sku ? ` (${r.shopify_sku})` : ''} with all its exams?\n\nBuyers lose access and new Shopify orders for its SKU will not work. Students' past results stay. Download all (backup) first if you may need it again.`)) return;
    const { error } = await AUTH.client.from('exams').delete().eq('id', id);
    if (error) { toast(error.message); return; }
    examRows = examRows.filter((x) => x.id !== id);
    if (manageId === id) { manageId = null; settingsForm = null; accessFor = null; }
    toast('Deleted.');
    render();
  }

  async function refresh() {
    try { await load(); render(); } catch (e) { toast('Could not load: ' + (e.message || e)); }
  }

  document.addEventListener('click', (e) => {
    const el = e.target.closest('[data-action]');
    if (!el || el.disabled || el.tagName === 'SELECT') return;
    const a = el.dataset.action;
    if (a === 'tab') { if (tab !== el.dataset.tab) notice = null; tab = el.dataset.tab; render(); }
    if (a === 'refresh') refresh();
    if (a === 'csv') downloadCsv();
    if (a === 'template') saveFile('examsim-template.json', JSON.stringify(window.ExamFormat.template(), null, 2), 'application/json');
    if (a === 'notice-close') { notice = null; render(); }
    if (a === 'exam-publish') { const r = examRows.find((x) => x.id === el.dataset.id); if (r) setPublished(r.id, !r.published); }
    if (a === 'exam-download') { const r = examRows.find((x) => x.id === el.dataset.id); if (r) saveFile(`${r.id}.json`, JSON.stringify(r.definition, null, 2), 'application/json'); }
    if (a === 'exam-delete') deleteExam(el.dataset.id);
    if (a === 'manage') {
      if (manageId === el.dataset.id) { manageId = null; settingsForm = null; accessFor = null; notice = null; render(); }
      else { manageId = el.dataset.id; manageTab = 'exams'; settingsForm = null; accessFor = null; grantDraft = { emails: '', days: '', ref: '' }; notice = null; render(); revealPanel(manageId); }
    }
    if (a === 'manage-tab') { manageTab = el.dataset.tab; settingsForm = null; accessFor = null; notice = null; render(); }
    if (a === 'paper-download') {
      const r = examRows.find((x) => x.id === el.dataset.id);
      const x = r && papersOf(r).find((p) => p.key === Number(el.dataset.key));
      if (x) saveFile(`${r.id}-exam-${x.no}.json`, JSON.stringify(x.def, null, 2), 'application/json');
    }
    if (a === 'paper-remove') removePaper(el.dataset.id, Number(el.dataset.key));
    if (a === 'sim-save') saveSettings();
    if (a === 'sim-close') { manageId = null; settingsForm = null; accessFor = null; notice = null; render(); }
    if (a === 'exam-filters-clear') { catFilter = ''; statusFilter = ''; filter = ''; render(); }
    if (a === 'sim-grant') grantAccess(grantDraft.emails, grantDraft.days, grantDraft.ref, false);
    if (a === 'sim-renew') grantAccess(el.dataset.email, '', '', true);
    if (a === 'sim-remove') removeAccess(el.dataset.email);
    if (a === 'order-retry') retryOrder(el.dataset.id);
    if (a === 'toggle-active') {
      const p = profiles.find((x) => x.id === el.dataset.id);
      if (p && (p.is_active ? confirm(`Block ${p.email}? They will not be able to take exams until unblocked.`) : true)) {
        updateUser(p.id, { new_active: !p.is_active });
      }
    }
  });

  document.addEventListener('change', (e) => {
    const el = e.target;
    if (el.dataset && el.dataset.action === 'role') updateUser(el.dataset.id, { new_role: el.value });
    if (el.dataset && el.dataset.action === 'exam-cat') { catFilter = el.value; render(); }
    if (el.dataset && el.dataset.action === 'exam-status') { statusFilter = el.value; render(); }
    if (el.dataset && el.dataset.uploadFor) { const files = [...(el.files || [])]; const id = el.dataset.uploadFor; el.value = ''; if (files.length) uploadExams(id, files); }
    if (el.dataset && el.dataset.replaceFor) { const f = el.files && el.files[0]; const id = el.dataset.replaceFor; const key = Number(el.dataset.key); el.value = ''; if (f) uploadExams(id, [f], key); }
  });

  AUTH.onSignedIn(async () => {
    if (!AUTH.isStaff()) {
      $app.innerHTML = `<header class="appbar"><a class="appbar__brand" href="./"><img class="appbar__logoimg" src="assets/team-academy-logo.png" alt="Team Academy"></a></header>
        <main class="page auth-page"><section class="card auth-card"><h1 class="card__title">Admins and trainers only</h1>
        <p class="muted">Your account is a student account. Ask an admin if you need access.</p>
        <div class="card__actions card__actions--start"><a class="btn btn--primary" href="./">Go to exams</a></div></section></main>`;
      return;
    }
    $app.innerHTML = `${header()}<main class="page"><p class="muted">Loading…</p></main>`;
    await refresh();
  });
})();
